from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from pydantic import ValidationError
from rest_framework.test import APIClient

from analyzer.models import AnalysisVersion, ProcessDocument
from analyzer.services.ai_analyzer import MaturityScoresSchema, analyze_process_text

User = get_user_model()


def _fake_gemini_response():
    payload = {
        "summary": "Processo com gargalos manuais na aprovação e falta de SLA definido.",
        "overall_risk_score": 74,
        "mermaid_diagram": "```mermaid\nflowchart TD\n  A[Inicio] --> B[Aprovacao Manual]\n```",
        "mermaid_to_be_diagram": "```mermaid\nflowchart TD\n  A[Inicio] --> B[Aprovacao Automatica]\n```",
        "maturity_scores": {
            "clarity": 60,
            "efficiency": 45,
            "standardization": 50,
            "metrics": 35,
            "automation": 30,
        },
        "bottlenecks": [
            {
                "title": "Aprovação manual por e-mail",
                "description": "Sem rastreabilidade nem SLA.",
                "severity": "CRITICA",
                "affected_area": "Financeiro",
                "estimated_impact": "Atraso de 3 dias úteis",
            }
        ],
        "action_items": [
            {
                "what": "Automatizar aprovação",
                "why": "Eliminar fila manual",
                "where": "ERP",
                "when": "15 dias",
                "who": "Engenharia",
                "how": "Criar workflow de alçada",
                "how_much": "R$ 2.000",
                "priority": "ALTA",
            }
        ],
    }
    usage = SimpleNamespace(prompt_token_count=1000, candidates_token_count=500)
    return SimpleNamespace(parsed=payload, usage_metadata=usage, text=None)


@pytest.fixture(autouse=True)
def clear_throttle_cache():
    cache.clear()
    yield
    cache.clear()


def test_maturity_scores_validation_bounds():
    valid = MaturityScoresSchema(clarity=0, efficiency=100, standardization=50, metrics=75, automation=20)
    assert valid.efficiency == 100

    with pytest.raises(ValidationError):
        MaturityScoresSchema(clarity=101, efficiency=50, standardization=50, metrics=50, automation=50)

    with pytest.raises(ValidationError):
        MaturityScoresSchema(clarity=-1, efficiency=50, standardization=50, metrics=50, automation=50)


@pytest.mark.django_db
def test_analyze_persists_mermaid_telemetry_and_cost(settings):
    settings.GEMINI_API_KEY = "fake-key"
    user = User.objects.create_user(username="ai_user", password="123")
    doc = ProcessDocument.objects.create(
        owner=user,
        title="Processo Teste",
        process_type="Financeiro",
        raw_text="Etapa 1 -> Etapa 2 manual",
    )

    client = APIClient()
    client.force_authenticate(user=user)

    mock_genai_client = MagicMock()
    mock_genai_client.models.generate_content.return_value = _fake_gemini_response()

    with patch("analyzer.services.ai_analyzer.genai.Client", return_value=mock_genai_client):
        res = client.post(f"/api/documents/{doc.id}/analyze/")

    assert res.status_code == 201
    version = AnalysisVersion.objects.get(document=doc)
    assert version.mermaid_diagram.startswith("flowchart TD")
    assert "```" not in version.mermaid_diagram
    assert version.mermaid_to_be_diagram.startswith("flowchart TD")
    assert "```" not in version.mermaid_to_be_diagram
    assert version.maturity_scores["clarity"] == 60
    assert version.input_tokens == 1000
    assert version.output_tokens == 500
    assert version.latency_ms >= 1
    # 1000 * 0.15 / 1M + 500 * 0.60 / 1M = 0.00015 + 0.00030 = 0.000450
    assert version.estimated_cost_usd == Decimal("0.000450")


def test_retry_backoff_on_transient_error_and_no_retry_on_value_error(settings):
    settings.GEMINI_API_KEY = "fake-key"
    mock_genai_client = MagicMock()
    mock_genai_client.models.generate_content.side_effect = [
        TimeoutError("503 temporary timeout"),
        _fake_gemini_response(),
    ]
    sleeps = []

    with patch("analyzer.services.ai_analyzer.genai.Client", return_value=mock_genai_client):
        result = analyze_process_text(
            title="Teste Retry",
            process_type="Ops",
            raw_text="Texto qualquer",
            sleep_fn=sleeps.append,
        )

    assert mock_genai_client.models.generate_content.call_count == 2
    assert sleeps == [1.0]
    assert result.parsed.overall_risk_score == 74

    # Não deve fazer retry em ValueError (erro de validação / 400)
    mock_bad = MagicMock()
    mock_bad.models.generate_content.side_effect = ValueError("Invalid argument 400")
    sleeps_bad = []
    with patch("analyzer.services.ai_analyzer.genai.Client", return_value=mock_bad):
        with pytest.raises(ValueError):
            analyze_process_text(
                title="Teste Sem Retry",
                process_type="Ops",
                raw_text="Texto qualquer",
                sleep_fn=sleeps_bad.append,
            )
    assert mock_bad.models.generate_content.call_count == 1
    assert sleeps_bad == []


@pytest.mark.django_db
def test_analyze_rate_limit_returns_429(settings):
    settings.GEMINI_API_KEY = "fake-key"
    user = User.objects.create_user(username="throttle_user", password="123")
    doc = ProcessDocument.objects.create(
        owner=user,
        title="Doc Rate Limit",
        process_type="Ops",
        raw_text="Etapa 1 -> Etapa 2",
    )

    client = APIClient()
    client.force_authenticate(user=user)

    mock_genai_client = MagicMock()
    mock_genai_client.models.generate_content.return_value = _fake_gemini_response()

    with patch("analyzer.services.ai_analyzer.genai.Client", return_value=mock_genai_client):
        with patch("analyzer.throttles.AnalyzeRateThrottle.get_rate", return_value="2/hour"):
            r1 = client.post(f"/api/documents/{doc.id}/analyze/")
            r2 = client.post(f"/api/documents/{doc.id}/analyze/")
            r3 = client.post(f"/api/documents/{doc.id}/analyze/")

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r3.status_code == 429
    assert "Limite de análises" in r3.data["detail"]

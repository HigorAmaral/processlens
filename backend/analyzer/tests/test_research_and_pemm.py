import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from analyzer.models import ActionItem5W2H, AnalysisVersion, ProcessDocument
from analyzer.serializers import normalize_maturity_scores
from analyzer.services.demo_seed import seed_demo_account

User = get_user_model()


def test_normalize_maturity_scores_legacy_fallback():
    legacy = {
        "clarity": 70,
        "efficiency": 55,
        "standardization": 65,
        "metrics": 40,
        "automation": 30,
    }
    normalized = normalize_maturity_scores(legacy)
    assert normalized == {
        "design": 65,
        "performers": 70,
        "owner": 55,
        "infrastructure": 30,
        "metrics": 40,
    }


@pytest.mark.django_db
def test_public_research_overview_and_human_acceptance_rate():
    user = seed_demo_account()
    anon = APIClient()

    res = anon.get("/api/public/research/overview/")
    assert res.status_code == 200
    assert res.data["total_cases"] == 1
    assert res.data["total_analyses"] == 1
    assert set(res.data["avg_pemm_scores"].keys()) == {
        "design",
        "performers",
        "owner",
        "infrastructure",
        "metrics",
    }
    # No seed do caso de pesquisa: 5 itens, 4 não editados -> 80.0%
    assert res.data["total_action_items"] == 5
    assert res.data["ai_human_acceptance_rate_pct"] == 80.0
    assert len(res.data["cases"]) == 1
    assert res.data["cases"][0]["research_phase"] == ProcessDocument.ResearchPhase.PEDIDOS_ESPECIAIS
    assert res.data["cases"][0]["share_token"]

    # Editar 1 item 5W2H via PATCH deve marcar is_manually_edited=True e reduzir a taxa para 60.0%
    auth = APIClient()
    auth.force_authenticate(user=user)
    unmodified_item = ActionItem5W2H.objects.filter(
        analysis__document__is_research_case=True,
        is_manually_edited=False,
    ).first()
    patch_res = auth.patch(
        f"/api/action-items/{unmodified_item.id}/",
        {"status": "CONCLUIDO"},
        format="json",
    )
    assert patch_res.status_code == 200
    assert patch_res.data["is_manually_edited"] is True

    res_after = anon.get("/api/public/research/overview/")
    assert res_after.status_code == 200
    assert res_after.data["ai_human_acceptance_rate_pct"] == 60.0

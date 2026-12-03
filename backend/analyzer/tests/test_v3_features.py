from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from analyzer.models import ActionItem5W2H, AnalysisVersion, Bottleneck, ProcessDocument

User = get_user_model()


@pytest.fixture
def demo_user_data(db):
    user = User.objects.create_user(username="v3user", password="123", email="privado@empresa.com")
    doc = ProcessDocument.objects.create(
        owner=user,
        title="Processo Comercial",
        process_type="Comercial",
        raw_text="Fluxo comercial completo.",
    )
    v1 = AnalysisVersion.objects.create(
        document=doc,
        version_number=1,
        summary="Resumo v1",
        overall_risk_score=80,
        mermaid_diagram="flowchart TD\n  A-->B",
        mermaid_to_be_diagram="flowchart TD\n  A-->C",
        maturity_scores={"clarity": 40, "efficiency": 40, "standardization": 40, "metrics": 30, "automation": 20},
        input_tokens=500,
        output_tokens=600,
        latency_ms=1000,
        estimated_cost_usd=Decimal("0.000435"),
        raw_ai_payload={"secret_debug": "internal"},
    )
    Bottleneck.objects.create(
        analysis=v1,
        title="Gargalo Antigo",
        description="Desc",
        severity=Bottleneck.Severity.CRITICA,
        affected_area="Vendas",
        estimated_impact="Alto",
    )
    ActionItem5W2H.objects.create(
        analysis=v1,
        what="Ação 1",
        why="Porque",
        where="CRM",
        when="7d",
        who="Time",
        how="Setup",
        how_much="R$ 0",
        status=ActionItem5W2H.Status.PENDENTE,
    )

    v2 = AnalysisVersion.objects.create(
        document=doc,
        version_number=2,
        summary="Resumo v2",
        overall_risk_score=45,
        mermaid_diagram="flowchart TD\n  A-->B2",
        mermaid_to_be_diagram="flowchart TD\n  A-->C2",
        maturity_scores={"clarity": 80, "efficiency": 75, "standardization": 70, "metrics": 65, "automation": 60},
        input_tokens=700,
        output_tokens=800,
        latency_ms=1400,
        estimated_cost_usd=Decimal("0.000585"),
    )
    Bottleneck.objects.create(
        analysis=v2,
        title="Gargalo Novo",
        description="Desc",
        severity=Bottleneck.Severity.MEDIA,
        affected_area="Financeiro",
        estimated_impact="Médio",
    )
    ActionItem5W2H.objects.create(
        analysis=v2,
        what="Ação 2",
        why="Porque",
        where="ERP",
        when="15d",
        who="Fin",
        how="API",
        how_much="R$ 100",
        status=ActionItem5W2H.Status.CONCLUIDO,
    )
    return user, doc, v1, v2


@pytest.mark.django_db
def test_compare_versions(demo_user_data):
    user, doc, v1, v2 = demo_user_data
    client = APIClient()
    client.force_authenticate(user=user)

    res = client.get(f"/api/documents/{doc.id}/compare/?base={v1.id}&target={v2.id}")
    assert res.status_code == 200
    assert res.data["risk_score_delta"] == -35
    assert "gargalo antigo" in res.data["bottlenecks_comparison"]["resolved_titles"]
    assert "gargalo novo" in res.data["bottlenecks_comparison"]["new_titles"]
    assert res.data["target"]["action_items_summary"]["by_status"]["CONCLUIDO"] == 1


@pytest.mark.django_db
def test_export_pdf_returns_valid_pdf(demo_user_data):
    user, _, v1, _ = demo_user_data
    client = APIClient()
    client.force_authenticate(user=user)

    res = client.get(f"/api/analyses/{v1.id}/export/?format=pdf")
    assert res.status_code == 200
    assert res["Content-Type"] == "application/pdf"
    assert "attachment" in res["Content-Disposition"]
    assert res.content.startswith(b"%PDF")


@pytest.mark.django_db
def test_public_share_lifecycle_and_privacy(demo_user_data):
    user, _, v1, _ = demo_user_data
    auth_client = APIClient()
    auth_client.force_authenticate(user=user)
    anon_client = APIClient()

    # Ativar compartilhamento
    res_on = auth_client.post(f"/api/analyses/{v1.id}/share/", {"is_public": True}, format="json")
    assert res_on.status_code == 200
    assert res_on.data["is_public"] is True
    token = res_on.data["share_token"]
    assert token

    # Acesso anônimo -> 200 e sem dados sensíveis
    res_pub = anon_client.get(f"/api/public/analyses/{token}/")
    assert res_pub.status_code == 200
    assert res_pub.data["document_title"] == "Processo Comercial"
    assert "raw_ai_payload" not in res_pub.data
    assert "owner" not in res_pub.data
    assert "email" not in res_pub.data
    assert "privado@empresa.com" not in str(res_pub.data)

    # Revogar compartilhamento -> 404 para anônimo
    res_off = auth_client.post(f"/api/analyses/{v1.id}/share/", {"is_public": False}, format="json")
    assert res_off.status_code == 200
    assert res_off.data["is_public"] is False

    res_revoked = anon_client.get(f"/api/public/analyses/{token}/")
    assert res_revoked.status_code == 404


@pytest.mark.django_db
def test_analytics_overview_aggregations(demo_user_data):
    user, _, _, _ = demo_user_data
    client = APIClient()
    client.force_authenticate(user=user)

    res = client.get("/api/analytics/overview/")
    assert res.status_code == 200
    assert res.data["total_documents"] == 1
    assert res.data["total_analyses"] == 2
    assert res.data["avg_risk_score"] == 62.5
    assert res.data["avg_latency_ms"] == 1200.0
    assert res.data["total_input_tokens"] == 1200
    assert res.data["total_output_tokens"] == 1400
    assert res.data["total_estimated_cost_usd"] == pytest.approx(0.00102)
    assert res.data["action_items_summary"]["total"] == 2
    assert res.data["action_items_summary"]["completion_rate_pct"] == 50.0
    assert res.data["bottlenecks_by_severity"]["CRITICA"] == 1
    assert res.data["bottlenecks_by_severity"]["MEDIA"] == 1
    assert len(res.data["top_affected_areas"]) == 2


@pytest.mark.django_db
def test_swagger_docs_and_demo_seed():
    client = APIClient()
    res_schema = client.get("/api/schema/")
    assert res_schema.status_code == 200

    res_docs = client.get("/api/docs/")
    assert res_docs.status_code == 200

    res_demo = client.post("/api/auth/demo/")
    assert res_demo.status_code == 200
    assert "access" in res_demo.data

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {res_demo.data['access']}")
    res_list = client.get("/api/documents/")
    assert res_list.status_code == 200
    assert len(res_list.data) == 3

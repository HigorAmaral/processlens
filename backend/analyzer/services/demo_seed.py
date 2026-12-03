from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import transaction

from analyzer.models import ActionItem5W2H, AnalysisVersion, Bottleneck, ProcessDocument

DEMO_USERNAME = "demo"
DEMO_EMAIL = "demo@processlens.ai"


@transaction.atomic
def seed_demo_account():
    """Cria (ou retorna) a conta demo com 2 documentos ricos de exemplo (V1+V2+V3)."""
    User = get_user_model()
    user, created = User.objects.get_or_create(
        username=DEMO_USERNAME,
        defaults={
            "email": DEMO_EMAIL,
            "first_name": "Visitante",
            "last_name": "Demo",
        },
    )
    if created:
        user.set_unusable_password()
        user.save(update_fields=["password"])

    if user.process_documents.exists():
        return user

    # Documento 1: com 2 versões para habilitar imediatamente o Comparador de Versões
    doc1 = ProcessDocument.objects.create(
        owner=user,
        title="Onboarding de Clientes Enterprise B2B",
        process_type="Operações & Customer Success",
        source_filename="sop-onboarding-enterprise-v2.docx",
        raw_text=(
            "1. Vendas fecha o contrato em PDF e envia por e-mail para Jurídico e Financeiro.\n"
            "2. Jurídico revisa cláusulas manualmente em planilhas e responde em até 5 dias úteis.\n"
            "3. Financeiro confere CNPJ e emite boleto de setup manualmente no ERP.\n"
            "4. CS cria ambiente de produção via ticket no Slack para Engenharia.\n"
            "5. Reunião de kickoff só é agendada após confirmação manual de pagamento."
        ),
    )

    v1 = AnalysisVersion.objects.create(
        document=doc1,
        version_number=1,
        summary=(
            "O processo atual de onboarding apresenta alta dependência de trocas de e-mail, "
            "aprovações paralelas sem SLA formal e provisionamento manual pela Engenharia, "
            "elevando o tempo médio de ativação para 18 dias úteis."
        ),
        overall_risk_score=78,
        model_used="gemini-2.5-flash",
        mermaid_diagram=(
            "flowchart TD\n"
            '  A["Contrato assinado em PDF"] --> B["Envio por e-mail ao Jurídico"]\n'
            '  B --> C["Revisão manual em planilha (5d)"]\n'
            '  C --> D["Financeiro emite boleto no ERP"]\n'
            '  D --> E["Ticket manual no Slack para Engenharia"]\n'
            '  E --> F["Provisionamento manual de ambiente"]\n'
            '  F --> G["Kickoff com o cliente"]\n'
            "  classDef bottleneck fill:#fee2e2,stroke:#dc2626,stroke-width:2px\n"
            "  class C,E,F bottleneck"
        ),
        mermaid_to_be_diagram=(
            "flowchart TD\n"
            '  A["Contrato assinado via CRM"] --> B["Webhook dispara checklist automático"]\n'
            '  B --> C["Validação jurídica com cláusulas padrão"]\n'
            '  B --> D["Emissão automática de cobrança via API"]\n'
            '  C --> E["Provisionamento self-service via Terraform"]\n'
            '  D --> E\n'
            '  E --> F["Agendamento automático do Kickoff"]\n'
            "  classDef improved fill:#dcfce7,stroke:#16a34a,stroke-width:2px\n"
            "  class B,D,E,F improved"
        ),
        maturity_scores={
            "clarity": 52,
            "efficiency": 38,
            "standardization": 44,
            "metrics": 30,
            "automation": 25,
        },
        input_tokens=640,
        output_tokens=980,
        latency_ms=1840,
        estimated_cost_usd=Decimal("0.000684"),
    )

    Bottleneck.objects.bulk_create(
        [
            Bottleneck(
                analysis=v1,
                title="Revisão jurídica manual sem SLA",
                description="Contratos trafegam por e-mail sem rastreabilidade ou fila priorizada.",
                severity=Bottleneck.Severity.CRITICA,
                affected_area="Jurídico",
                estimated_impact="Atraso médio de 5 dias úteis por cliente",
            ),
            Bottleneck(
                analysis=v1,
                title="Provisionamento via Slack",
                description="Solicitações informais geram perda de contexto e retrabalho na Engenharia.",
                severity=Bottleneck.Severity.ALTA,
                affected_area="Engenharia",
                estimated_impact="35% dos tickets devolvidos por falta de dados",
            ),
            Bottleneck(
                analysis=v1,
                title="Faturamento manual no ERP",
                description="Conferência de CNPJ e emissão de boleto feita sem integração com o CRM.",
                severity=Bottleneck.Severity.MEDIA,
                affected_area="Financeiro",
                estimated_impact="Risco de erro de digitação e atraso no kickoff",
            ),
        ]
    )

    ActionItem5W2H.objects.bulk_create(
        [
            ActionItem5W2H(
                analysis=v1,
                what="Integrar CRM ao ERP via webhook de fechamento",
                why="Eliminar envio de PDFs por e-mail e digitação manual de CNPJ",
                where="CRM / Financeiro",
                when="Em 2 semanas",
                who="Tech Lead de Integrações",
                how="Criar endpoint webhook autenticado disparado na etapa Closed-Won",
                how_much="R$ 4.500 (horas internas)",
                status=ActionItem5W2H.Status.CONCLUIDO,
                priority=ActionItem5W2H.Priority.ALTA,
            ),
            ActionItem5W2H(
                analysis=v1,
                what="Automatizar provisionamento de tenant",
                why="Remover dependência de tickets manuais no Slack",
                where="Plataforma Cloud",
                when="Em 30 dias",
                who="Equipe DevOps",
                how="Criar pipeline IaC acionado após confirmação de pagamento",
                how_much="R$ 8.000",
                status=ActionItem5W2H.Status.EM_ANDAMENTO,
                priority=ActionItem5W2H.Priority.ALTA,
            ),
        ]
    )

    v2 = AnalysisVersion.objects.create(
        document=doc1,
        version_number=2,
        summary=(
            "Após a integração inicial entre CRM e ERP, o risco operacional caiu significativamente. "
            "O principal ponto restante é concluir a automação de provisionamento self-service."
        ),
        overall_risk_score=42,
        model_used="gemini-2.5-flash",
        mermaid_diagram=(
            "flowchart TD\n"
            '  A["Contrato assinado no CRM"] --> B["Webhook integra ERP automaticamente"]\n'
            '  B --> C["Revisão jurídica com SLA de 24h"]\n'
            '  B --> D["Cobrança emitida automaticamente"]\n'
            '  C --> E["Ticket estruturado para Engenharia"]\n'
            '  E --> F["Provisionamento semi-automático"]\n'
            '  F --> G["Kickoff agendado"]\n'
            "  classDef bottleneck fill:#fee2e2,stroke:#dc2626,stroke-width:2px\n"
            "  class E,F bottleneck"
        ),
        mermaid_to_be_diagram=(
            "flowchart TD\n"
            '  A["Contrato assinado no CRM"] --> B["Webhook dispara esteira única"]\n'
            '  B --> C["Aprovação jurídica expressa"]\n'
            '  B --> D["Faturamento automático"]\n'
            '  C --> E["Provisionamento 100% self-service"]\n'
            '  D --> E\n'
            '  E --> F["Onboarding ativo em menos de 48h"]\n'
            "  classDef improved fill:#dcfce7,stroke:#16a34a,stroke-width:2px\n"
            "  class B,D,E,F improved"
        ),
        maturity_scores={
            "clarity": 78,
            "efficiency": 72,
            "standardization": 75,
            "metrics": 68,
            "automation": 64,
        },
        input_tokens=710,
        output_tokens=920,
        latency_ms=1520,
        estimated_cost_usd=Decimal("0.000659"),
    )

    Bottleneck.objects.bulk_create(
        [
            Bottleneck(
                analysis=v2,
                title="Provisionamento semi-automático ainda depende de aprovação humana",
                description="Pipeline exige trigger manual do time DevOps em horários comerciais.",
                severity=Bottleneck.Severity.MEDIA,
                affected_area="Engenharia",
                estimated_impact="Janela de espera média de 12 horas",
            ),
        ]
    )

    ActionItem5W2H.objects.bulk_create(
        [
            ActionItem5W2H(
                analysis=v2,
                what="Habilitar trigger automático de provisionamento",
                why="Reduzir onboarding total de 5 dias para menos de 48 horas",
                where="Pipeline CI/CD",
                when="Próxima sprint (14 dias)",
                who="Equipe DevOps",
                how="Conectar evento de pagamento confirmado ao job Terraform",
                how_much="R$ 2.500",
                status=ActionItem5W2H.Status.PENDENTE,
                priority=ActionItem5W2H.Priority.ALTA,
            ),
            ActionItem5W2H(
                analysis=v2,
                what="Publicar dashboard de SLA de onboarding",
                why="Dar visibilidade em tempo real para CS e Diretoria",
                where="BI / Observabilidade",
                when="Em 20 dias",
                who="Coordenador de CS",
                how="Consolidar timestamps de cada etapa no painel executivo",
                how_much="R$ 1.200",
                status=ActionItem5W2H.Status.CONCLUIDO,
                priority=ActionItem5W2H.Priority.MEDIA,
            ),
        ]
    )

    # Documento 2
    doc2 = ProcessDocument.objects.create(
        owner=user,
        title="Aprovação de Compras e Pagamento a Fornecedores",
        process_type="Financeiro & Suprimentos",
        source_filename="fluxo-compras-fornecedores.txt",
        raw_text=(
            "1. Solicitante preenche formulário em Word e envia ao gestor por WhatsApp ou e-mail.\n"
            "2. Compras solicita 3 cotações manualmente sem catálogo pré-aprovado.\n"
            "3. Diretoria aprova qualquer valor acima de R$ 2.000 sem alçada escalonada.\n"
            "4. Nota fiscal chega por e-mail e fica aguardando conciliação manual no Contas a Pagar."
        ),
    )

    doc2_v1 = AnalysisVersion.objects.create(
        document=doc2,
        version_number=1,
        summary=(
            "Fluxo descentralizado com alto risco de compliance e atrasos recorrentes no pagamento "
            "a fornecedores devido à ausência de alçadas claras e captura manual de notas fiscais."
        ),
        overall_risk_score=68,
        model_used="gemini-2.5-flash",
        mermaid_diagram=(
            "flowchart TD\n"
            '  A["Formulário Word enviado por WhatsApp"] --> B["Cotação manual sem catálogo"]\n'
            '  B --> C["Aprovação única da Diretoria > R$ 2k"]\n'
            '  C --> D["NF recebida por e-mail"]\n'
            '  D --> E["Conciliação manual no Contas a Pagar"]\n'
            "  classDef bottleneck fill:#fee2e2,stroke:#dc2626,stroke-width:2px\n"
            "  class A,C,E bottleneck"
        ),
        mermaid_to_be_diagram=(
            "flowchart TD\n"
            '  A["Requisição em portal padronizado"] --> B["Catálogo pré-aprovado / 3 cotações"]\n'
            '  B --> C["Alçada automática por faixa de valor"]\n'
            '  C --> D["Captura automática de NF-e via SEFAZ"]\n'
            '  D --> E["Agendamento automático de pagamento"]\n'
            "  classDef improved fill:#dcfce7,stroke:#16a34a,stroke-width:2px\n"
            "  class A,C,D,E improved"
        ),
        maturity_scores={
            "clarity": 45,
            "efficiency": 40,
            "standardization": 35,
            "metrics": 42,
            "automation": 20,
        },
        input_tokens=580,
        output_tokens=870,
        latency_ms=1690,
        estimated_cost_usd=Decimal("0.000609"),
    )

    Bottleneck.objects.bulk_create(
        [
            Bottleneck(
                analysis=doc2_v1,
                title="Pedidos informais fora de sistema",
                description="Solicitações chegam via WhatsApp e Word, impedindo auditoria.",
                severity=Bottleneck.Severity.ALTA,
                affected_area="Solicitantes",
                estimated_impact="Perda de rastreabilidade em 40% das compras",
            ),
            Bottleneck(
                analysis=doc2_v1,
                title="Gargalo na alçada da Diretoria",
                description="Alçada baixa (R$ 2.000) concentra dezenas de aprovações operacionais.",
                severity=Bottleneck.Severity.CRITICA,
                affected_area="Diretoria",
                estimated_impact="Atraso de 4 dias na liberação de compras urgentes",
            ),
        ]
    )

    ActionItem5W2H.objects.bulk_create(
        [
            ActionItem5W2H(
                analysis=doc2_v1,
                what="Definir matriz de alçadas escalonada",
                why="Desafogar Diretoria para compras operacionais até R$ 10.000",
                where="Política de Compras",
                when="Em 10 dias",
                who="Gerente Financeiro",
                how="Aprovar tabela de alçadas por centro de custo e configurar no sistema",
                how_much="Sem custo direto",
                status=ActionItem5W2H.Status.PENDENTE,
                priority=ActionItem5W2H.Priority.ALTA,
            ),
            ActionItem5W2H(
                analysis=doc2_v1,
                what="Automatizar captura de XML/NF-e",
                why="Eliminar extravio de notas fiscais enviadas por e-mail",
                where="Contas a Pagar",
                when="Em 30 dias",
                who="Equipe ERP",
                how="Habilitar integração direta com SEFAZ para manifestação automática",
                how_much="R$ 3.600/ano",
                status=ActionItem5W2H.Status.EM_ANDAMENTO,
                priority=ActionItem5W2H.Priority.MEDIA,
            ),
        ]
    )

    return user

import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from analyzer.models import AnalysisVersion

MATURITY_LABELS = {
    "design": "Desenho (PEMM)",
    "performers": "Executores (PEMM)",
    "owner": "Proprietário (PEMM)",
    "infrastructure": "Infraestrutura (PEMM)",
    "metrics": "Métricas (PEMM)",
}


def _normalize_maturity(scores: dict | None) -> dict[str, int]:
    raw = scores or {}
    return {
        "design": int(raw.get("design", raw.get("standardization", 0)) or 0),
        "performers": int(raw.get("performers", raw.get("clarity", 0)) or 0),
        "owner": int(raw.get("owner", raw.get("efficiency", 0)) or 0),
        "infrastructure": int(raw.get("infrastructure", raw.get("automation", 0)) or 0),
        "metrics": int(raw.get("metrics", 0) or 0),
    }

SEVERITY_ORDER = {"CRITICA": 0, "ALTA": 1, "MEDIA": 2, "BAIXA": 3}


def build_analysis_pdf(analysis: AnalysisVersion) -> bytes:
    """Gera um relatório executivo em PDF (bytes) para uma AnalysisVersion."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title=f"Fluxa - {analysis.document.title} v{analysis.version_number}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "PLTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "PLSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "PLSection",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#1e293b"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "PLBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#1e293b"),
    )
    cell_style = ParagraphStyle(
        "PLCell",
        parent=styles["Normal"],
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#1e293b"),
    )

    elements = []

    # Cabeçalho Executivo
    elements.append(Paragraph("Fluxa — Inteligência de Processos | Relatório Executivo", title_style))
    created_str = analysis.created_at.strftime("%d/%m/%Y %H:%M")
    elements.append(
        Paragraph(
            f"<b>Processo:</b> {analysis.document.title} &nbsp;|&nbsp; "
            f"<b>Tipo:</b> {analysis.document.process_type} &nbsp;|&nbsp; "
            f"<b>Versão:</b> v{analysis.version_number} &nbsp;|&nbsp; "
            f"<b>Data:</b> {created_str}",
            subtitle_style,
        )
    )

    # Score de Risco & Telemetria
    risk_data = [
        ["Score Geral de Risco", "Modelo IA", "Latência", "Custo Estimado"],
        [
            f"{analysis.overall_risk_score} / 100",
            analysis.model_used,
            f"{analysis.latency_ms or 0} ms",
            f"US$ {analysis.estimated_cost_usd}",
        ],
    ]
    risk_table = Table(risk_data, colWidths=[4.2 * cm, 4.8 * cm, 4.2 * cm, 4.8 * cm])
    risk_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#f8fafc")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(risk_table)
    elements.append(Spacer(1, 10))

    # Resumo Executivo
    elements.append(Paragraph("Resumo Executivo", section_style))
    elements.append(Paragraph(analysis.summary.replace("\n", "<br/>"), body_style))

    # Tabela de Maturidade PEMM
    elements.append(Paragraph("Diagnóstico de Maturidade PEMM (0–100)", section_style))
    maturity_rows = [["Facilitador PEMM", "Nota"]]
    scores = _normalize_maturity(analysis.maturity_scores)
    for key, label in MATURITY_LABELS.items():
        maturity_rows.append([label, f"{scores.get(key, 0)} / 100"])

    maturity_table = Table(maturity_rows, colWidths=[12 * cm, 6 * cm])
    maturity_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (1, 0), (1, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#ECFDF5")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(maturity_table)

    # Gargalos por Severidade
    elements.append(Paragraph("Gargalos Identificados", section_style))
    bottlenecks = sorted(
        analysis.bottlenecks.all(),
        key=lambda b: SEVERITY_ORDER.get(b.severity, 99),
    )
    if bottlenecks:
        b_rows = [["Severidade", "Gargalo / Descrição", "Área Afetada", "Impacto Estimado"]]
        for b in bottlenecks:
            b_rows.append(
                [
                    Paragraph(f"<b>{b.severity}</b>", cell_style),
                    Paragraph(f"<b>{b.title}</b><br/>{b.description}", cell_style),
                    Paragraph(b.affected_area, cell_style),
                    Paragraph(b.estimated_impact, cell_style),
                ]
            )
        b_table = Table(b_rows, colWidths=[2.4 * cm, 7.2 * cm, 3.6 * cm, 4.8 * cm])
        b_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#991b1b")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fef2f2")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(b_table)
    else:
        elements.append(Paragraph("Nenhum gargalo registrado.", body_style))

    # Matriz 5W2H
    elements.append(Paragraph("Plano de Ação 5W2H", section_style))
    actions = list(analysis.action_items.all())
    if actions:
        a_rows = [["O quê (What)", "Por quê (Why)", "Quem / Onde / Quando", "Como (How)", "Custo / Status"]]
        for item in actions:
            a_rows.append(
                [
                    Paragraph(f"<b>{item.what}</b><br/>Prioridade: {item.priority}", cell_style),
                    Paragraph(item.why, cell_style),
                    Paragraph(
                        f"<b>Quem:</b> {item.who}<br/><b>Onde:</b> {item.where}<br/><b>Quando:</b> {item.when}",
                        cell_style,
                    ),
                    Paragraph(item.how, cell_style),
                    Paragraph(f"{item.how_much}<br/><b>Status:</b> {item.status}", cell_style),
                ]
            )
        a_table = Table(
            a_rows,
            colWidths=[3.5 * cm, 3.5 * cm, 4.0 * cm, 4.2 * cm, 2.8 * cm],
        )
        a_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#ECFDF5")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(a_table)
    else:
        elements.append(Paragraph("Nenhuma ação 5W2H cadastrada.", body_style))

    doc.build(elements)
    return buffer.getvalue()

import uuid

from django.conf import settings
from django.db import models


class ProcessDocument(models.Model):
    class ResearchPhase(models.TextChoices):
        ENTRADA = "ENTRADA", "Entrada"
        ROTINA = "ROTINA", "Rotina Acadêmica"
        PEDIDOS_ESPECIAIS = "PEDIDOS_ESPECIAIS", "Pedidos Especiais"
        CONCLUSAO = "CONCLUSAO", "Conclusão"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="process_documents",
    )
    title = models.CharField(max_length=255)
    process_type = models.CharField(max_length=120, default="Operacional")
    raw_text = models.TextField()
    source_filename = models.CharField(max_length=255, blank=True, default="")
    is_research_case = models.BooleanField(default=False)
    research_phase = models.CharField(
        max_length=32,
        choices=ResearchPhase.choices,
        blank=True,
        default="",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.process_type})"


class AnalysisVersion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(
        ProcessDocument,
        on_delete=models.CASCADE,
        related_name="versions",
    )
    version_number = models.PositiveIntegerField()
    summary = models.TextField()
    overall_risk_score = models.PositiveSmallIntegerField()
    model_used = models.CharField(max_length=100, default="gemini-2.5-flash")

    # V2: Diagrama As-Is e telemetria
    mermaid_diagram = models.TextField(blank=True, default="")
    input_tokens = models.PositiveIntegerField(null=True, blank=True)
    output_tokens = models.PositiveIntegerField(null=True, blank=True)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)

    # V3: Diagrama To-Be, maturidade, custo e compartilhamento público
    mermaid_to_be_diagram = models.TextField(blank=True, default="")
    maturity_scores = models.JSONField(default=dict)
    estimated_cost_usd = models.DecimalField(
        max_digits=10,
        decimal_places=6,
        default=0,
    )
    is_public = models.BooleanField(default=False)
    share_token = models.UUIDField(null=True, blank=True, unique=True)

    raw_ai_payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version_number"]
        unique_together = ("document", "version_number")

    def __str__(self) -> str:
        return f"{self.document.title} - v{self.version_number}"


class Bottleneck(models.Model):
    class Severity(models.TextChoices):
        CRITICA = "CRITICA", "Crítica"
        ALTA = "ALTA", "Alta"
        MEDIA = "MEDIA", "Média"
        BAIXA = "BAIXA", "Baixa"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    analysis = models.ForeignKey(
        AnalysisVersion,
        on_delete=models.CASCADE,
        related_name="bottlenecks",
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    severity = models.CharField(
        max_length=16,
        choices=Severity.choices,
        default=Severity.MEDIA,
    )
    affected_area = models.CharField(max_length=150)
    estimated_impact = models.CharField(max_length=255)

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return f"[{self.severity}] {self.title}"


class ActionItem5W2H(models.Model):
    class Status(models.TextChoices):
        PENDENTE = "PENDENTE", "Pendente"
        EM_ANDAMENTO = "EM_ANDAMENTO", "Em Andamento"
        CONCLUIDO = "CONCLUIDO", "Concluído"

    class Priority(models.TextChoices):
        ALTA = "ALTA", "Alta"
        MEDIA = "MEDIA", "Média"
        BAIXA = "BAIXA", "Baixa"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    analysis = models.ForeignKey(
        AnalysisVersion,
        on_delete=models.CASCADE,
        related_name="action_items",
    )
    what = models.CharField(max_length=255)
    why = models.TextField()
    where = models.CharField(max_length=180)
    when = models.CharField(max_length=180)
    who = models.CharField(max_length=180)
    how = models.TextField()
    how_much = models.CharField(max_length=180)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDENTE,
    )
    priority = models.CharField(
        max_length=16,
        choices=Priority.choices,
        default=Priority.MEDIA,
    )
    is_manually_edited = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.what} ({self.status})"

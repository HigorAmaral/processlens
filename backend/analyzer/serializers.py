from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import ActionItem5W2H, AnalysisVersion, Bottleneck, ProcessDocument

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            password=validated_data["password"],
        )


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name")


class BottleneckSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bottleneck
        fields = (
            "id",
            "title",
            "description",
            "severity",
            "affected_area",
            "estimated_impact",
        )


def normalize_maturity_scores(scores: dict | None) -> dict[str, int]:
    """Normaliza chaves PEMM mantendo compatibilidade defensiva com registros legados."""
    raw = scores or {}
    return {
        "design": int(raw.get("design", raw.get("standardization", 0)) or 0),
        "performers": int(raw.get("performers", raw.get("clarity", 0)) or 0),
        "owner": int(raw.get("owner", raw.get("efficiency", 0)) or 0),
        "infrastructure": int(raw.get("infrastructure", raw.get("automation", 0)) or 0),
        "metrics": int(raw.get("metrics", 0) or 0),
    }


class ActionItem5W2HSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActionItem5W2H
        fields = (
            "id",
            "what",
            "why",
            "where",
            "when",
            "who",
            "how",
            "how_much",
            "status",
            "priority",
            "is_manually_edited",
        )


class ActionItemStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActionItem5W2H
        fields = ("status", "priority")


class AnalysisVersionSerializer(serializers.ModelSerializer):
    bottlenecks = BottleneckSerializer(many=True, read_only=True)
    action_items = ActionItem5W2HSerializer(many=True, read_only=True)
    maturity_scores = serializers.SerializerMethodField()

    class Meta:
        model = AnalysisVersion
        fields = (
            "id",
            "version_number",
            "summary",
            "overall_risk_score",
            "model_used",
            "mermaid_diagram",
            "mermaid_to_be_diagram",
            "maturity_scores",
            "input_tokens",
            "output_tokens",
            "latency_ms",
            "estimated_cost_usd",
            "is_public",
            "share_token",
            "created_at",
            "bottlenecks",
            "action_items",
        )

    def get_maturity_scores(self, obj) -> dict[str, int]:
        return normalize_maturity_scores(obj.maturity_scores)


class PublicAnalysisSerializer(serializers.ModelSerializer):
    """Serializer somente leitura para links públicos — sem dados do usuário ou raw_ai_payload."""

    document_title = serializers.CharField(source="document.title", read_only=True)
    process_type = serializers.CharField(source="document.process_type", read_only=True)
    bottlenecks = BottleneckSerializer(many=True, read_only=True)
    action_items = ActionItem5W2HSerializer(many=True, read_only=True)
    maturity_scores = serializers.SerializerMethodField()

    class Meta:
        model = AnalysisVersion
        fields = (
            "id",
            "document_title",
            "process_type",
            "version_number",
            "summary",
            "overall_risk_score",
            "mermaid_diagram",
            "mermaid_to_be_diagram",
            "maturity_scores",
            "created_at",
            "bottlenecks",
            "action_items",
        )

    def get_maturity_scores(self, obj) -> dict[str, int]:
        return normalize_maturity_scores(obj.maturity_scores)


class ProcessDocumentListSerializer(serializers.ModelSerializer):
    versions_count = serializers.IntegerField(source="versions.count", read_only=True)
    latest_risk_score = serializers.SerializerMethodField()

    class Meta:
        model = ProcessDocument
        fields = (
            "id",
            "title",
            "process_type",
            "source_filename",
            "is_research_case",
            "research_phase",
            "versions_count",
            "latest_risk_score",
            "created_at",
            "updated_at",
        )

    def get_latest_risk_score(self, obj) -> int | None:
        latest = obj.versions.order_by("-version_number").first()
        return latest.overall_risk_score if latest else None


class ProcessDocumentDetailSerializer(serializers.ModelSerializer):
    versions = AnalysisVersionSerializer(many=True, read_only=True)

    class Meta:
        model = ProcessDocument
        fields = (
            "id",
            "title",
            "process_type",
            "raw_text",
            "source_filename",
            "is_research_case",
            "research_phase",
            "created_at",
            "updated_at",
            "versions",
        )


class ProcessDocumentCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    process_type = serializers.CharField(max_length=120, required=False, default="Operacional")
    raw_text = serializers.CharField(required=False, allow_blank=True, default="")
    file = serializers.FileField(required=False, allow_null=True, allow_empty_file=True)


class ProcessDocumentUploadSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    process_type = serializers.CharField(max_length=120, required=False, default="Operacional")
    file = serializers.FileField(allow_empty_file=True)


class ShareToggleSerializer(serializers.Serializer):
    is_public = serializers.BooleanField(required=False)

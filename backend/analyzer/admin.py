from django.contrib import admin

from .models import ActionItem5W2H, AnalysisVersion, Bottleneck, ProcessDocument


@admin.register(ProcessDocument)
class ProcessDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "process_type", "owner", "source_filename", "updated_at")
    search_fields = ("title", "process_type", "owner__username", "source_filename")


@admin.register(AnalysisVersion)
class AnalysisVersionAdmin(admin.ModelAdmin):
    list_display = (
        "document",
        "version_number",
        "overall_risk_score",
        "model_used",
        "is_public",
        "estimated_cost_usd",
        "created_at",
    )
    list_filter = ("model_used", "is_public")


@admin.register(Bottleneck)
class BottleneckAdmin(admin.ModelAdmin):
    list_display = ("title", "severity", "affected_area", "analysis")
    list_filter = ("severity",)


@admin.register(ActionItem5W2H)
class ActionItem5W2HAdmin(admin.ModelAdmin):
    list_display = ("what", "who", "status", "priority", "analysis")
    list_filter = ("status", "priority")

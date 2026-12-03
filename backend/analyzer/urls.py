from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    ActionItemUpdateView,
    AnalyticsOverviewView,
    AnalyzeDocumentView,
    CompareVersionsView,
    DemoLoginView,
    ExportAnalysisView,
    LoginView,
    MeView,
    ProcessDocumentDetailView,
    ProcessDocumentListCreateView,
    ProcessDocumentUploadView,
    PublicAnalysisDetailView,
    PublicResearchOverviewView,
    RegisterView,
    ShareAnalysisView,
)

urlpatterns = [
    # Auth
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    path("auth/demo/", DemoLoginView.as_view(), name="auth-demo"),
    # Documents
    path("documents/", ProcessDocumentListCreateView.as_view(), name="document-list-create"),
    path("documents/upload/", ProcessDocumentUploadView.as_view(), name="document-upload"),
    path("documents/<uuid:pk>/", ProcessDocumentDetailView.as_view(), name="document-detail"),
    path("documents/<uuid:pk>/analyze/", AnalyzeDocumentView.as_view(), name="document-analyze"),
    path("documents/<uuid:pk>/compare/", CompareVersionsView.as_view(), name="document-compare"),
    # Analyses (Export & Public Share)
    path("analyses/<uuid:version_id>/export/", ExportAnalysisView.as_view(), name="analysis-export"),
    path("analyses/<uuid:version_id>/share/", ShareAnalysisView.as_view(), name="analysis-share"),
    path(
        "public/analyses/<uuid:share_token>/",
        PublicAnalysisDetailView.as_view(),
        name="public-analysis-detail",
    ),
    path(
        "public/research/overview/",
        PublicResearchOverviewView.as_view(),
        name="public-research-overview",
    ),
    # Action Items 5W2H
    path("action-items/<uuid:pk>/", ActionItemUpdateView.as_view(), name="action-item-update"),
    # Analytics
    path("analytics/overview/", AnalyticsOverviewView.as_view(), name="analytics-overview"),
]

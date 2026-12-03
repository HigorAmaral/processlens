import csv
import io
import uuid

from django.contrib.auth import authenticate
from django.db import transaction
from django.db.models import Avg, Count, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, permissions, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import ActionItem5W2H, AnalysisVersion, Bottleneck, ProcessDocument
from .serializers import (
    ActionItem5W2HSerializer,
    ActionItemStatusUpdateSerializer,
    AnalysisVersionSerializer,
    ProcessDocumentCreateSerializer,
    ProcessDocumentDetailSerializer,
    ProcessDocumentListSerializer,
    ProcessDocumentUploadSerializer,
    PublicAnalysisSerializer,
    RegisterSerializer,
    ShareToggleSerializer,
    UserSerializer,
    normalize_maturity_scores,
)
from .services.ai_analyzer import analyze_process_text
from .services.demo_seed import seed_demo_account
from .services.document_parser import DocumentParseError, extract_text_from_uploaded_file
from .services.pdf_exporter import build_analysis_pdf
from .throttles import AnalyzeRateThrottle


def _tokens_for_user(user) -> dict:
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data,
    }


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Auth"],
        summary="Cadastrar novo usuário",
        request=RegisterSerializer,
        responses={201: OpenApiTypes.OBJECT},
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(_tokens_for_user(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Auth"],
        summary="Login com usuário e senha (JWT)",
        request=OpenApiTypes.OBJECT,
        responses={200: OpenApiTypes.OBJECT},
    )
    def post(self, request):
        username = request.data.get("username", "")
        password = request.data.get("password", "")
        user = authenticate(username=username, password=password)
        if not user:
            return Response(
                {"detail": "Credenciais inválidas."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(_tokens_for_user(user))


class MeView(APIView):
    @extend_schema(
        tags=["Auth"],
        summary="Retorna o usuário autenticado",
        responses={200: UserSerializer},
    )
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class DemoLoginView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Auth"],
        summary="Entrar no Modo Demo (com seed automático)",
        responses={200: OpenApiTypes.OBJECT},
    )
    def post(self, request):
        user = seed_demo_account()
        return Response(_tokens_for_user(user))


class ProcessDocumentListCreateView(APIView):
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    @extend_schema(
        tags=["Documents"],
        summary="Listar documentos do usuário autenticado",
        responses={200: ProcessDocumentListSerializer(many=True)},
    )
    def get(self, request):
        docs = ProcessDocument.objects.filter(owner=request.user).prefetch_related("versions")
        return Response(ProcessDocumentListSerializer(docs, many=True).data)

    @extend_schema(
        tags=["Documents"],
        summary="Criar documento via texto colado ou arquivo (.pdf, .docx, .txt)",
        request=ProcessDocumentCreateSerializer,
        responses={201: ProcessDocumentDetailSerializer},
    )
    def post(self, request):
        serializer = ProcessDocumentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        uploaded_file = data.get("file")
        raw_text = (data.get("raw_text") or "").strip()
        source_filename = ""

        if uploaded_file is not None:
            try:
                raw_text, source_filename = extract_text_from_uploaded_file(uploaded_file)
            except DocumentParseError as exc:
                return Response({"detail": exc.message}, status=exc.status_code)
        elif not raw_text:
            return Response(
                {"detail": "Informe o texto do processo ou envie um arquivo válido."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        doc = ProcessDocument.objects.create(
            owner=request.user,
            title=data["title"],
            process_type=data.get("process_type") or "Operacional",
            raw_text=raw_text,
            source_filename=source_filename,
        )
        return Response(
            ProcessDocumentDetailSerializer(doc).data,
            status=status.HTTP_201_CREATED,
        )


class ProcessDocumentUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        tags=["Documents"],
        summary="Upload dedicado de documento (.pdf, .docx, .txt)",
        request=ProcessDocumentUploadSerializer,
        responses={201: ProcessDocumentDetailSerializer},
    )
    def post(self, request):
        serializer = ProcessDocumentUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            raw_text, source_filename = extract_text_from_uploaded_file(data["file"])
        except DocumentParseError as exc:
            return Response({"detail": exc.message}, status=exc.status_code)

        doc = ProcessDocument.objects.create(
            owner=request.user,
            title=data["title"],
            process_type=data.get("process_type") or "Operacional",
            raw_text=raw_text,
            source_filename=source_filename,
        )
        return Response(
            ProcessDocumentDetailSerializer(doc).data,
            status=status.HTTP_201_CREATED,
        )


class ProcessDocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProcessDocumentDetailSerializer

    def get_queryset(self):
        return ProcessDocument.objects.filter(owner=self.request.user).prefetch_related(
            "versions__bottlenecks",
            "versions__action_items",
        )


class AnalyzeDocumentView(APIView):
    throttle_classes = [AnalyzeRateThrottle]
    throttle_scope = "analyze"

    @extend_schema(
        tags=["Analysis"],
        summary="Gerar nova versão de análise com Gemini AI",
        responses={201: AnalysisVersionSerializer, 429: OpenApiTypes.OBJECT},
    )
    def post(self, request, pk):
        doc = get_object_or_404(ProcessDocument, pk=pk, owner=request.user)
        try:
            result = analyze_process_text(
                title=doc.title,
                process_type=doc.process_type,
                raw_text=doc.raw_text,
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as exc:
            return Response(
                {"detail": f"Erro ao executar análise de IA: {exc}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        with transaction.atomic():
            last_version = doc.versions.order_by("-version_number").first()
            next_version = (last_version.version_number + 1) if last_version else 1

            analysis = AnalysisVersion.objects.create(
                document=doc,
                version_number=next_version,
                summary=result.parsed.summary,
                overall_risk_score=result.parsed.overall_risk_score,
                model_used=result.model_used,
                mermaid_diagram=result.parsed.mermaid_diagram,
                mermaid_to_be_diagram=result.parsed.mermaid_to_be_diagram,
                maturity_scores=result.parsed.maturity_scores.model_dump(),
                input_tokens=result.input_tokens,
                output_tokens=result.output_tokens,
                latency_ms=result.latency_ms,
                estimated_cost_usd=result.estimated_cost_usd,
                raw_ai_payload=result.raw_payload,
            )

            Bottleneck.objects.bulk_create(
                [
                    Bottleneck(
                        analysis=analysis,
                        title=b.title,
                        description=b.description,
                        severity=b.severity,
                        affected_area=b.affected_area,
                        estimated_impact=b.estimated_impact,
                    )
                    for b in result.parsed.bottlenecks
                ]
            )

            ActionItem5W2H.objects.bulk_create(
                [
                    ActionItem5W2H(
                        analysis=analysis,
                        what=a.what,
                        why=a.why,
                        where=a.where,
                        when=a.when,
                        who=a.who,
                        how=a.how,
                        how_much=a.how_much,
                        priority=a.priority,
                    )
                    for a in result.parsed.action_items
                ]
            )

        return Response(
            AnalysisVersionSerializer(analysis).data,
            status=status.HTTP_201_CREATED,
        )


class CompareVersionsView(APIView):
    @extend_schema(
        tags=["Analysis"],
        summary="Comparar duas versões de análise (base vs target)",
        parameters=[
            OpenApiParameter("base", OpenApiTypes.UUID, required=True, description="ID da versão base"),
            OpenApiParameter("target", OpenApiTypes.UUID, required=True, description="ID da versão alvo"),
        ],
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request, pk):
        doc = get_object_or_404(ProcessDocument, pk=pk, owner=request.user)
        base_id = request.query_params.get("base")
        target_id = request.query_params.get("target")

        if not base_id or not target_id:
            return Response(
                {"detail": "Parâmetros 'base' e 'target' são obrigatórios."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        base_ver = get_object_or_404(
            AnalysisVersion.objects.prefetch_related("bottlenecks", "action_items"),
            pk=base_id,
            document=doc,
        )
        target_ver = get_object_or_404(
            AnalysisVersion.objects.prefetch_related("bottlenecks", "action_items"),
            pk=target_id,
            document=doc,
        )

        def _summarize_5w2h(version: AnalysisVersion) -> dict:
            counts = {"PENDENTE": 0, "EM_ANDAMENTO": 0, "CONCLUIDO": 0}
            for item in version.action_items.all():
                counts[item.status] = counts.get(item.status, 0) + 1
            return {
                "total": sum(counts.values()),
                "by_status": counts,
            }

        base_titles = {b.title.strip().lower() for b in base_ver.bottlenecks.all()}
        target_titles = {b.title.strip().lower() for b in target_ver.bottlenecks.all()}

        return Response(
            {
                "document_id": str(doc.id),
                "document_title": doc.title,
                "risk_score_delta": target_ver.overall_risk_score - base_ver.overall_risk_score,
                "base": {
                    "id": str(base_ver.id),
                    "version_number": base_ver.version_number,
                    "overall_risk_score": base_ver.overall_risk_score,
                    "maturity_scores": base_ver.maturity_scores,
                    "bottlenecks": [
                        {
                            "id": str(b.id),
                            "title": b.title,
                            "severity": b.severity,
                            "affected_area": b.affected_area,
                        }
                        for b in base_ver.bottlenecks.all()
                    ],
                    "action_items_summary": _summarize_5w2h(base_ver),
                },
                "target": {
                    "id": str(target_ver.id),
                    "version_number": target_ver.version_number,
                    "overall_risk_score": target_ver.overall_risk_score,
                    "maturity_scores": target_ver.maturity_scores,
                    "bottlenecks": [
                        {
                            "id": str(b.id),
                            "title": b.title,
                            "severity": b.severity,
                            "affected_area": b.affected_area,
                        }
                        for b in target_ver.bottlenecks.all()
                    ],
                    "action_items_summary": _summarize_5w2h(target_ver),
                },
                "bottlenecks_comparison": {
                    "resolved_titles": sorted(base_titles - target_titles),
                    "new_titles": sorted(target_titles - base_titles),
                    "persisting_titles": sorted(base_titles & target_titles),
                    "base_count": base_ver.bottlenecks.count(),
                    "target_count": target_ver.bottlenecks.count(),
                },
            }
        )


class ExportAnalysisView(APIView):
    def perform_content_negotiation(self, request, force=False):
        export_format = (request.query_params.get("format") or "").lower()
        if export_format in ("pdf", "csv"):
            return (self.get_renderers()[0], "application/octet-stream")
        return super().perform_content_negotiation(request, force=force)

    @extend_schema(
        tags=["Analysis"],
        summary="Exportar relatório da análise (PDF, JSON ou CSV)",
        parameters=[
            OpenApiParameter(
                "format",
                OpenApiTypes.STR,
                required=False,
                description="Formato de exportação: pdf (padrão), json ou csv",
            ),
        ],
        responses={200: OpenApiTypes.BINARY},
    )
    def get(self, request, version_id):
        analysis = get_object_or_404(
            AnalysisVersion.objects.select_related("document").prefetch_related(
                "bottlenecks", "action_items"
            ),
            pk=version_id,
            document__owner=request.user,
        )
        export_format = (request.query_params.get("format") or "pdf").lower()

        if export_format == "pdf":
            pdf_bytes = build_analysis_pdf(analysis)
            response = HttpResponse(pdf_bytes, content_type="application/pdf")
            filename = f"fluxa-v{analysis.version_number}.pdf"
            response["Content-Disposition"] = f'attachment; filename="{filename}"'
            return response

        if export_format == "csv":
            buffer = io.StringIO()
            writer = csv.writer(buffer)
            writer.writerow(["What", "Why", "Where", "When", "Who", "How", "How Much", "Status", "Priority"])
            for item in analysis.action_items.all():
                writer.writerow(
                    [
                        item.what,
                        item.why,
                        item.where,
                        item.when,
                        item.who,
                        item.how,
                        item.how_much,
                        item.status,
                        item.priority,
                    ]
                )
            response = HttpResponse(buffer.getvalue(), content_type="text/csv; charset=utf-8")
            response["Content-Disposition"] = f'attachment; filename="fluxa-5w2h-v{analysis.version_number}.csv"'
            return response

        if export_format == "json":
            return Response(AnalysisVersionSerializer(analysis).data)

        return Response(
            {"detail": "Formato inválido. Utilize 'pdf', 'csv' ou 'json'."},
            status=status.HTTP_400_BAD_REQUEST,
        )


class ShareAnalysisView(APIView):
    @extend_schema(
        tags=["Sharing"],
        summary="Ativar ou revogar link público somente leitura da análise",
        request=ShareToggleSerializer,
        responses={200: OpenApiTypes.OBJECT},
    )
    def post(self, request, version_id):
        analysis = get_object_or_404(
            AnalysisVersion,
            pk=version_id,
            document__owner=request.user,
        )
        serializer = ShareToggleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        desired = serializer.validated_data.get("is_public")
        if desired is None:
            desired = not analysis.is_public

        if desired:
            analysis.is_public = True
            if not analysis.share_token:
                analysis.share_token = uuid.uuid4()
            analysis.save(update_fields=["is_public", "share_token"])
            public_path = f"/share/{analysis.share_token}"
        else:
            analysis.is_public = False
            analysis.share_token = None
            analysis.save(update_fields=["is_public", "share_token"])
            public_path = None

        return Response(
            {
                "is_public": analysis.is_public,
                "share_token": str(analysis.share_token) if analysis.share_token else None,
                "public_path": public_path,
            }
        )


class PublicAnalysisDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Sharing"],
        summary="Visualização pública somente leitura de uma análise",
        responses={200: PublicAnalysisSerializer, 404: OpenApiTypes.OBJECT},
    )
    def get(self, request, share_token):
        analysis = get_object_or_404(
            AnalysisVersion.objects.select_related("document").prefetch_related(
                "bottlenecks", "action_items"
            ),
            share_token=share_token,
            is_public=True,
        )
        return Response(PublicAnalysisSerializer(analysis).data)


class ActionItemUpdateView(generics.UpdateAPIView):
    serializer_class = ActionItemStatusUpdateSerializer
    http_method_names = ["patch"]

    def get_queryset(self):
        return ActionItem5W2H.objects.filter(analysis__document__owner=self.request.user)

    @extend_schema(
        tags=["ActionItems"],
        summary="Atualizar status ou prioridade de um item 5W2H",
        responses={200: ActionItem5W2HSerializer},
    )
    def patch(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(is_manually_edited=True)
        return Response(ActionItem5W2HSerializer(instance).data)


class PublicResearchOverviewView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Research"],
        summary="Estatísticas públicas agregadas dos casos de pesquisa acadêmica (BSI / IFC)",
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        docs_qs = ProcessDocument.objects.filter(is_research_case=True).prefetch_related(
            "versions__bottlenecks"
        )
        analyses_qs = AnalysisVersion.objects.filter(document__is_research_case=True)
        actions_qs = ActionItem5W2H.objects.filter(analysis__document__is_research_case=True)

        agg = analyses_qs.aggregate(
            avg_latency_ms=Avg("latency_ms"),
            avg_estimated_cost_usd=Avg("estimated_cost_usd"),
        )

        pemm_keys = ("design", "performers", "owner", "infrastructure", "metrics")
        pemm_totals = {k: 0 for k in pemm_keys}
        analyses_list = list(analyses_qs)
        if analyses_list:
            for a in analyses_list:
                norm = normalize_maturity_scores(a.maturity_scores)
                for k in pemm_keys:
                    pemm_totals[k] += norm[k]
            avg_pemm = {k: round(pemm_totals[k] / len(analyses_list), 1) for k in pemm_keys}
        else:
            avg_pemm = {k: 0.0 for k in pemm_keys}

        total_actions = actions_qs.count()
        unmodified_actions = actions_qs.filter(is_manually_edited=False).count()
        acceptance_rate = (
            round((unmodified_actions / total_actions) * 100, 1) if total_actions > 0 else 0.0
        )

        public_cases = []
        for doc in docs_qs:
            latest_public = (
                doc.versions.filter(is_public=True, share_token__isnull=False)
                .order_by("-version_number")
                .first()
            )
            if latest_public:
                public_cases.append(
                    {
                        "document_id": str(doc.id),
                        "title": doc.title,
                        "research_phase": doc.research_phase,
                        "overall_risk_score": latest_public.overall_risk_score,
                        "bottlenecks_count": latest_public.bottlenecks.count(),
                        "share_token": str(latest_public.share_token),
                    }
                )

        return Response(
            {
                "total_cases": docs_qs.count(),
                "total_analyses": len(analyses_list),
                "avg_pemm_scores": avg_pemm,
                "ai_human_acceptance_rate_pct": acceptance_rate,
                "total_action_items": total_actions,
                "avg_latency_ms": round(agg["avg_latency_ms"] or 0, 1),
                "avg_estimated_cost_usd": float(agg["avg_estimated_cost_usd"] or 0),
                "cases": public_cases,
            }
        )


class AnalyticsOverviewView(APIView):
    @extend_schema(
        tags=["Analytics"],
        summary="Métricas agregadas de observabilidade e processos do usuário",
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        docs_qs = ProcessDocument.objects.filter(owner=request.user)
        analyses_qs = AnalysisVersion.objects.filter(document__owner=request.user)
        actions_qs = ActionItem5W2H.objects.filter(analysis__document__owner=request.user)
        bottlenecks_qs = Bottleneck.objects.filter(analysis__document__owner=request.user)

        agg = analyses_qs.aggregate(
            avg_risk_score=Avg("overall_risk_score"),
            avg_latency_ms=Avg("latency_ms"),
            total_input_tokens=Sum("input_tokens"),
            total_output_tokens=Sum("output_tokens"),
            total_estimated_cost_usd=Sum("estimated_cost_usd"),
        )

        status_rows = actions_qs.values("status").annotate(count=Count("id"))
        by_status = {"PENDENTE": 0, "EM_ANDAMENTO": 0, "CONCLUIDO": 0}
        for row in status_rows:
            by_status[row["status"]] = row["count"]
        total_actions = sum(by_status.values())
        completion_rate = (
            round((by_status["CONCLUIDO"] / total_actions) * 100, 1)
            if total_actions > 0
            else 0.0
        )

        severity_rows = bottlenecks_qs.values("severity").annotate(count=Count("id"))
        by_severity = {"CRITICA": 0, "ALTA": 0, "MEDIA": 0, "BAIXA": 0}
        for row in severity_rows:
            by_severity[row["severity"]] = row["count"]

        top_areas = list(
            bottlenecks_qs.values("affected_area")
            .annotate(count=Count("id"))
            .order_by("-count", "affected_area")[:5]
        )

        return Response(
            {
                "total_documents": docs_qs.count(),
                "total_analyses": analyses_qs.count(),
                "avg_risk_score": round(agg["avg_risk_score"] or 0, 1),
                "avg_latency_ms": round(agg["avg_latency_ms"] or 0, 1),
                "total_input_tokens": agg["total_input_tokens"] or 0,
                "total_output_tokens": agg["total_output_tokens"] or 0,
                "total_estimated_cost_usd": float(agg["total_estimated_cost_usd"] or 0),
                "action_items_summary": {
                    "total": total_actions,
                    "by_status": by_status,
                    "completion_rate_pct": completion_rate,
                },
                "bottlenecks_by_severity": by_severity,
                "top_affected_areas": top_areas,
            }
        )

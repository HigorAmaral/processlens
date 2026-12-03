import json
import os
import re
import time
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Literal

from django.conf import settings
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel, Field


class MaturityScoresSchema(BaseModel):
    design: int = Field(..., ge=0, le=100, description="Desenho (PEMM): propósito, contexto e documentação")
    performers: int = Field(..., ge=0, le=100, description="Executores (PEMM): conhecimento, habilidades e comportamento")
    owner: int = Field(..., ge=0, le=100, description="Proprietário (PEMM): identidade, atividades e autoridade")
    infrastructure: int = Field(..., ge=0, le=100, description="Infraestrutura (PEMM): sistemas de informação e RH")
    metrics: int = Field(..., ge=0, le=100, description="Métricas (PEMM): definição e uso de indicadores")


class BottleneckSchema(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=5)
    severity: Literal["CRITICA", "ALTA", "MEDIA", "BAIXA"]
    affected_area: str = Field(..., min_length=2, max_length=150)
    estimated_impact: str = Field(..., min_length=3, max_length=255)


class ActionItem5W2HSchema(BaseModel):
    what: str = Field(..., min_length=3, max_length=255)
    why: str = Field(..., min_length=3)
    where: str = Field(..., min_length=2, max_length=180)
    when: str = Field(..., min_length=2, max_length=180)
    who: str = Field(..., min_length=2, max_length=180)
    how: str = Field(..., min_length=3)
    how_much: str = Field(..., min_length=1, max_length=180)
    priority: Literal["ALTA", "MEDIA", "BAIXA"] = "MEDIA"


class ProcessAnalysisSchema(BaseModel):
    summary: str = Field(..., min_length=10)
    overall_risk_score: int = Field(..., ge=0, le=100)
    mermaid_diagram: str = Field(..., min_length=10)
    mermaid_to_be_diagram: str = Field(..., min_length=10)
    maturity_scores: MaturityScoresSchema
    bottlenecks: list[BottleneckSchema] = Field(..., min_length=1)
    action_items: list[ActionItem5W2HSchema] = Field(..., min_length=1)


# Preços configuráveis em USD por 1 milhão de tokens (entrada, saída)
MODEL_PRICING_PER_MILLION_TOKENS: dict[str, dict[str, Decimal]] = {
    "gemini-2.5-flash": {
        "input": Decimal("0.15"),
        "output": Decimal("0.60"),
    },
    "gemini-2.5-pro": {
        "input": Decimal("1.25"),
        "output": Decimal("10.00"),
    },
    "gemini-2.0-flash": {
        "input": Decimal("0.10"),
        "output": Decimal("0.40"),
    },
}

DEFAULT_PRICING = {
    "input": Decimal("0.15"),
    "output": Decimal("0.60"),
}

MAX_RETRIES = 2
RETRY_BASE_DELAY_SECONDS = 1.0

SYSTEM_PROMPT = """Você é um Arquiteto de Processos Sênior e Consultor Lean Six Sigma.
Analise o texto de processo fornecido e retorne um diagnóstico estruturado em JSON válido, inteiramente em português do Brasil.

Regras obrigatórias para os campos:
1. `summary`: resumo executivo objetivo do processo, principais riscos e oportunidades.
2. `overall_risk_score`: nota inteira de 0 a 100 (quanto maior, maior o risco operacional).
3. `mermaid_diagram`: fluxograma válido em sintaxe Mermaid (`flowchart TD`) representando o processo ATUAL (As-Is).
   - Destaque os nós que representam gargalos críticos usando:
     `classDef bottleneck fill:#fee2e2,stroke:#dc2626,stroke-width:2px`
   - Aplique `class NO1,NO2 bottleneck` nos nós críticos.
   - Use IDs simples (A, B, C...) e textos curtos entre aspas duplas, ex.: `A["Receber pedido"]`.
   - Não inclua cercas de código markdown (```mermaid).
4. `mermaid_to_be_diagram`: fluxograma válido em sintaxe Mermaid (`flowchart TD`) representando o processo OTIMIZADO (To-Be) que resolve os gargalos identificados.
   - Destaque as etapas melhoradas ou automatizadas em verde usando:
     `classDef improved fill:#dcfce7,stroke:#16a34a,stroke-width:2px`
   - Aplique `class NO_X,NO_Y improved` nas etapas otimizadas.
   - Não inclua cercas de código markdown (```mermaid).
5. `maturity_scores`: objeto com os 5 facilitadores do modelo PEMM (Hammer, 2007), cada um com nota inteira de 0 a 100 coerente com o diagnóstico:
   - `design`: Desenho (clareza de fluxo, entradas/saídas e documentação)
   - `performers`: Executores (domínio técnico e clareza dos papéis)
   - `owner`: Proprietário (governança e responsabilidade ponta a ponta)
   - `infrastructure`: Infraestrutura (sistemas de informação e automação de apoio)
   - `metrics`: Métricas (indicadores de desempenho, SLAs e controle)
6. `bottlenecks`: lista detalhada dos gargalos com `severity` em {CRITICA, ALTA, MEDIA, BAIXA}.
7. `action_items`: plano de ação 5W2H completo com `priority` em {ALTA, MEDIA, BAIXA}.
"""


def sanitize_mermaid(diagram: str) -> str:
    """Remove blocos markdown (```mermaid / ```) e normaliza quebras de linha."""
    if not diagram:
        return ""
    cleaned = diagram.strip()
    cleaned = re.sub(r"^```(?:mermaid)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def calculate_cost_usd(
    model_name: str,
    input_tokens: int | None,
    output_tokens: int | None,
) -> Decimal:
    """Calcula custo estimado em USD baseado na tabela de preços por milhão de tokens."""
    pricing = MODEL_PRICING_PER_MILLION_TOKENS.get(model_name, DEFAULT_PRICING)
    in_tok = Decimal(input_tokens or 0)
    out_tok = Decimal(output_tokens or 0)
    million = Decimal("1000000")
    cost = (in_tok * pricing["input"] / million) + (out_tok * pricing["output"] / million)
    return cost.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)


def _is_transient_error(exc: Exception) -> bool:
    """Retorna True apenas para falhas transitórias elegíveis a retry."""
    if isinstance(exc, (TimeoutError, ConnectionError, OSError)):
        return True
    if isinstance(exc, genai_errors.APIError):
        code = getattr(exc, "code", None)
        return code in (429, 500, 502, 503, 504)
    status_code = getattr(exc, "status_code", None)
    if status_code in (429, 500, 502, 503, 504):
        return True
    msg = str(exc).lower()
    return any(token in msg for token in ("503", "502", "504", "timeout", "temporarily unavailable"))


@dataclass
class AnalysisResult:
    parsed: ProcessAnalysisSchema
    model_used: str
    input_tokens: int | None
    output_tokens: int | None
    latency_ms: int
    estimated_cost_usd: Decimal
    raw_payload: dict[str, Any]


def _extract_usage_tokens(response: Any) -> tuple[int | None, int | None]:
    usage = getattr(response, "usage_metadata", None)
    if usage is None:
        return None, None
    if isinstance(usage, dict):
        return usage.get("prompt_token_count"), usage.get("candidates_token_count")
    return (
        getattr(usage, "prompt_token_count", None),
        getattr(usage, "candidates_token_count", None),
    )


def _parse_response_payload(response: Any) -> tuple[ProcessAnalysisSchema, dict[str, Any]]:
    parsed_obj = getattr(response, "parsed", None)
    if parsed_obj is not None:
        if isinstance(parsed_obj, ProcessAnalysisSchema):
            return parsed_obj, parsed_obj.model_dump()
        validated = ProcessAnalysisSchema.model_validate(parsed_obj)
        return validated, validated.model_dump()

    text = getattr(response, "text", None) or ""
    raw_dict = json.loads(text)
    validated = ProcessAnalysisSchema.model_validate(raw_dict)
    return validated, raw_dict


def analyze_process_text(
    *,
    title: str,
    process_type: str,
    raw_text: str,
    model_name: str | None = None,
    sleep_fn=time.sleep,
) -> AnalysisResult:
    """Executa análise via Gemini com structured output, telemetria, custo e retry com backoff."""
    if not raw_text or not raw_text.strip():
        raise ValueError("O texto do processo não pode estar vazio.")

    api_key = getattr(settings, "GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY não configurada no ambiente.")

    chosen_model = model_name or getattr(settings, "GEMINI_MODEL", "gemini-2.5-flash")
    client = genai.Client(api_key=api_key)

    user_prompt = (
        f"Título do Processo: {title}\n"
        f"Área / Tipo: {process_type}\n\n"
        f"Descrição Completa do Processo:\n{raw_text}"
    )

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        response_mime_type="application/json",
        response_schema=ProcessAnalysisSchema,
        temperature=0.2,
    )

    started = time.perf_counter()
    last_exc: Exception | None = None
    response: Any = None

    for attempt in range(MAX_RETRIES + 1):
        try:
            response = client.models.generate_content(
                model=chosen_model,
                contents=user_prompt,
                config=config,
            )
            break
        except Exception as exc:
            last_exc = exc
            if not _is_transient_error(exc) or attempt >= MAX_RETRIES:
                raise
            delay = RETRY_BASE_DELAY_SECONDS * (2**attempt)
            sleep_fn(delay)

    if response is None and last_exc is not None:
        raise last_exc

    elapsed_ms = max(1, int((time.perf_counter() - started) * 1000))
    parsed, raw_payload = _parse_response_payload(response)

    # Sanitiza ambos os diagramas Mermaid
    parsed.mermaid_diagram = sanitize_mermaid(parsed.mermaid_diagram)
    parsed.mermaid_to_be_diagram = sanitize_mermaid(parsed.mermaid_to_be_diagram)
    raw_payload["mermaid_diagram"] = parsed.mermaid_diagram
    raw_payload["mermaid_to_be_diagram"] = parsed.mermaid_to_be_diagram

    input_tokens, output_tokens = _extract_usage_tokens(response)
    estimated_cost = calculate_cost_usd(chosen_model, input_tokens, output_tokens)

    return AnalysisResult(
        parsed=parsed,
        model_used=chosen_model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        latency_ms=elapsed_ms,
        estimated_cost_usd=estimated_cost,
        raw_payload=raw_payload,
    )

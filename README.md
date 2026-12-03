# ProcessLens V3 — Inteligência de Processos com IA

Plataforma Full-Stack (**Python/Django + DRF + Google Gemini + Nuxt 3 + Tailwind CSS**) para diagnóstico inteligente de processos operacionais, mapeamento visual *As-Is* vs. *To-Be*, radar de maturidade, planos de ação 5W2H, exportação executiva em PDF, compartilhamento público e observabilidade de IA.

---

## Principais Recursos (V1 + V2 + V3)

### 1. Ingestão Multi-formato (`.pdf`, `.docx`, `.txt` e texto livre)
- Extração limpa de texto via `pypdf` e `python-docx` em `backend/analyzer/services/document_parser.py`.
- Validação rigorosa de extensão, MIME type, tamanho máximo (5 MB) e rejeição de arquivos vazios ou corrompidos (`400`/`422`).
- Interface Nuxt com alternância **Colar Texto** / **Enviar Arquivo** e área de drag-and-drop.

### 2. Fluxogramas *As-Is* vs. *To-Be* (Mermaid.js) & Radar de Maturidade
- Geração estruturada via Gemini (`google-genai` + Pydantic v2) de:
  - **Fluxograma Atual (*As-Is*)** em sintaxe `flowchart TD` com destaque visual em vermelho nos gargalos críticos.
  - **Fluxograma Otimizado (*To-Be*)** resolvendo os gargalos, com etapas melhoradas/automatizadas destacadas em verde.
  - **5 Dimensões de Maturidade (0–100):** Clareza de Papéis, Eficiência de Fluxo, Padronização, Métricas e Controle, e Potencial de Automação.
- Sanitização automática de cercas Markdown e fallback elegante no frontend caso a sintaxe falhe.
- Seletor no Workspace: **Atual (As-Is)** | **Otimizado (To-Be)** | **Lado a Lado**, além de controles de zoom e cópia do código Mermaid.
- **Gráfico Radar** (Chart.js + `vue-chartjs`) na aba de Diagnóstico.

### 3. Telemetria, Resiliência de IA e Rate Limiting
- Medição automática de latência (`latency_ms`), contagem de tokens (`input_tokens`, `output_tokens`) e cálculo de custo estimado em USD (`estimated_cost_usd`) por modelo.
- **Retry automático com backoff exponencial** (até 2 tentativas: 1s e 2s) exclusivo para erros transitórios (timeout, 503, falhas temporárias de rede), sem retry em erros 400 ou de validação.
- **Proteção contra abuso (`ScopedRateThrottle`):** limite configurável (`ANALYZE_THROTTLE_RATE`, padrão `5/hour`) no endpoint `POST /api/documents/{id}/analyze/`, retornando HTTP `429` em português e alerta amigável no frontend.

### 4. Comparador de Versões (Diff), Exportação PDF & Link Público
- **Diff v1 vs v2:** `GET /api/documents/{id}/compare/?base={v1}&target={v2}` calcula `risk_score_delta`, evolução dos gargalos e resumo 5W2H.
- **Relatório Executivo em PDF:** `GET /api/analyses/{version_id}/export/?format=pdf` gerado em Python puro via `reportlab`.
- **Compartilhamento Público Somente Leitura:** `POST /api/analyses/{version_id}/share/` gera/revoga `share_token` (UUID) e expõe `GET /api/public/analyses/{share_token}/` (`AllowAny`) sem dados privados do usuário ou `raw_ai_payload`, renderizado em `/share/[token]`.

### 5. Observabilidade (`/analytics`) & Swagger OpenAPI
- Endpoint agregado `GET /api/analytics/overview/` via ORM (`aggregate`, `annotate`) alimentando o painel `/analytics` com KPIs e gráficos Chart.js.
- Documentação interativa da API disponível em `/api/docs/` (Swagger UI) e `/api/schema/` (OpenAPI 3 via `drf-spectacular`).

---

## Variáveis de Ambiente (`backend/.env`)

| Variável | Padrão | Descrição |
| :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` | dev key | Chave secreta do Django |
| `DJANGO_DEBUG` | `True` | Modo debug |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,testserver` | Hosts permitidos |
| `GEMINI_API_KEY` | *(obrigatória para IA real)* | Chave da API Google Gemini |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Modelo Gemini utilizado |
| `ANALYZE_THROTTLE_RATE` | `5/hour` | Rate limit do endpoint `/analyze/` |
| `CORS_ALLOW_ALL_ORIGINS` | `True` | Libera CORS para o frontend Nuxt |

---

## Como Executar Localmente

### Backend (Django + DRF)
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
- API Base: `http://127.0.0.1:8000/api/`
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- Schema OpenAPI: `http://127.0.0.1:8000/api/schema/`

### Frontend (Nuxt 3)
```bash
cd frontend
npm install
npm run dev
```
- Aplicação Web: `http://localhost:3000`
- Clique em **"Entrar no Modo Demo"** na tela de login para explorar instantaneamente 2 processos pré-populados (incluindo um com 2 versões para testar o Comparador de Versões).

---

## Testes Automatizados (Backend)
```bash
cd backend
pytest -v
```
Cobre upload válido/inválido (`.txt`, `.pdf`, `.docx`), sanitização Mermaid, `maturity_scores`, telemetria/custo, retry com backoff exponencial, rate limiting (`429`), diff `/compare/`, exportação `%PDF`, ciclo de vida do link público (`/share`), agregações `/analytics/overview/` e Swagger `/api/docs/`.

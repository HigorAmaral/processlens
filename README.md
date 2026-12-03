# Fluxa — Inteligência de Processos

Plataforma Full-Stack (**Python/Django + DRF + Google Gemini + Nuxt 3 + Tailwind CSS**) para diagnóstico inteligente de processos operacionais, mapeamento visual *As-Is* vs. *To-Be*, matriz de maturidade **PEMM (Hammer, 2007)**, planos de ação **5W2H**, exportação executiva em PDF, compartilhamento público, observabilidade de IA e subpágina acadêmica (`/pesquisa`).

---

## Principais Recursos

### 1. Identidade Visual Editorial Tech (`Fluxa`)
- Paleta **Emerald Deep** (`#047857`), Canvas (`#F8FAFC`) e Ink (`#0F172A`) com tipografia **Space Grotesk**, **Inter** e **JetBrains Mono**.
- Logotipo SVG geométrico próprio (`BrandLogo.vue`) e acessibilidade AA+ (`focus-visible`, `aria-label`, navegação responsiva).

### 2. Ingestão Multi-formato (`.pdf`, `.docx`, `.txt` e texto livre)
- Extração limpa via `pypdf` e `python-docx` em `backend/analyzer/services/document_parser.py`.
- Validação rigorosa de extensão, MIME type e limite de 5 MB (`400`/`422`).

### 3. Fluxogramas *As-Is* vs. *To-Be* (Mermaid.js) & Radar PEMM
- Geração estruturada via Gemini (`google-genai` + Pydantic v2) de:
  - **Fluxograma Atual (*As-Is*)** em `flowchart TD` com gargalos destacados em vermelho.
  - **Fluxograma Otimizado (*To-Be*)** com melhorias destacadas em verde.
  - **5 Facilitadores do PEMM (0–100):** `design` (*Desenho*), `performers` (*Executores*), `owner` (*Proprietário*), `infrastructure` (*Infraestrutura*) e `metrics` (*Métricas*).
- Seletor **Atual (As-Is)** | **Otimizado (To-Be)** | **Lado a Lado** com zoom, cópia e fallback elegante.

### 4. Telemetria, Resiliência de IA e Rate Limiting
- Medição automática de `latency_ms`, `input_tokens`, `output_tokens` e cálculo de `estimated_cost_usd`.
- **Retry com backoff exponencial** (até 2 tentativas: `1s`, `2s`) exclusivo para erros transitórios.
- **Rate Limiting (`ScopedRateThrottle`):** `ANALYZE_THROTTLE_RATE` (padrão `5/hour`) no endpoint `POST /api/documents/{id}/analyze/` retornando HTTP `429` em português.

### 5. Diff de Versões, PDF Executivo, Link Público & Observabilidade
- **Comparador de Versões:** `GET /api/documents/{id}/compare/?base={v1}&target={v2}`.
- **Relatório Executivo em PDF:** `GET /api/analyses/{version_id}/export/?format=pdf` (`reportlab` com paleta **Fluxa**).
- **Link Público Somente Leitura:** `POST /api/analyses/{version_id}/share/` e `GET /api/public/analyses/{share_token}/` (`/share/[token]`).
- **Observabilidade:** `GET /api/analytics/overview/` (`/analytics`) e Swagger em `/api/docs/`.

### 6. Subpágina Acadêmica (`/pesquisa`) & API Pública de Pesquisa
- Página pública `/pesquisa` conectada ao estudo *"Mapeamento e Análise dos Sistemas de Computador nos Microprocessos Acadêmicos do BSI — IFC Câmpus Araquari"*.
- Inclui funil RSL (80 → 74 → 54 → 24), jornada em 4 fases / 7 microprocessos, fluxo de *Aproveitamento de Estudos*, diagnóstico PEMM (P0), plano 5W2H, matriz de requisitos (`RF01–RF08` / `RNF01–RNF05`) e **Validação Empírica ao Vivo** via `GET /api/public/research/overview/` com exportação de tabela em **LaTeX**.

---

## Como Executar Localmente

### Backend (Django + DRF)
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
- API Base: `http://127.0.0.1:8000/api/`
- Swagger UI: `http://127.0.0.1:8000/api/docs/`

### Frontend (Nuxt 3)
```bash
cd frontend
npm install
npm run dev
```
- Aplicação Web: `http://localhost:3000`
- Pesquisa Acadêmica: `http://localhost:3000/pesquisa`

---

## Testes Automatizados (Backend)
```bash
cd backend
pytest -v
```
Cobre upload válido/inválido, sanitização Mermaid, facilitadores PEMM (e fallback legado), telemetria/custo, retry com backoff, rate limiting (`429`), diff `/compare/`, exportação `%PDF`, link público (`/share`), agregações `/analytics/overview/`, `/api/public/research/overview/` e Swagger `/api/docs/`.

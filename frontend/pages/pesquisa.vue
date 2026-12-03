<template>
  <div class="min-h-screen bg-[#F8FAFC] text-[#0F172A]">
    <!-- Barra superior editorial -->
    <header class="bg-white border-b border-slate-200 sticky top-0 z-30">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        <div class="flex items-center gap-4">
          <NuxtLink to="/" class="rounded-lg" aria-label="Fluxa — Início">
            <BrandLogo size="sm" />
          </NuxtLink>
          <span class="hidden sm:inline-block text-xs font-mono text-[#64748B] border-l border-slate-200 pl-4">
            Artigo Científico • BSI / IFC Araquari
          </span>
        </div>

        <nav class="hidden lg:flex items-center gap-4 text-xs font-medium text-[#475569]">
          <a href="#rsl" class="hover:text-[#047857]">RSL</a>
          <a href="#jornada" class="hover:text-[#047857]">Jornada (7 Microprocessos)</a>
          <a href="#fluxo-bsi" class="hover:text-[#047857]">Aproveitamento de Estudos</a>
          <a href="#pemm-5w2h" class="hover:text-[#047857]">PEMM & 5W2H</a>
          <a href="#requisitos" class="hover:text-[#047857]">Requisitos</a>
          <a href="#validacao" class="hover:text-[#047857]">Validação ao Vivo</a>
        </nav>

        <NuxtLink
          to="/login"
          class="px-3.5 py-2 rounded-lg bg-[#047857] hover:bg-[#065F46] text-white text-xs font-semibold transition-colors"
        >
          Acessar Fluxa →
        </NuxtLink>
      </div>
    </header>

    <!-- 1. Hero Acadêmico -->
    <section class="dot-grid-bg border-b border-slate-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14 space-y-6">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#ECFDF5] border border-[#A7F3D0] text-[#047857] text-xs font-semibold">
          <span>Pesquisa Aplicada • Bacharelado em Sistemas de Informação</span>
        </div>

        <h1 class="text-3xl sm:text-4xl font-bold tracking-[-0.02em] text-[#0F172A] max-w-4xl leading-tight">
          Mapeamento e Análise dos Sistemas de Computador nos Microprocessos Acadêmicos do BSI — IFC Câmpus Araquari
        </h1>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 max-w-4xl">
          <div class="fluxa-card p-4">
            <div class="text-[11px] font-mono uppercase text-[#64748B]">Autores</div>
            <div class="text-sm font-semibold text-[#0F172A] mt-1">
              Higor do Amaral Fritz, Maria Eduarda Petris Santos, Mariana Adacia da Silva
            </div>
          </div>
          <div class="fluxa-card p-4">
            <div class="text-[11px] font-mono uppercase text-[#64748B]">Orientação</div>
            <div class="text-sm font-semibold text-[#0F172A] mt-1">
              Prof. Marco Antonio Torrez Rojas
            </div>
          </div>
          <div class="fluxa-card p-4">
            <div class="text-[11px] font-mono uppercase text-[#64748B]">Instituição</div>
            <div class="text-sm font-semibold text-[#0F172A] mt-1">
              IFC Câmpus Araquari • 2026
            </div>
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-3 pt-2">
          <button
            type="button"
            :disabled="loadingDemo"
            @click="enterDemoMode"
            class="px-5 py-2.5 rounded-xl bg-[#047857] hover:bg-[#065F46] text-white text-sm font-semibold shadow-subtle transition-colors disabled:opacity-50"
          >
            {{ loadingDemo ? "Iniciando Modo Demo..." : "Testar o motor de IA no Modo Demo" }}
          </button>
          <a
            href="#validacao"
            class="px-4 py-2.5 rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-sm font-semibold text-[#0F172A]"
          >
            Ver Validação Empírica ↓
          </a>
        </div>
      </div>
    </section>

    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-16">
      <!-- 2. Funil da Revisão Bibliográfica (RSL) -->
      <section id="rsl" class="space-y-5">
        <div class="flex flex-wrap items-end justify-between gap-4">
          <div>
            <span class="font-mono text-xs uppercase text-[#047857] font-semibold">01 / Revisão Sistemática</span>
            <h2 class="text-2xl font-bold mt-1">Funil da Revisão Bibliográfica (RSL)</h2>
          </div>
          <span class="px-3 py-1 rounded-full bg-[#ECFDF5] border border-[#A7F3D0] text-xs font-semibold text-[#047857]">
            71% (17 obras) publicadas a partir de 2018
          </span>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div v-for="step in rslFunnel" :key="step.label" class="fluxa-card p-5 space-y-2">
            <div class="flex items-center justify-between">
              <span class="font-mono text-xs text-[#64748B]">{{ step.stage }}</span>
              <span v-if="step.delta" class="font-mono text-[11px] px-2 py-0.5 rounded bg-slate-100 text-[#475569]">
                {{ step.delta }}
              </span>
            </div>
            <div class="font-mono text-3xl font-bold text-[#0F172A]">{{ step.count }}</div>
            <div class="text-sm font-semibold text-[#0F172A]">{{ step.label }}</div>
            <p class="text-xs text-[#64748B]">{{ step.note }}</p>
          </div>
        </div>
      </section>

      <!-- 3. Jornada do Estudante (4 Fases) e 7 Microprocessos -->
      <section id="jornada" class="space-y-5">
        <div>
          <span class="font-mono text-xs uppercase text-[#047857] font-semibold">02 / Arquitetura Acadêmica</span>
          <h2 class="text-2xl font-bold mt-1">Jornada do Estudante (4 Fases & 7 Microprocessos)</h2>
        </div>

        <div class="flex flex-wrap gap-2">
          <button
            v-for="phase in phases"
            :key="phase.id"
            type="button"
            @click="selectedPhase = phase.id"
            class="px-3.5 py-2 rounded-lg text-xs font-semibold border transition-colors"
            :class="
              selectedPhase === phase.id
                ? 'bg-[#047857] text-white border-[#047857]'
                : 'bg-white text-[#475569] border-slate-200 hover:bg-slate-50'
            "
          >
            {{ phase.label }}
          </button>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div v-for="mp in filteredMicroprocesses" :key="mp.name" class="fluxa-card p-5 space-y-3">
            <div class="flex items-center justify-between gap-2">
              <span class="font-mono text-[11px] px-2 py-0.5 rounded bg-[#ECFDF5] text-[#047857] border border-[#A7F3D0]">
                {{ mp.phaseLabel }}
              </span>
              <span class="font-mono text-[11px] text-[#64748B]">{{ mp.system }}</span>
            </div>
            <h3 class="text-base font-bold text-[#0F172A]">{{ mp.name }}</h3>
            <div class="space-y-1.5 text-xs text-[#475569]">
              <div><strong class="text-[#0F172A]">Entrada:</strong> {{ mp.input }}</div>
              <div><strong class="text-[#0F172A]">Apoio Computacional:</strong> {{ mp.support }}</div>
              <div><strong class="text-[#0F172A]">Saída esperada:</strong> {{ mp.output }}</div>
            </div>
          </div>
        </div>
      </section>

      <!-- 4. Estudo de Caso — Fluxo de Aproveitamento de Estudos -->
      <section id="fluxo-bsi" class="space-y-4">
        <div class="flex flex-wrap items-end justify-between gap-4">
          <div>
            <span class="font-mono text-xs uppercase text-[#047857] font-semibold">03 / Estudo de Caso em Destaque</span>
            <h2 class="text-2xl font-bold mt-1">Fluxo de Aproveitamento de Estudos (3 Raias)</h2>
          </div>
          <span class="text-xs text-[#475569] bg-white border border-slate-200 px-3 py-1.5 rounded-lg">
            Modelado originalmente em <strong>BPMN 2.0 no Camunda Modeler</strong>
          </span>
        </div>

        <ProcessFlowchart
          :code="aproveitamentoMermaid"
          label="Aproveitamento de Estudos — Estudante • Secretaria/CRA • Coordenação BSI"
        />
      </section>

      <!-- 5. Diagnóstico PEMM + Plano 5W2H -->
      <section id="pemm-5w2h" class="space-y-8">
        <div>
          <span class="font-mono text-xs uppercase text-[#047857] font-semibold">04 / Maturidade & Melhoria</span>
          <h2 class="text-2xl font-bold mt-1">Diagnóstico PEMM (Estágio P0) e Plano 5W2H</h2>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          <div v-for="p in pemmFacilitators" :key="p.name" class="fluxa-card p-4 space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="text-sm font-bold text-[#0F172A]">{{ p.name }}</span>
              <span class="font-mono text-[11px] font-bold px-2 py-0.5 rounded bg-[#FEF2F2] text-[#DC2626]">
                P0
              </span>
            </div>
            <p class="text-xs text-[#64748B]">{{ p.desc }}</p>
          </div>
        </div>

        <div class="fluxa-card overflow-hidden">
          <div class="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
            <h3 class="text-base font-bold text-[#0F172A]">Plano de Ação 5W2H do Estudo (5 Ações)</h3>
            <span class="font-mono text-xs text-[#64748B]">IFC Araquari • BSI</span>
          </div>
          <div class="overflow-x-auto">
            <table class="fluxa-table min-w-full divide-y divide-slate-200 text-xs">
              <thead>
                <tr class="text-left text-[#475569] uppercase">
                  <th class="px-4 py-3 font-semibold">Ação (What)</th>
                  <th class="px-4 py-3 font-semibold">Objetivo (Why)</th>
                  <th class="px-4 py-3 font-semibold">Onde (Where)</th>
                  <th class="px-4 py-3 font-semibold">Responsável (Who)</th>
                  <th class="px-4 py-3 font-semibold">Como (How)</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200">
                <tr v-for="action in study5w2h" :key="action.what">
                  <td class="px-4 py-3 font-semibold text-[#0F172A]">{{ action.what }}</td>
                  <td class="px-4 py-3 text-[#475569]">{{ action.why }}</td>
                  <td class="px-4 py-3 font-mono text-[#475569]">{{ action.where }}</td>
                  <td class="px-4 py-3 text-[#475569]">{{ action.who }}</td>
                  <td class="px-4 py-3 text-[#475569]">{{ action.how }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- 6. Matriz de Requisitos Interativa -->
      <section id="requisitos" class="space-y-5">
        <div>
          <span class="font-mono text-xs uppercase text-[#047857] font-semibold">05 / Engenharia de Requisitos</span>
          <h2 class="text-2xl font-bold mt-1">Matriz de Requisitos (RF01–RF08 e RNF01–RNF05)</h2>
        </div>

        <div class="flex flex-wrap items-center gap-3">
          <div class="inline-flex rounded-lg bg-slate-200/70 p-1">
            <button
              v-for="t in ['TODOS', 'RF', 'RNF']"
              :key="t"
              type="button"
              @click="reqTypeFilter = t as any"
              class="px-3 py-1.5 rounded-md text-xs font-semibold transition-all"
              :class="reqTypeFilter === t ? 'bg-white text-[#0F172A] shadow-subtle' : 'text-[#475569]'"
            >
              {{ t === 'TODOS' ? 'Todos' : t === 'RF' ? 'Funcionais (RF01–RF08)' : 'Não Funcionais (RNF01–RNF05)' }}
            </button>
          </div>

          <select
            v-model="reqProblemFilter"
            aria-label="Filtrar por problema atendido"
            class="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-[#0F172A]"
          >
            <option value="TODOS">Todos os problemas atendidos</option>
            <option v-for="prob in problemCategories" :key="prob" :value="prob">
              {{ prob }}
            </option>
          </select>
        </div>

        <div class="fluxa-card overflow-hidden">
          <div class="overflow-x-auto">
            <table class="fluxa-table min-w-full divide-y divide-slate-200 text-xs">
              <thead>
                <tr class="text-left text-[#475569] uppercase">
                  <th class="px-4 py-3 font-semibold">Código</th>
                  <th class="px-4 py-3 font-semibold">Tipo</th>
                  <th class="px-4 py-3 font-semibold">Requisito</th>
                  <th class="px-4 py-3 font-semibold">Problema Atendido</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200">
                <tr v-for="req in filteredRequirements" :key="req.code">
                  <td class="px-4 py-3 font-mono font-bold text-[#047857]">{{ req.code }}</td>
                  <td class="px-4 py-3">
                    <span
                      class="font-mono text-[11px] px-2 py-0.5 rounded"
                      :class="req.type === 'RF' ? 'bg-[#ECFDF5] text-[#047857]' : 'bg-[#F0F9FF] text-[#0284C7]'"
                    >
                      {{ req.type }}
                    </span>
                  </td>
                  <td class="px-4 py-3 text-[#0F172A]">{{ req.description }}</td>
                  <td class="px-4 py-3 text-[#475569]">{{ req.problem }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- 7. Validação Empírica ao Vivo -->
      <section id="validacao" class="space-y-5">
        <div class="flex flex-wrap items-center justify-between gap-4">
          <div>
            <span class="font-mono text-xs uppercase text-[#047857] font-semibold">06 / Validação Empírica ao Vivo</span>
            <h2 class="text-2xl font-bold mt-1">Resultados Reais da Fluxa no Caso BSI</h2>
          </div>

          <button
            type="button"
            @click="copyLatexTable"
            class="px-4 py-2 rounded-lg bg-[#0F172A] hover:bg-slate-800 text-white text-xs font-semibold transition-colors"
          >
            {{ latexCopied ? "Tabela LaTeX copiada!" : "Copiar Tabela de Resultados (LaTeX)" }}
          </button>
        </div>

        <div v-if="loadingResearch" class="fluxa-card p-8 text-center text-sm text-[#64748B]">
          Consultando métricas ao vivo da API...
        </div>

        <template v-else-if="researchData">
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div class="fluxa-card p-5">
              <div class="text-xs font-semibold text-[#64748B] uppercase">Casos Analisados</div>
              <div class="font-mono text-2xl font-bold text-[#0F172A] mt-1">{{ researchData.total_cases }}</div>
              <div class="text-xs text-[#64748B] mt-1">{{ researchData.total_analyses }} análise(s)</div>
            </div>
            <div class="fluxa-card p-5">
              <div class="text-xs font-semibold text-[#64748B] uppercase">Aceitação Humana 5W2H</div>
              <div class="font-mono text-2xl font-bold text-[#059669] mt-1">
                {{ researchData.ai_human_acceptance_rate_pct }}%
              </div>
              <div class="text-xs text-[#64748B] mt-1">
                Itens mantidos sem edição ({{ researchData.total_action_items }} total)
              </div>
            </div>
            <div class="fluxa-card p-5">
              <div class="text-xs font-semibold text-[#64748B] uppercase">Latência Média IA</div>
              <div class="font-mono text-2xl font-bold text-[#0F172A] mt-1">{{ researchData.avg_latency_ms }} ms</div>
              <div class="text-xs text-[#64748B] mt-1">Structured output Gemini</div>
            </div>
            <div class="fluxa-card p-5">
              <div class="text-xs font-semibold text-[#64748B] uppercase">Custo Médio</div>
              <div class="font-mono text-2xl font-bold text-[#0F172A] mt-1">
                US$ {{ Number(researchData.avg_estimated_cost_usd || 0).toFixed(5) }}
              </div>
              <div class="text-xs text-[#64748B] mt-1">Por execução de análise</div>
            </div>
          </div>

          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <MaturityRadarChart :scores="researchData.avg_pemm_scores" />

            <div class="lg:col-span-2 fluxa-card p-5 space-y-4">
              <h3 class="text-sm font-semibold text-[#0F172A]">Casos Públicos para Inspeção Direta</h3>
              <div v-if="researchData.cases.length === 0" class="text-xs text-[#64748B]">
                Nenhum caso público disponível no momento.
              </div>
              <div v-else class="space-y-3">
                <div
                  v-for="c in researchData.cases"
                  :key="c.document_id"
                  class="p-4 rounded-xl border border-slate-200 bg-slate-50 flex flex-wrap items-center justify-between gap-3"
                >
                  <div>
                    <div class="text-sm font-bold text-[#0F172A]">{{ c.title }}</div>
                    <div class="font-mono text-xs text-[#64748B] mt-0.5">
                      Fase: {{ c.research_phase || 'GERAL' }} • Risco: {{ c.overall_risk_score }}/100 • Gargalos: {{ c.bottlenecks_count }}
                    </div>
                  </div>
                  <NuxtLink
                    :to="`/share/${c.share_token}`"
                    class="px-3.5 py-2 rounded-lg bg-[#047857] hover:bg-[#065F46] text-white text-xs font-semibold"
                  >
                    Abrir Relatório Público →
                  </NuxtLink>
                </div>
              </div>
            </div>
          </div>
        </template>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
const { apiFetch, setSession } = useApi();

const loadingDemo = ref(false);
const loadingResearch = ref(true);
const researchData = ref<any>(null);
const latexCopied = ref(false);

const selectedPhase = ref<string>("TODAS");
const reqTypeFilter = ref<"TODOS" | "RF" | "RNF">("TODOS");
const reqProblemFilter = ref<string>("TODOS");

const rslFunnel = [
  { stage: "Etapa 1", count: 80, label: "Textos encontrados", delta: null, note: "Busca inicial nas bases científicas" },
  { stage: "Etapa 2", count: 74, label: "Textos triados", delta: "-6 duplicatas", note: "Remoção de registros duplicados" },
  { stage: "Etapa 3", count: 54, label: "Lidos na íntegra", delta: "-20 excluídos", note: "Triagem por título e resumo" },
  { stage: "Etapa 4", count: 24, label: "Referências incluídas", delta: "-30 excluídos", note: "Corpus final da pesquisa (71% ≥ 2018)" },
];

const phases = [
  { id: "TODAS", label: "Todas as Fases (7)" },
  { id: "ENTRADA", label: "1. Entrada" },
  { id: "ROTINA", label: "2. Rotina Acadêmica" },
  { id: "PEDIDOS_ESPECIAIS", label: "3. Pedidos Especiais" },
  { id: "CONCLUSAO", label: "4. Conclusão" },
];

const microprocesses = [
  {
    phase: "ENTRADA",
    phaseLabel: "Entrada",
    name: "1. Matrícula inicial",
    system: "Portal do Candidato",
    input: "Documentação pessoal e comprovação de escolaridade",
    support: "Portal do Candidato para envio digital e conferência inicial",
    output: "Vínculo ativo e geração de matrícula no SIGAA",
  },
  {
    phase: "ROTINA",
    phaseLabel: "Rotina Acadêmica",
    name: "2. Rematrícula",
    system: "SIGAA",
    input: "Grade horária ofertada e pré-requisitos cursados",
    support: "SIGAA para solicitação de turmas e validação de vagas",
    output: "Atestado de matrícula atualizado no semestre",
  },
  {
    phase: "ROTINA",
    phaseLabel: "Rotina Acadêmica",
    name: "3. Acompanhamento de disciplina",
    system: "SIGAA e AVA",
    input: "Plano de ensino, materiais e avaliações",
    support: "SIGAA (frequência/notas) e AVA (atividades e entregas)",
    output: "Histórico de notas, frequência e aprovação",
  },
  {
    phase: "PEDIDOS_ESPECIAIS",
    phaseLabel: "Pedidos Especiais",
    name: "4. Aproveitamento de estudos",
    system: "Formulários + Protocolo + SIGAA",
    input: "Histórico escolar e ementas/planos de ensino",
    support: "Formulários, protocolo e registro final no SIGAA",
    output: "Parecer da Coordenação e dispensa registrada",
  },
  {
    phase: "PEDIDOS_ESPECIAIS",
    phaseLabel: "Pedidos Especiais",
    name: "5. Trancamento",
    system: "Formulários + Protocolo + SIGAA",
    input: "Requerimento justificado dentro do prazo do calendário",
    support: "Formulários institucionais, protocolo e SIGAA",
    output: "Situação acadêmica atualizada para trancado",
  },
  {
    phase: "PEDIDOS_ESPECIAIS",
    phaseLabel: "Pedidos Especiais",
    name: "6. Emissão de documento",
    system: "SIGAA / Protocolo",
    input: "Solicitação de atestado, histórico ou certidão",
    support: "Emissão automatizada no SIGAA ou atendimento via protocolo",
    output: "Documento oficial autenticado",
  },
  {
    phase: "CONCLUSAO",
    phaseLabel: "Conclusão",
    name: "7. TCC e conclusão",
    system: "Repositório + Formulário + Sistemas",
    input: "Versão final do TCC, ata de defesa e nada consta",
    support: "Repositório institucional, formulários e sistemas acadêmicos",
    output: "Colação de grau e emissão do diploma",
  },
];

const filteredMicroprocesses = computed(() =>
  selectedPhase.value === "TODAS"
    ? microprocesses
    : microprocesses.filter((m) => m.phase === selectedPhase.value)
);

const aproveitamentoMermaid = `flowchart TD
  subgraph Estudante
    E1["Reúne histórico e ementas e envia pedido"]
    E2["Corrige documentação devolvida"]
    E3["Recebe parecer de indeferimento"]
  end
  subgraph Secretaria_CRA["Secretaria / CRA"]
    S1["Recebe formulário e confere anexos"]
    D1{"Documentação completa?"}
    S2["Registra deferimento no SIGAA"]
  end
  subgraph Coordenacao_BSI["Coordenação do BSI"]
    C1["Analisa equivalência curricular"]
    D2{"Pedido aprovado?"}
  end
  E1 --> S1
  S1 --> D1
  D1 -- "Não" --> E2
  E2 --> S1
  D1 -- "Sim" --> C1
  C1 --> D2
  D2 -- "Sim" --> S2
  D2 -- "Não" --> E3
  classDef bottleneck fill:#fee2e2,stroke:#dc2626,stroke-width:2px
  class S1,D1,C1 bottleneck`;

const pemmFacilitators = [
  { name: "Desenho", desc: "Fluxos pouco padronizados e orientações dispersas entre páginas." },
  { name: "Executores", desc: "Conhecimento tácito dos servidores sem guia unificado." },
  { name: "Proprietário", desc: "Ausência de dono único ponta a ponta entre CRA e Coordenação." },
  { name: "Infraestrutura", desc: "Sistemas isolados (formulários, e-mail, SIGAA) sem integração." },
  { name: "Métricas", desc: "Inexistência de indicadores de tempo de atendimento e SLA." },
];

const study5w2h = [
  {
    what: "Catálogo único de orientações",
    why: "Eliminar informação espalhada entre páginas e editais",
    where: "Portal do BSI / SIGAA",
    who: "Coordenação BSI e CRA",
    how: "Centralizar requisitos, prazos e modelos em página única",
  },
  {
    what: "Indicadores de atendimento",
    why: "Medir tempo por etapa e identificar gargalos sazonais",
    where: "Painel de Gestão",
    who: "Coordenação BSI",
    how: "Registrar timestamps de protocolo, análise e conclusão",
  },
  {
    what: "Protocolo automático",
    why: "Permitir rastreamento de status pelo estudante",
    where: "Portal de Protocolo",
    who: "Equipe de TI",
    how: "Gerar número único e notificar mudanças de etapa",
  },
  {
    what: "Mapeamento em BPMN",
    why: "Padronizar papéis, decisões e exceções dos 7 microprocessos",
    where: "Repositório de Processos",
    who: "Pesquisadores BSI / CRA",
    how: "Modelagem BPMN 2.0 validada no Camunda Modeler",
  },
  {
    what: "Conferência automática de anexos",
    why: "Evitar devoluções por falta de histórico ou ementa",
    where: "Formulário Digital",
    who: "Equipe de TI",
    how: "Validar campos obrigatórios, formato e tamanho antes do envio",
  },
];

const requirements = [
  { code: "RF01", type: "RF", description: "Catálogo único de orientações e pré-requisitos por microprocesso", problem: "Informação espalhada" },
  { code: "RF02", type: "RF", description: "Geração automática de protocolo eletrônico na submissão", problem: "Pedido sem status" },
  { code: "RF03", type: "RF", description: "Linha do tempo de status visível para estudante e servidores", problem: "Pedido sem status" },
  { code: "RF04", type: "RF", description: "Validação automática de anexos obrigatórios (PDF, tamanho, campos)", problem: "Conferência manual" },
  { code: "RF05", type: "RF", description: "Fila de análise e parecer estruturado para Coordenação do BSI", problem: "Conferência manual" },
  { code: "RF06", type: "RF", description: "Notificações automáticas de devolução, deferimento ou indeferimento", problem: "Pedido sem status" },
  { code: "RF07", type: "RF", description: "Painel de indicadores de SLA e tempo médio por etapa", problem: "Falta de medição" },
  { code: "RF08", type: "RF", description: "Integração ou exportação padronizada para registro no SIGAA", problem: "Conferência manual" },
  { code: "RNF01", type: "RNF", description: "Conformidade com LGPD e controle de acesso por perfil (RBAC)", problem: "LGPD / Acessibilidade / Segurança" },
  { code: "RNF02", type: "RNF", description: "Acessibilidade WCAG AA+ e responsividade mobile", problem: "LGPD / Acessibilidade / Segurança" },
  { code: "RNF03", type: "RNF", description: "Auditoria e trilha de logs de todas as movimentações", problem: "Falta de medição" },
  { code: "RNF04", type: "RNF", description: "Disponibilidade e resiliência com tratamento de falhas", problem: "LGPD / Acessibilidade / Segurança" },
  { code: "RNF05", type: "RNF", description: "Documentação aberta de API e interoperabilidade institucional", problem: "Informação espalhada" },
];

const problemCategories = [
  "Informação espalhada",
  "Pedido sem status",
  "Conferência manual",
  "Falta de medição",
  "LGPD / Acessibilidade / Segurança",
];

const filteredRequirements = computed(() =>
  requirements.filter((r) => {
    const matchType = reqTypeFilter.value === "TODOS" || r.type === reqTypeFilter.value;
    const matchProblem = reqProblemFilter.value === "TODOS" || r.problem === reqProblemFilter.value;
    return matchType && matchProblem;
  })
);

async function enterDemoMode() {
  loadingDemo.value = true;
  try {
    const res = await apiFetch("/auth/demo/", { method: "POST", auth: false });
    setSession(res.access, res.user);
    await navigateTo("/");
  } finally {
    loadingDemo.value = false;
  }
}

async function copyLatexTable() {
  if (!import.meta.client || !researchData.value) return;
  const d = researchData.value;
  const p = d.avg_pemm_scores || {};
  const latex = `\\begin{table}[ht]
\\centering
\\caption{Resultados empíricos da plataforma Fluxa no caso de estudo BSI (IFC Araquari)}
\\label{tab:fluxa-validacao}
\\begin{tabular}{lr}
\\hline
\\textbf{Métrica} & \\textbf{Valor Observado} \\\\
\\hline
Casos acadêmicos analisados & ${d.total_cases} \\\\
Taxa de aceitação humana (5W2H) & ${d.ai_human_acceptance_rate_pct}\\% \\\\
Latência média da IA & ${d.avg_latency_ms} ms \\\\
Custo médio estimado por análise & US\\$ ${Number(d.avg_estimated_cost_usd || 0).toFixed(5)} \\\\
PEMM — Desenho / Executores / Proprietário & ${p.design} / ${p.performers} / ${p.owner} \\\\
PEMM — Infraestrutura / Métricas & ${p.infrastructure} / ${p.metrics} \\\\
\\hline
\\end{tabular}
\\end{table}`;
  await navigator.clipboard.writeText(latex);
  latexCopied.value = true;
  setTimeout(() => {
    latexCopied.value = false;
  }, 2000);
}

onMounted(async () => {
  loadingResearch.value = true;
  try {
    researchData.value = await apiFetch("/public/research/overview/", { auth: false });
  } finally {
    loadingResearch.value = false;
  }
});
</script>

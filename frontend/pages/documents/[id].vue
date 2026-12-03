<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
    <div v-if="loading" class="py-16 text-center text-sm text-slate-500">
      Carregando workspace do processo...
    </div>

    <template v-else-if="doc">
      <!-- Cabeçalho do Workspace -->
      <div class="bg-white border border-slate-200 rounded-2xl p-6 space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-4">
          <div class="space-y-1">
            <div class="flex items-center gap-2 text-xs text-slate-500">
              <NuxtLink to="/" class="hover:text-brand-600">← Documentos</NuxtLink>
              <span>•</span>
              <span class="font-medium text-slate-700">{{ doc.process_type }}</span>
              <span v-if="doc.source_filename">• {{ doc.source_filename }}</span>
            </div>
            <h1 class="text-2xl font-bold text-slate-900">{{ doc.title }}</h1>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <select
              v-if="versions.length > 0"
              v-model="selectedVersionId"
              class="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium"
            >
              <option v-for="v in versions" :key="v.id" :value="v.id">
                v{{ v.version_number }} (Risco {{ v.overall_risk_score }})
              </option>
            </select>

            <button
              v-if="versions.length >= 2"
              type="button"
              @click="compareOpen = true"
              class="px-3.5 py-2 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-sm font-semibold text-slate-700"
            >
              Comparar Versões
            </button>

            <button
              v-if="activeVersion"
              type="button"
              @click="handleExportPdf"
              class="px-3.5 py-2 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-sm font-semibold text-slate-700"
            >
              Exportar PDF
            </button>

            <button
              v-if="activeVersion"
              type="button"
              @click="shareOpen = true"
              class="px-3.5 py-2 rounded-lg border border-[#A7F3D0] bg-[#ECFDF5] hover:bg-[#D1FAE5] text-sm font-semibold text-[#047857]"
            >
              Compartilhar
            </button>

            <button
              type="button"
              :disabled="analyzing"
              @click="runAnalysis"
              class="px-4 py-2 rounded-lg bg-[#047857] hover:bg-[#065F46] text-white text-sm font-semibold shadow-subtle disabled:opacity-50"
            >
              {{ analyzing ? "Analisando com IA..." : "Nova Análise IA" }}
            </button>
          </div>
        </div>

        <!-- Alerta amigável de Rate Limit (429) ou erro -->
        <div
          v-if="rateLimitMessage"
          class="rounded-xl bg-amber-50 border border-amber-300 px-4 py-3 text-sm text-amber-900"
        >
          <strong>Limite do Modo Demonstração:</strong> {{ rateLimitMessage }}
        </div>
        <div
          v-else-if="errorMessage"
          class="rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700"
        >
          {{ errorMessage }}
        </div>

        <!-- Barra discreta de Telemetria de IA -->
        <div
          v-if="activeVersion"
          class="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-[#64748B] pt-3 border-t border-slate-100"
        >
          <span>Modelo: <strong class="font-mono text-[#0F172A]">{{ activeVersion.model_used }}</strong></span>
          <span>•</span>
          <span>Latência: <strong class="font-mono text-[#0F172A]">{{ activeVersion.latency_ms ?? 0 }} ms</strong></span>
          <span>•</span>
          <span>
            Tokens:
            <strong class="font-mono text-[#0F172A]">
              {{ (activeVersion.input_tokens ?? 0) + (activeVersion.output_tokens ?? 0) }}
            </strong>
            <span class="font-mono">({{ activeVersion.input_tokens ?? 0 }} in / {{ activeVersion.output_tokens ?? 0 }} out)</span>
          </span>
          <span>•</span>
          <span>
            Custo estimado:
            <strong class="font-mono text-[#0F172A]">US$ {{ Number(activeVersion.estimated_cost_usd || 0).toFixed(6) }}</strong>
          </span>
        </div>
      </div>

      <div v-if="!activeVersion" class="bg-white border border-slate-200 rounded-2xl p-10 text-center space-y-3">
        <p class="text-slate-700 font-medium">Este documento ainda não possui análises.</p>
        <button
          type="button"
          :disabled="analyzing"
          @click="runAnalysis"
          class="px-4 py-2 rounded-lg bg-brand-600 text-white text-sm font-semibold"
        >
          Gerar Primeira Análise
        </button>
      </div>

      <template v-else>
        <!-- Abas -->
        <div class="border-b border-slate-200 flex gap-6">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            type="button"
            @click="activeTab = tab.id"
            class="pb-3 text-sm font-semibold border-b-2 transition-colors"
            :class="
              activeTab === tab.id
                ? 'border-brand-600 text-brand-700'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            "
          >
            {{ tab.label }}
          </button>
        </div>

        <!-- Aba 1: Diagnóstico + Radar de Maturidade -->
        <div v-if="activeTab === 'diagnosis'" class="space-y-6">
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div class="lg:col-span-2 bg-white border border-slate-200 rounded-xl p-6 space-y-4">
              <div class="flex items-center justify-between">
                <h2 class="text-lg font-bold text-slate-900">Resumo Executivo</h2>
                <span
                  class="px-3 py-1 rounded-full text-xs font-bold"
                  :class="riskBadgeClass(activeVersion.overall_risk_score)"
                >
                  Risco Geral: {{ activeVersion.overall_risk_score }} / 100
                </span>
              </div>
              <p class="text-sm text-slate-700 leading-relaxed whitespace-pre-line">
                {{ activeVersion.summary }}
              </p>
            </div>

            <MaturityRadarChart :scores="activeVersion.maturity_scores" />
          </div>

          <div class="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
            <h2 class="text-lg font-bold text-slate-900">
              Gargalos Identificados ({{ activeVersion.bottlenecks?.length || 0 }})
            </h2>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div
                v-for="b in activeVersion.bottlenecks"
                :key="b.id"
                class="p-4 rounded-xl border border-slate-200 bg-slate-50 space-y-2"
              >
                <div class="flex items-center justify-between gap-2">
                  <span class="text-xs font-bold px-2 py-0.5 rounded bg-red-100 text-red-800">
                    {{ b.severity }}
                  </span>
                  <span class="text-xs text-slate-500 font-medium">{{ b.affected_area }}</span>
                </div>
                <h3 class="font-semibold text-slate-900 text-sm">{{ b.title }}</h3>
                <p class="text-xs text-slate-600">{{ b.description }}</p>
                <p class="text-xs font-medium text-slate-700">Impacto: {{ b.estimated_impact }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Aba 2: Fluxograma As-Is vs To-Be -->
        <div v-else-if="activeTab === 'flowchart'" class="space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <div class="inline-flex rounded-lg bg-slate-200/70 p-1">
              <button
                type="button"
                @click="flowMode = 'as_is'"
                class="px-3 py-1.5 rounded-md text-xs font-semibold transition-all"
                :class="flowMode === 'as_is' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'"
              >
                Atual (As-Is)
              </button>
              <button
                type="button"
                @click="flowMode = 'to_be'"
                class="px-3 py-1.5 rounded-md text-xs font-semibold transition-all"
                :class="flowMode === 'to_be' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'"
              >
                Otimizado (To-Be)
              </button>
              <button
                type="button"
                @click="flowMode = 'side_by_side'"
                class="px-3 py-1.5 rounded-md text-xs font-semibold transition-all"
                :class="flowMode === 'side_by_side' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'"
              >
                Lado a Lado
              </button>
            </div>
          </div>

          <div v-if="flowMode === 'as_is'">
            <ProcessFlowchart :code="activeVersion.mermaid_diagram" label="Fluxo Atual (As-Is)" />
          </div>
          <div v-else-if="flowMode === 'to_be'">
            <ProcessFlowchart :code="activeVersion.mermaid_to_be_diagram" label="Fluxo Otimizado (To-Be)" />
          </div>
          <div v-else class="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <ProcessFlowchart :code="activeVersion.mermaid_diagram" label="Atual (As-Is)" />
            <ProcessFlowchart :code="activeVersion.mermaid_to_be_diagram" label="Otimizado (To-Be)" />
          </div>
        </div>

        <!-- Aba 3: Plano 5W2H -->
        <div v-else-if="activeTab === '5w2h'" class="fluxa-card overflow-hidden">
          <div class="overflow-x-auto max-h-[560px]">
            <table class="fluxa-table min-w-full divide-y divide-slate-200 text-xs">
              <thead class="bg-slate-50 text-slate-600 uppercase">
                <tr>
                  <th class="px-4 py-3 text-left font-semibold">O quê (What)</th>
                  <th class="px-4 py-3 text-left font-semibold">Por quê (Why)</th>
                  <th class="px-4 py-3 text-left font-semibold">Quem / Onde / Quando</th>
                  <th class="px-4 py-3 text-left font-semibold">Como (How)</th>
                  <th class="px-4 py-3 text-left font-semibold">Custo</th>
                  <th class="px-4 py-3 text-left font-semibold">Status</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200">
                <tr v-for="item in activeVersion.action_items" :key="item.id" class="hover:bg-slate-50">
                  <td class="px-4 py-3 font-semibold text-slate-900">
                    {{ item.what }}
                    <div class="text-[11px] font-normal text-slate-500 mt-0.5">Prioridade: {{ item.priority }}</div>
                  </td>
                  <td class="px-4 py-3 text-slate-600">{{ item.why }}</td>
                  <td class="px-4 py-3 text-slate-600 space-y-0.5">
                    <div><strong>Quem:</strong> {{ item.who }}</div>
                    <div><strong>Onde:</strong> {{ item.where }}</div>
                    <div><strong>Quando:</strong> {{ item.when }}</div>
                  </td>
                  <td class="px-4 py-3 text-slate-600">{{ item.how }}</td>
                  <td class="px-4 py-3 text-slate-700">{{ item.how_much }}</td>
                  <td class="px-4 py-3">
                    <select
                      :value="item.status"
                      @change="updateActionStatus(item, ($event.target as HTMLSelectElement).value)"
                      class="rounded-md border border-slate-300 bg-white px-2 py-1 text-xs font-medium"
                    >
                      <option value="PENDENTE">Pendente</option>
                      <option value="EM_ANDAMENTO">Em Andamento</option>
                      <option value="CONCLUIDO">Concluído</option>
                    </select>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </template>

      <VersionComparatorModal
        :open="compareOpen"
        :document-id="doc.id"
        :versions="versions"
        @close="compareOpen = false"
      />

      <ShareModal
        :open="shareOpen"
        :version="activeVersion"
        @close="shareOpen = false"
        @updated="onShareUpdated"
      />
    </template>
  </div>
</template>

<script setup lang="ts">
const route = useRoute();
const { accessToken, apiFetch, downloadPdf } = useApi();

const doc = ref<any>(null);
const loading = ref(true);
const analyzing = ref(false);
const selectedVersionId = ref<string>("");
const activeTab = ref<"diagnosis" | "flowchart" | "5w2h">("diagnosis");
const flowMode = ref<"as_is" | "to_be" | "side_by_side">("as_is");
const compareOpen = ref(false);
const shareOpen = ref(false);
const rateLimitMessage = ref("");
const errorMessage = ref("");

const tabs = [
  { id: "diagnosis" as const, label: "Diagnóstico & Maturidade" },
  { id: "flowchart" as const, label: "Fluxograma (As-Is / To-Be)" },
  { id: "5w2h" as const, label: "Plano 5W2H" },
];

const versions = computed(() => doc.value?.versions || []);
const activeVersion = computed(() =>
  versions.value.find((v: any) => v.id === selectedVersionId.value) || versions.value[0] || null
);

function riskBadgeClass(score: number) {
  if (score >= 70) return "bg-red-50 text-red-700 border border-red-200";
  if (score >= 45) return "bg-amber-50 text-amber-700 border border-amber-200";
  return "bg-emerald-50 text-emerald-700 border border-emerald-200";
}

async function loadDocument() {
  if (!accessToken.value) {
    await navigateTo("/login");
    return;
  }
  loading.value = true;
  try {
    doc.value = await apiFetch(`/documents/${route.params.id}/`);
    if (doc.value.versions?.length) {
      selectedVersionId.value = doc.value.versions[0].id;
    }
  } finally {
    loading.value = false;
  }
}

async function runAnalysis() {
  if (!doc.value) return;
  analyzing.value = true;
  rateLimitMessage.value = "";
  errorMessage.value = "";
  try {
    const newVersion = await apiFetch(`/documents/${doc.value.id}/analyze/`, {
      method: "POST",
    });
    doc.value.versions = [newVersion, ...(doc.value.versions || [])];
    selectedVersionId.value = newVersion.id;
  } catch (err: any) {
    if (err?.status === 429) {
      rateLimitMessage.value = err.detail;
    } else {
      errorMessage.value = err?.detail || "Falha ao executar análise com IA.";
    }
  } finally {
    analyzing.value = false;
  }
}

async function handleExportPdf() {
  if (!activeVersion.value) return;
  await downloadPdf(
    activeVersion.value.id,
    `fluxa-v${activeVersion.value.version_number}.pdf`
  );
}

async function updateActionStatus(item: any, newStatus: string) {
  const updated = await apiFetch(`/action-items/${item.id}/`, {
    method: "PATCH",
    body: JSON.stringify({ status: newStatus }),
  });
  item.status = updated.status;
}

function onShareUpdated(payload: { is_public: boolean; share_token: string | null }) {
  if (activeVersion.value) {
    activeVersion.value.is_public = payload.is_public;
    activeVersion.value.share_token = payload.share_token;
  }
}

onMounted(loadDocument);
</script>

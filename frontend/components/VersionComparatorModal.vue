<template>
  <div v-if="open" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
    <div class="bg-white rounded-2xl shadow-xl w-full max-w-4xl max-h-[90vh] flex flex-col overflow-hidden border border-slate-200">
      <div class="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
        <div>
          <h3 class="text-lg font-semibold text-slate-900">Comparador de Versões (Diff)</h3>
          <p class="text-xs text-slate-500">Compare evolução de risco, gargalos e plano 5W2H entre versões.</p>
        </div>
        <button
          type="button"
          @click="$emit('close')"
          class="text-slate-400 hover:text-slate-600 text-xl leading-none"
        >
          ×
        </button>
      </div>

      <div class="p-6 overflow-y-auto space-y-5">
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 bg-slate-50 p-4 rounded-xl border border-slate-200">
          <div>
            <label class="block text-xs font-semibold text-slate-600 mb-1">Versão Base</label>
            <select
              v-model="baseId"
              class="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option v-for="v in versions" :key="v.id" :value="v.id">
                v{{ v.version_number }} — Risco {{ v.overall_risk_score }}/100
              </option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-semibold text-slate-600 mb-1">Versão Alvo</label>
            <select
              v-model="targetId"
              class="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option v-for="v in versions" :key="v.id" :value="v.id">
                v{{ v.version_number }} — Risco {{ v.overall_risk_score }}/100
              </option>
            </select>
          </div>
        </div>

        <div v-if="loading" class="text-center py-8 text-sm text-slate-500">
          Calculando diferenças entre versões...
        </div>

        <div v-else-if="errorMsg" class="rounded-lg bg-red-50 border border-red-200 p-3 text-sm text-red-700">
          {{ errorMsg }}
        </div>

        <div v-else-if="diff" class="space-y-5">
          <!-- Delta de Risco -->
          <div class="rounded-xl border p-4 flex flex-wrap items-center justify-between gap-4" :class="deltaCardClass">
            <div>
              <div class="text-xs font-semibold uppercase tracking-wide opacity-80">Evolução do Score de Risco</div>
              <div class="text-2xl font-bold mt-0.5">
                {{ diff.risk_score_delta > 0 ? `+${diff.risk_score_delta}` : diff.risk_score_delta }} pts
              </div>
              <div class="text-xs mt-1">
                v{{ diff.base.version_number }} ({{ diff.base.overall_risk_score }}) →
                v{{ diff.target.version_number }} ({{ diff.target.overall_risk_score }})
              </div>
            </div>
            <div class="text-sm font-medium">
              <span v-if="diff.risk_score_delta < 0">Risco reduzido</span>
              <span v-else-if="diff.risk_score_delta > 0">Risco aumentou</span>
              <span v-else>Risco estável</span>
            </div>
          </div>

          <!-- Gargalos Lado a Lado -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div class="border border-slate-200 rounded-xl p-4">
              <h4 class="text-sm font-semibold text-slate-900 mb-2">
                Gargalos v{{ diff.base.version_number }} ({{ diff.base.bottlenecks.length }})
              </h4>
              <ul class="space-y-2 text-xs">
                <li
                  v-for="b in diff.base.bottlenecks"
                  :key="b.id"
                  class="p-2 rounded-lg bg-slate-50 border border-slate-100"
                >
                  <span class="font-semibold text-slate-800">{{ b.title }}</span>
                  <span class="ml-2 text-slate-500">({{ b.severity }} • {{ b.affected_area }})</span>
                </li>
              </ul>
            </div>

            <div class="border border-slate-200 rounded-xl p-4">
              <h4 class="text-sm font-semibold text-slate-900 mb-2">
                Gargalos v{{ diff.target.version_number }} ({{ diff.target.bottlenecks.length }})
              </h4>
              <ul class="space-y-2 text-xs">
                <li
                  v-for="b in diff.target.bottlenecks"
                  :key="b.id"
                  class="p-2 rounded-lg bg-slate-50 border border-slate-100"
                >
                  <span class="font-semibold text-slate-800">{{ b.title }}</span>
                  <span class="ml-2 text-slate-500">({{ b.severity }} • {{ b.affected_area }})</span>
                </li>
              </ul>
            </div>
          </div>

          <!-- Resumo 5W2H -->
          <div class="border border-slate-200 rounded-xl p-4 bg-slate-50">
            <h4 class="text-sm font-semibold text-slate-900 mb-3">Resumo do Plano 5W2H</h4>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div class="bg-white p-3 rounded-lg border border-slate-200">
                <div class="font-semibold text-slate-800 mb-1">
                  Base (v{{ diff.base.version_number }}) — {{ diff.base.action_items_summary.total }} ações
                </div>
                <div class="text-slate-600">
                  Pendentes: {{ diff.base.action_items_summary.by_status.PENDENTE }} |
                  Em andamento: {{ diff.base.action_items_summary.by_status.EM_ANDAMENTO }} |
                  Concluídas: {{ diff.base.action_items_summary.by_status.CONCLUIDO }}
                </div>
              </div>
              <div class="bg-white p-3 rounded-lg border border-slate-200">
                <div class="font-semibold text-slate-800 mb-1">
                  Alvo (v{{ diff.target.version_number }}) — {{ diff.target.action_items_summary.total }} ações
                </div>
                <div class="text-slate-600">
                  Pendentes: {{ diff.target.action_items_summary.by_status.PENDENTE }} |
                  Em andamento: {{ diff.target.action_items_summary.by_status.EM_ANDAMENTO }} |
                  Concluídas: {{ diff.target.action_items_summary.by_status.CONCLUIDO }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const props = defineProps<{
  open: boolean;
  documentId: string;
  versions: any[];
}>();

defineEmits<{ (e: "close"): void }>();

const { apiFetch } = useApi();

const baseId = ref("");
const targetId = ref("");
const loading = ref(false);
const errorMsg = ref("");
const diff = ref<any>(null);

const deltaCardClass = computed(() => {
  if (!diff.value) return "bg-slate-50 border-slate-200 text-slate-900";
  if (diff.value.risk_score_delta < 0) return "bg-emerald-50 border-emerald-200 text-emerald-900";
  if (diff.value.risk_score_delta > 0) return "bg-red-50 border-red-200 text-red-900";
  return "bg-slate-50 border-slate-200 text-slate-900";
});

async function loadCompare() {
  if (!baseId.value || !targetId.value || !props.open) return;
  loading.value = true;
  errorMsg.value = "";
  try {
    diff.value = await apiFetch(
      `/documents/${props.documentId}/compare/?base=${baseId.value}&target=${targetId.value}`
    );
  } catch (err: any) {
    errorMsg.value = err?.detail || "Erro ao comparar versões.";
  } finally {
    loading.value = false;
  }
}

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen && props.versions.length >= 2) {
      const sorted = [...props.versions].sort((a, b) => a.version_number - b.version_number);
      baseId.value = sorted[0].id;
      targetId.value = sorted[sorted.length - 1].id;
      loadCompare();
    }
  }
);

watch([baseId, targetId], loadCompare);
</script>

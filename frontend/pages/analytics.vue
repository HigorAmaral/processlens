<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
    <div>
      <h1 class="text-2xl font-bold text-slate-900">Observabilidade & Métricas de IA</h1>
      <p class="text-sm text-slate-500">
        Visão consolidada de volume, latência, consumo de tokens, custo estimado e evolução dos planos 5W2H.
      </p>
    </div>

    <div v-if="loading" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
      <div v-for="i in 5" :key="i" class="h-28 rounded-xl bg-white border border-slate-200 animate-pulse" />
    </div>

    <template v-else-if="overview">
      <!-- KPI Cards -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        <div class="bg-white border border-slate-200 rounded-xl p-5">
          <div class="text-xs font-semibold text-slate-500 uppercase">Total de Análises</div>
          <div class="text-2xl font-bold text-slate-900 mt-1">{{ overview.total_analyses }}</div>
          <div class="text-xs text-slate-500 mt-1">{{ overview.total_documents }} documento(s)</div>
        </div>

        <div class="bg-white border border-slate-200 rounded-xl p-5">
          <div class="text-xs font-semibold text-slate-500 uppercase">Latência Média</div>
          <div class="text-2xl font-bold text-slate-900 mt-1">{{ overview.avg_latency_ms }} ms</div>
          <div class="text-xs text-slate-500 mt-1">Risco médio: {{ overview.avg_risk_score }}/100</div>
        </div>

        <div class="bg-white border border-slate-200 rounded-xl p-5">
          <div class="text-xs font-semibold text-slate-500 uppercase">Tokens Consumidos</div>
          <div class="text-2xl font-bold text-slate-900 mt-1">
            {{ (overview.total_input_tokens + overview.total_output_tokens).toLocaleString("pt-BR") }}
          </div>
          <div class="text-xs text-slate-500 mt-1">
            {{ overview.total_input_tokens }} in / {{ overview.total_output_tokens }} out
          </div>
        </div>

        <div class="bg-white border border-slate-200 rounded-xl p-5">
          <div class="text-xs font-semibold text-slate-500 uppercase">Custo Estimado</div>
          <div class="text-2xl font-bold text-slate-900 mt-1">
            US$ {{ overview.total_estimated_cost_usd.toFixed(4) }}
          </div>
          <div class="text-xs text-slate-500 mt-1">Baseado nos tokens reais</div>
        </div>

        <div class="bg-white border border-slate-200 rounded-xl p-5">
          <div class="text-xs font-semibold text-slate-500 uppercase">Ações 5W2H Concluídas</div>
          <div class="text-2xl font-bold text-emerald-600 mt-1">
            {{ overview.action_items_summary.completion_rate_pct }}%
          </div>
          <div class="text-xs text-slate-500 mt-1">
            {{ overview.action_items_summary.by_status.CONCLUIDO }} de {{ overview.action_items_summary.total }} ações
          </div>
        </div>
      </div>

      <AnalyticsCharts
        :bottlenecks-by-severity="overview.bottlenecks_by_severity"
        :top-affected-areas="overview.top_affected_areas"
      />
    </template>
  </div>
</template>

<script setup lang="ts">
const { accessToken, apiFetch } = useApi();

const overview = ref<any>(null);
const loading = ref(true);

onMounted(async () => {
  if (!accessToken.value) {
    await navigateTo("/login");
    return;
  }
  loading.value = true;
  try {
    overview.value = await apiFetch("/analytics/overview/");
  } finally {
    loading.value = false;
  }
});
</script>

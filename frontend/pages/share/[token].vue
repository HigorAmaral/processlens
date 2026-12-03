<template>
  <div class="min-h-screen bg-slate-50 py-8 px-4 sm:px-6 lg:px-8">
    <div class="max-w-6xl mx-auto space-y-6">
      <!-- Selo público -->
      <div class="flex flex-wrap items-center justify-between gap-2 bg-[#0F172A] text-white px-5 py-3 rounded-xl text-xs">
        <div class="flex items-center gap-2.5">
          <span class="px-2 py-0.5 rounded bg-[#047857] font-display font-bold">Fluxa</span>
          <span>Visualização pública gerada pela Fluxa (somente leitura)</span>
        </div>
        <div class="flex items-center gap-4">
          <NuxtLink to="/pesquisa" class="underline text-emerald-300 hover:text-white">
            Estudo BSI • IFC
          </NuxtLink>
          <NuxtLink to="/login" class="underline text-slate-200 hover:text-white">
            Acessar plataforma →
          </NuxtLink>
        </div>
      </div>

      <div v-if="loading" class="py-20 text-center text-sm text-slate-500">
        Carregando relatório público...
      </div>

      <div v-else-if="notFound" class="bg-white border border-slate-200 rounded-2xl p-12 text-center space-y-2">
        <h1 class="text-xl font-bold text-slate-900">Link não encontrado ou revogado</h1>
        <p class="text-sm text-slate-500">
          Esta análise não está mais disponível publicamente.
        </p>
      </div>

      <template v-else-if="analysis">
        <div class="bg-white border border-slate-200 rounded-2xl p-6 flex flex-wrap items-center justify-between gap-4">
          <div>
            <div class="text-xs text-slate-500">
              {{ analysis.process_type }} • Versão v{{ analysis.version_number }}
            </div>
            <h1 class="text-2xl font-bold text-slate-900 mt-1">{{ analysis.document_title }}</h1>
          </div>
          <span class="px-4 py-1.5 rounded-full text-sm font-bold bg-slate-100 text-slate-900">
            Risco Geral: {{ analysis.overall_risk_score }} / 100
          </span>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div class="lg:col-span-2 bg-white border border-slate-200 rounded-xl p-6 space-y-3">
            <h2 class="text-lg font-bold text-slate-900">Resumo Executivo</h2>
            <p class="text-sm text-slate-700 leading-relaxed whitespace-pre-line">
              {{ analysis.summary }}
            </p>
          </div>
          <MaturityRadarChart :scores="analysis.maturity_scores" />
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <ProcessFlowchart :code="analysis.mermaid_diagram" label="Fluxo Atual (As-Is)" />
          <ProcessFlowchart :code="analysis.mermaid_to_be_diagram" label="Fluxo Otimizado (To-Be)" />
        </div>

        <div class="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
          <h2 class="text-lg font-bold text-slate-900">Gargalos Identificados</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div
              v-for="b in analysis.bottlenecks"
              :key="b.id"
              class="p-4 rounded-xl border border-slate-200 bg-slate-50 space-y-1.5"
            >
              <div class="flex justify-between text-xs">
                <span class="font-bold text-red-700">{{ b.severity }}</span>
                <span class="text-slate-500">{{ b.affected_area }}</span>
              </div>
              <div class="font-semibold text-sm text-slate-900">{{ b.title }}</div>
              <div class="text-xs text-slate-600">{{ b.description }}</div>
            </div>
          </div>
        </div>

        <div class="bg-white border border-slate-200 rounded-xl overflow-hidden">
          <div class="px-6 py-4 border-b border-slate-200">
            <h2 class="text-lg font-bold text-slate-900">Plano de Ação 5W2H</h2>
          </div>
          <div class="overflow-x-auto">
            <table class="min-w-full divide-y divide-slate-200 text-xs">
              <thead class="bg-slate-50 text-slate-600 uppercase">
                <tr>
                  <th class="px-4 py-3 text-left font-semibold">O quê</th>
                  <th class="px-4 py-3 text-left font-semibold">Por quê</th>
                  <th class="px-4 py-3 text-left font-semibold">Quem / Quando</th>
                  <th class="px-4 py-3 text-left font-semibold">Status</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200">
                <tr v-for="item in analysis.action_items" :key="item.id">
                  <td class="px-4 py-3 font-semibold text-slate-900">{{ item.what }}</td>
                  <td class="px-4 py-3 text-slate-600">{{ item.why }}</td>
                  <td class="px-4 py-3 text-slate-600">{{ item.who }} • {{ item.when }}</td>
                  <td class="px-4 py-3 font-semibold text-slate-700">{{ item.status }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
const route = useRoute();
const { apiFetch } = useApi();

const analysis = ref<any>(null);
const loading = ref(true);
const notFound = ref(false);

onMounted(async () => {
  loading.value = true;
  try {
    analysis.value = await apiFetch(`/public/analyses/${route.params.token}/`, {
      auth: false,
    });
  } catch {
    notFound.value = true;
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-[#0F172A]">Documentos de Processos</h1>
        <p class="text-sm text-[#475569]">
          Envie PDFs, DOCX, TXT ou cole descrições para diagnosticar gargalos, maturidade PEMM e gerar planos 5W2H.
        </p>
      </div>
      <button
        type="button"
        @click="modalOpen = true"
        class="px-4 py-2.5 rounded-xl bg-[#047857] hover:bg-[#065F46] text-white text-sm font-semibold shadow-subtle transition-colors"
      >
        + Novo Documento
      </button>
    </div>

    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div v-for="i in 3" :key="i" class="h-36 rounded-xl bg-white border border-slate-200 animate-pulse" />
    </div>

    <div
      v-else-if="documents.length === 0"
      class="bg-white border border-dashed border-slate-300 rounded-2xl p-12 text-center space-y-3"
    >
      <p class="text-slate-700 font-medium">Nenhum documento cadastrado ainda.</p>
      <p class="text-sm text-slate-500">Crie seu primeiro processo para gerar diagnósticos e fluxogramas com IA.</p>
      <button
        type="button"
        @click="modalOpen = true"
        class="px-4 py-2 rounded-lg bg-brand-600 text-white text-sm font-semibold"
      >
        Criar Primeiro Documento
      </button>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
      <NuxtLink
        v-for="doc in documents"
        :key="doc.id"
        :to="`/documents/${doc.id}`"
        class="group bg-white border border-slate-200 rounded-xl p-5 hover:border-brand-400 hover:shadow-md transition-all flex flex-col justify-between gap-4"
      >
        <div class="space-y-2">
          <div class="flex items-start justify-between gap-2">
            <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700">
              {{ doc.process_type }}
            </span>
            <span
              v-if="doc.latest_risk_score !== null"
              class="text-xs font-bold px-2.5 py-0.5 rounded-full"
              :class="riskBadgeClass(doc.latest_risk_score)"
            >
              Risco {{ doc.latest_risk_score }}/100
            </span>
          </div>
          <h2 class="text-base font-bold text-[#0F172A] group-hover:text-[#047857] transition-colors">
            {{ doc.title }}
          </h2>
          <p v-if="doc.source_filename" class="font-mono text-xs text-[#64748B] truncate">
            {{ doc.source_filename }}
          </p>
        </div>

        <div class="flex items-center justify-between text-xs text-[#64748B] pt-3 border-t border-slate-100">
          <span class="font-mono">{{ doc.versions_count }} versão(ões)</span>
          <span class="font-semibold text-[#047857] group-hover:underline">Abrir Workspace →</span>
        </div>
      </NuxtLink>
    </div>

    <NewDocumentModal :open="modalOpen" @close="modalOpen = false" @created="onDocumentCreated" />
  </div>
</template>

<script setup lang="ts">
const { accessToken, apiFetch } = useApi();

const documents = ref<any[]>([]);
const loading = ref(true);
const modalOpen = ref(false);

function riskBadgeClass(score: number) {
  if (score >= 70) return "bg-red-50 text-red-700 border border-red-200";
  if (score >= 45) return "bg-amber-50 text-amber-700 border border-amber-200";
  return "bg-emerald-50 text-emerald-700 border border-emerald-200";
}

async function fetchDocuments() {
  if (!accessToken.value) {
    await navigateTo("/login");
    return;
  }
  loading.value = true;
  try {
    documents.value = await apiFetch("/documents/");
  } finally {
    loading.value = false;
  }
}

async function onDocumentCreated(created: any) {
  await navigateTo(`/documents/${created.id}`);
}

onMounted(fetchDocuments);
</script>

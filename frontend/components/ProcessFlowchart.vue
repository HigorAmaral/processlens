<template>
  <div class="fluxa-card overflow-hidden">
    <div class="px-4 py-2.5 bg-slate-50 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2">
      <span class="text-xs font-semibold uppercase tracking-wide text-[#475569]">
        {{ label || "Diagrama do Processo" }}
      </span>
      <div class="flex items-center gap-1.5">
        <button
          type="button"
          @click="zoom = Math.max(0.5, Number((zoom - 0.15).toFixed(2)))"
          aria-label="Diminuir zoom do fluxograma"
          class="px-2 py-1 rounded border border-slate-200 bg-white text-xs font-mono font-medium text-[#475569] hover:text-[#0F172A] hover:bg-slate-100"
        >
          -
        </button>
        <span class="font-mono text-xs text-[#64748B] w-11 text-center">{{ Math.round(zoom * 100) }}%</span>
        <button
          type="button"
          @click="zoom = Math.min(2.0, Number((zoom + 0.15).toFixed(2)))"
          aria-label="Aumentar zoom do fluxograma"
          class="px-2 py-1 rounded border border-slate-200 bg-white text-xs font-mono font-medium text-[#475569] hover:text-[#0F172A] hover:bg-slate-100"
        >
          +
        </button>
        <button
          type="button"
          @click="zoom = 1"
          class="px-2.5 py-1 rounded border border-slate-200 bg-white text-xs font-medium text-[#475569] hover:text-[#0F172A] hover:bg-slate-100"
        >
          Reset
        </button>
        <button
          type="button"
          @click="copyCode"
          class="px-2.5 py-1 rounded border border-[#A7F3D0] bg-[#ECFDF5] text-xs font-medium text-[#047857] hover:bg-[#D1FAE5]"
        >
          {{ copied ? "Copiado!" : "Copiar código Mermaid" }}
        </button>
      </div>
    </div>

    <ClientOnly>
      <div class="p-4 overflow-auto min-h-[280px] bg-white">
        <div v-if="!code?.trim()" class="text-sm text-slate-500 py-10 text-center">
          Nenhum diagrama Mermaid disponível para esta versão.
        </div>

        <div v-else-if="renderError" class="space-y-3">
          <div class="rounded-lg bg-amber-50 border border-amber-200 px-3 py-2 text-xs text-amber-800">
            Não foi possível renderizar o fluxograma visualmente ({{ renderError }}). Exibindo código-fonte Mermaid abaixo:
          </div>
          <pre class="bg-slate-900 text-slate-100 text-xs p-4 rounded-lg overflow-x-auto">{{ code }}</pre>
        </div>

        <div
          v-else
          class="origin-top-left transition-transform duration-150"
          :style="{ transform: `scale(${zoom})` }"
          v-html="svgHtml"
        />
      </div>
      <template #fallback>
        <div class="p-8 text-center text-sm text-slate-400">Carregando fluxograma...</div>
      </template>
    </ClientOnly>
  </div>
</template>

<script setup lang="ts">
const props = defineProps<{
  code: string;
  label?: string;
}>();

const zoom = ref(1);
const copied = ref(false);
const svgHtml = ref("");
const renderError = ref("");

async function renderDiagram() {
  if (!import.meta.client) return;
  renderError.value = "";
  svgHtml.value = "";

  const diagramText = (props.code || "").trim();
  if (!diagramText) return;

  try {
    const mermaid = (await import("mermaid")).default;
    mermaid.initialize({
      startOnLoad: false,
      theme: "neutral",
      securityLevel: "loose",
    });
    const uniqueId = `pl-mermaid-${Math.random().toString(36).slice(2, 10)}`;
    const { svg } = await mermaid.render(uniqueId, diagramText);
    svgHtml.value = svg;
  } catch (err: any) {
    renderError.value = err?.message || "Sintaxe inválida";
  }
}

async function copyCode() {
  if (!import.meta.client || !props.code) return;
  await navigator.clipboard.writeText(props.code);
  copied.value = true;
  setTimeout(() => {
    copied.value = false;
  }, 1800);
}

onMounted(renderDiagram);
watch(() => props.code, renderDiagram);
</script>

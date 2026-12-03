<template>
  <div v-if="open" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
    <div class="bg-white rounded-2xl shadow-xl w-full max-w-lg overflow-hidden border border-slate-200">
      <div class="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
        <h3 class="text-lg font-semibold text-slate-900">Compartilhar Análise Pública</h3>
        <button
          type="button"
          @click="$emit('close')"
          class="text-slate-400 hover:text-slate-600 text-xl leading-none"
        >
          ×
        </button>
      </div>

      <div class="p-6 space-y-5">
        <div class="flex items-center justify-between gap-4 p-4 rounded-xl bg-slate-50 border border-slate-200">
          <div>
            <div class="text-sm font-semibold text-slate-900">Link público somente leitura</div>
            <div class="text-xs text-slate-500">
              Qualquer pessoa com o link poderá visualizar o diagnóstico, sem login e sem permissão de edição.
            </div>
          </div>
          <button
            type="button"
            :disabled="toggling"
            @click="toggleShare"
            class="px-3.5 py-2 rounded-lg text-xs font-semibold transition-colors"
            :class="
              isPublic
                ? 'bg-[#FEF2F2] text-[#DC2626] border border-red-200 hover:bg-red-100'
                : 'bg-[#047857] text-white hover:bg-[#065F46]'
            "
          >
            {{ toggling ? "Atualizando..." : isPublic ? "Revogar Link" : "Ativar Link" }}
          </button>
        </div>

        <div v-if="isPublic && publicUrl" class="space-y-2">
          <label class="block text-xs font-semibold text-slate-600">URL Pública</label>
          <div class="flex gap-2">
            <input
              :value="publicUrl"
              readonly
              class="flex-1 rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-xs text-slate-700"
            />
            <button
              type="button"
              @click="copyUrl"
              class="px-3 py-2 rounded-lg bg-slate-900 text-white text-xs font-semibold hover:bg-slate-800"
            >
              {{ copied ? "Copiado!" : "Copiar" }}
            </button>
          </div>
        </div>

        <div v-if="errorMsg" class="text-xs text-red-600">{{ errorMsg }}</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const props = defineProps<{
  open: boolean;
  version: any;
}>();

const emit = defineEmits<{
  (e: "close"): void;
  (e: "updated", payload: { is_public: boolean; share_token: string | null }): void;
}>();

const { apiFetch } = useApi();

const toggling = ref(false);
const copied = ref(false);
const errorMsg = ref("");

const isPublic = computed(() => Boolean(props.version?.is_public));
const publicUrl = computed(() => {
  if (!props.version?.share_token || !import.meta.client) return "";
  return `${window.location.origin}/share/${props.version.share_token}`;
});

async function toggleShare() {
  if (!props.version) return;
  toggling.value = true;
  errorMsg.value = "";
  try {
    const res = await apiFetch(`/analyses/${props.version.id}/share/`, {
      method: "POST",
      body: JSON.stringify({ is_public: !isPublic.value }),
    });
    emit("updated", res);
  } catch (err: any) {
    errorMsg.value = err?.detail || "Erro ao atualizar compartilhamento.";
  } finally {
    toggling.value = false;
  }
}

async function copyUrl() {
  if (!publicUrl.value || !import.meta.client) return;
  await navigator.clipboard.writeText(publicUrl.value);
  copied.value = true;
  setTimeout(() => {
    copied.value = false;
  }, 1800);
}
</script>

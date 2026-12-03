<template>
  <div v-if="open" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
    <div class="bg-white rounded-2xl shadow-xl w-full max-w-2xl overflow-hidden border border-slate-200">
      <div class="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
        <h3 class="text-lg font-semibold text-slate-900">Novo Documento de Processo</h3>
        <button
          type="button"
          @click="$emit('close')"
          class="text-slate-400 hover:text-slate-600 text-xl leading-none"
        >
          ×
        </button>
      </div>

      <form @submit.prevent="submitForm" class="p-6 space-y-5">
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">Título do Processo *</label>
            <input
              v-model="title"
              type="text"
              required
              placeholder="Ex.: Onboarding de Clientes"
              class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">Área / Tipo</label>
            <input
              v-model="processType"
              type="text"
              placeholder="Ex.: Operações, Financeiro, RH"
              class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>
        </div>

        <!-- Alternância Colar Texto vs Enviar Arquivo -->
        <div>
          <div class="inline-flex rounded-lg bg-slate-100 p-1 mb-3">
            <button
              type="button"
              @click="mode = 'text'"
              class="px-3 py-1.5 rounded-md text-xs font-semibold transition-all"
              :class="mode === 'text' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600 hover:text-slate-900'"
            >
              Colar Texto
            </button>
            <button
              type="button"
              @click="mode = 'file'"
              class="px-3 py-1.5 rounded-md text-xs font-semibold transition-all"
              :class="mode === 'file' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600 hover:text-slate-900'"
            >
              Enviar Arquivo (PDF, DOCX, TXT)
            </button>
          </div>

          <div v-if="mode === 'text'">
            <textarea
              v-model="rawText"
              rows="7"
              placeholder="Descreva as etapas do processo atual, responsáveis, ferramentas e gargalos..."
              class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          <div
            v-else
            @dragover.prevent="dragging = true"
            @dragleave.prevent="dragging = false"
            @drop.prevent="onDrop"
            class="border-2 border-dashed rounded-xl p-6 text-center transition-colors cursor-pointer"
            :class="dragging ? 'border-brand-500 bg-brand-50' : 'border-slate-300 hover:border-slate-400 bg-slate-50'"
            @click="fileInput?.click()"
          >
            <input
              ref="fileInput"
              type="file"
              accept=".pdf,.docx,.txt"
              class="hidden"
              @change="onFileSelect"
            />
            <div class="text-sm text-slate-700 font-medium">
              <span v-if="selectedFile">
                Arquivo selecionado: <strong class="text-brand-700">{{ selectedFile.name }}</strong>
                ({{ formatSize(selectedFile.size) }})
              </span>
              <span v-else>
                Arraste e solte um arquivo aqui, ou <span class="text-brand-600 underline">clique para selecionar</span>
              </span>
            </div>
            <p class="text-xs text-slate-500 mt-1">Formatos aceitos: .pdf, .docx, .txt (máx. 5 MB)</p>
          </div>
        </div>

        <div v-if="errorMsg" class="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
          {{ errorMsg }}
        </div>

        <div class="flex justify-end gap-3 pt-2">
          <button
            type="button"
            @click="$emit('close')"
            class="px-4 py-2 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-100 border border-slate-200"
          >
            Cancelar
          </button>
          <button
            type="submit"
            :disabled="submitting"
            class="px-4 py-2 rounded-lg text-sm font-semibold text-white bg-[#047857] hover:bg-[#065F46] disabled:opacity-50"
          >
            {{ submitting ? "Salvando..." : "Criar Documento" }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
const props = defineProps<{ open: boolean }>();
const emit = defineEmits<{
  (e: "close"): void;
  (e: "created", doc: any): void;
}>();

const { apiFetch } = useApi();

const title = ref("");
const processType = ref("Operacional");
const mode = ref<"text" | "file">("text");
const rawText = ref("");
const selectedFile = ref<File | null>(null);
const dragging = ref(false);
const submitting = ref(false);
const errorMsg = ref("");
const fileInput = ref<HTMLInputElement | null>(null);

const MAX_BYTES = 5 * 1024 * 1024;
const ALLOWED_EXTS = [".pdf", ".docx", ".txt"];

function validateFile(file: File): string | null {
  const lower = file.name.toLowerCase();
  if (!ALLOWED_EXTS.some((ext) => lower.endsWith(ext))) {
    return "Formato inválido. Envie apenas .pdf, .docx ou .txt.";
  }
  if (file.size === 0) {
    return "O arquivo selecionado está vazio.";
  }
  if (file.size > MAX_BYTES) {
    return "O arquivo excede o limite máximo de 5 MB.";
  }
  return null;
}

function handleFile(file: File | undefined) {
  errorMsg.value = "";
  if (!file) return;
  const err = validateFile(file);
  if (err) {
    errorMsg.value = err;
    selectedFile.value = null;
    return;
  }
  selectedFile.value = file;
}

function onFileSelect(e: Event) {
  const target = e.target as HTMLInputElement;
  handleFile(target.files?.[0]);
}

function onDrop(e: DragEvent) {
  dragging.value = false;
  handleFile(e.dataTransfer?.files?.[0]);
}

function formatSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

async function submitForm() {
  errorMsg.value = "";
  if (!title.value.trim()) {
    errorMsg.value = "Informe o título do processo.";
    return;
  }

  submitting.value = true;
  try {
    let created: any;
    if (mode.value === "file") {
      if (!selectedFile.value) {
        errorMsg.value = "Selecione um arquivo .pdf, .docx ou .txt.";
        submitting.value = false;
        return;
      }
      const formData = new FormData();
      formData.append("title", title.value.trim());
      formData.append("process_type", processType.value.trim() || "Operacional");
      formData.append("file", selectedFile.value);
      created = await apiFetch("/documents/upload/", {
        method: "POST",
        body: formData,
      });
    } else {
      if (!rawText.value.trim()) {
        errorMsg.value = "Cole o texto do processo antes de salvar.";
        submitting.value = false;
        return;
      }
      created = await apiFetch("/documents/", {
        method: "POST",
        body: JSON.stringify({
          title: title.value.trim(),
          process_type: processType.value.trim() || "Operacional",
          raw_text: rawText.value.trim(),
        }),
      });
    }

    title.value = "";
    rawText.value = "";
    selectedFile.value = null;
    emit("created", created);
    emit("close");
  } catch (err: any) {
    errorMsg.value = err?.detail || "Erro ao criar documento.";
  } finally {
    submitting.value = false;
  }
}

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      errorMsg.value = "";
    }
  }
);
</script>

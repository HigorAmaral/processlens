<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 via-slate-800 to-brand-900 p-4">
    <div class="w-full max-w-md bg-white rounded-2xl shadow-2xl border border-slate-200 p-8 space-y-6">
      <div class="text-center space-y-2">
        <div class="inline-flex items-center justify-center w-12 h-12 rounded-xl bg-brand-600 text-white font-extrabold text-lg shadow">
          PL
        </div>
        <h1 class="text-2xl font-bold text-slate-900">ProcessLens V3</h1>
        <p class="text-sm text-slate-500">
          Inteligência de Processos, Fluxogramas As-Is/To-Be, Maturidade e Plano 5W2H.
        </p>
      </div>

      <!-- Botão Modo Demo -->
      <button
        type="button"
        :disabled="loadingDemo"
        @click="enterDemo"
        class="w-full py-2.5 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-sm transition-colors disabled:opacity-50"
      >
        {{ loadingDemo ? "Carregando Modo Demo..." : "Entrar no Modo Demo (com dados prontos)" }}
      </button>

      <div class="relative flex py-1 items-center">
        <div class="flex-grow border-t border-slate-200" />
        <span class="flex-shrink mx-3 text-xs uppercase text-slate-400">ou acesse sua conta</span>
        <div class="flex-grow border-t border-slate-200" />
      </div>

      <div class="inline-flex w-full rounded-lg bg-slate-100 p-1">
        <button
          type="button"
          @click="mode = 'login'"
          class="flex-1 py-1.5 rounded-md text-xs font-semibold transition-all"
          :class="mode === 'login' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'"
        >
          Entrar
        </button>
        <button
          type="button"
          @click="mode = 'register'"
          class="flex-1 py-1.5 rounded-md text-xs font-semibold transition-all"
          :class="mode === 'register' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'"
        >
          Criar Conta
        </button>
      </div>

      <form @submit.prevent="submitAuth" class="space-y-4">
        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1">Usuário</label>
          <input
            v-model="username"
            type="text"
            required
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
        </div>

        <div v-if="mode === 'register'">
          <label class="block text-xs font-semibold text-slate-700 mb-1">E-mail</label>
          <input
            v-model="email"
            type="email"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1">Senha</label>
          <input
            v-model="password"
            type="password"
            required
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
        </div>

        <div v-if="errorMsg" class="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
          {{ errorMsg }}
        </div>

        <button
          type="submit"
          :disabled="submitting"
          class="w-full py-2.5 px-4 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-semibold text-sm transition-colors disabled:opacity-50"
        >
          {{ submitting ? "Autenticando..." : mode === "login" ? "Entrar" : "Cadastrar e Entrar" }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
const { apiFetch, setSession } = useApi();

const mode = ref<"login" | "register">("login");
const username = ref("");
const email = ref("");
const password = ref("");
const submitting = ref(false);
const loadingDemo = ref(false);
const errorMsg = ref("");

async function enterDemo() {
  errorMsg.value = "";
  loadingDemo.value = true;
  try {
    const res = await apiFetch("/auth/demo/", { method: "POST", auth: false });
    setSession(res.access, res.user);
    await navigateTo("/");
  } catch (err: any) {
    errorMsg.value = err?.detail || "Falha ao entrar no modo demo.";
  } finally {
    loadingDemo.value = false;
  }
}

async function submitAuth() {
  errorMsg.value = "";
  submitting.value = true;
  try {
    const endpoint = mode.value === "login" ? "/auth/login/" : "/auth/register/";
    const body =
      mode.value === "login"
        ? { username: username.value, password: password.value }
        : { username: username.value, email: email.value, password: password.value };
    const res = await apiFetch(endpoint, {
      method: "POST",
      auth: false,
      body: JSON.stringify(body),
    });
    setSession(res.access, res.user);
    await navigateTo("/");
  } catch (err: any) {
    errorMsg.value = err?.detail || "Não foi possível autenticar.";
  } finally {
    submitting.value = false;
  }
}
</script>

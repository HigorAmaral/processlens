<template>
  <div class="min-h-screen flex flex-col bg-slate-50">
    <header
      v-if="!isPublicOrAuthRoute"
      class="bg-white border-b border-slate-200 sticky top-0 z-30"
    >
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div class="flex items-center gap-8">
          <NuxtLink to="/" class="flex items-center gap-2.5 font-bold text-slate-900 text-lg">
            <span
              class="w-8 h-8 rounded-lg bg-brand-600 text-white flex items-center justify-center text-sm font-extrabold shadow-sm"
            >
              PL
            </span>
            <span>ProcessLens</span>
            <span class="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full bg-brand-50 text-brand-700 border border-brand-100">
              V3
            </span>
          </NuxtLink>

          <nav class="hidden sm:flex items-center gap-1">
            <NuxtLink
              to="/"
              class="px-3 py-2 rounded-lg text-sm font-medium transition-colors"
              :class="route.path === '/' || route.path.startsWith('/documents') ? 'bg-slate-100 text-slate-900' : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'"
            >
              Documentos
            </NuxtLink>
            <NuxtLink
              to="/analytics"
              class="px-3 py-2 rounded-lg text-sm font-medium transition-colors"
              :class="route.path === '/analytics' ? 'bg-slate-100 text-slate-900' : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'"
            >
              Observabilidade
            </NuxtLink>
            <a
              :href="swaggerUrl"
              target="_blank"
              rel="noopener noreferrer"
              class="px-3 py-2 rounded-lg text-sm font-medium text-slate-600 hover:text-slate-900 hover:bg-slate-50 transition-colors"
            >
              API Docs ↗
            </a>
          </nav>
        </div>

        <div class="flex items-center gap-3">
          <span v-if="currentUser" class="text-sm text-slate-600 hidden md:inline">
            Olá, <strong class="text-slate-900">{{ currentUser.username }}</strong>
          </span>
          <button
            type="button"
            @click="handleLogout"
            class="px-3 py-1.5 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-100 border border-slate-200 transition-colors"
          >
            Sair
          </button>
        </div>
      </div>
    </header>

    <main class="flex-1">
      <slot />
    </main>
  </div>
</template>

<script setup lang="ts">
const route = useRoute();
const { currentUser, clearSession, apiBase } = useApi();

const isPublicOrAuthRoute = computed(
  () => route.path === "/login" || route.path.startsWith("/share/")
);

const swaggerUrl = computed(() => `${apiBase.replace(/\/api\/?$/, "")}/api/docs/`);

function handleLogout() {
  clearSession();
  navigateTo("/login");
}
</script>

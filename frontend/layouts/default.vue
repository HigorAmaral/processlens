<template>
  <div class="min-h-screen flex flex-col bg-[#F8FAFC] text-[#0F172A]">
    <header
      v-if="!isPublicOrAuthRoute"
      class="bg-white border-b border-slate-200 sticky top-0 z-30"
    >
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        <div class="flex items-center gap-6">
          <NuxtLink to="/" class="flex items-center gap-2.5 rounded-lg" aria-label="Fluxa — Página inicial">
            <BrandLogo size="md" />
          </NuxtLink>

          <nav class="hidden md:flex items-center gap-1" aria-label="Navegação principal">
            <NuxtLink
              to="/"
              class="px-3 py-2 rounded-lg text-sm font-medium transition-colors"
              :class="
                route.path === '/' || route.path.startsWith('/documents')
                  ? 'bg-[#ECFDF5] text-[#047857] border border-[#A7F3D0]'
                  : 'text-[#475569] hover:text-[#0F172A] hover:bg-slate-100/70'
              "
            >
              Dashboard
            </NuxtLink>
            <NuxtLink
              to="/analytics"
              class="px-3 py-2 rounded-lg text-sm font-medium transition-colors"
              :class="
                route.path === '/analytics'
                  ? 'bg-[#ECFDF5] text-[#047857] border border-[#A7F3D0]'
                  : 'text-[#475569] hover:text-[#0F172A] hover:bg-slate-100/70'
              "
            >
              Observabilidade
            </NuxtLink>
            <a
              :href="swaggerUrl"
              target="_blank"
              rel="noopener noreferrer"
              class="px-3 py-2 rounded-lg text-sm font-medium text-[#475569] hover:text-[#0F172A] hover:bg-slate-100/70 transition-colors"
            >
              API Docs ↗
            </a>
          </nav>
        </div>

        <div class="flex items-center gap-3">
          <NuxtLink
            to="/pesquisa"
            class="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-slate-100 text-[#475569] hover:text-[#047857] hover:bg-[#ECFDF5] border border-slate-200 transition-colors"
          >
            <span class="w-1.5 h-1.5 rounded-full bg-[#047857]" />
            Estudo BSI • IFC
          </NuxtLink>

          <span v-if="currentUser" class="text-sm text-[#475569] hidden lg:inline">
            <span class="font-mono text-xs bg-slate-100 px-2 py-1 rounded border border-slate-200 text-[#0F172A]">
              {{ currentUser.username }}
            </span>
          </span>

          <button
            type="button"
            @click="handleLogout"
            class="px-3 py-1.5 rounded-lg text-sm font-medium text-[#475569] hover:text-[#0F172A] hover:bg-slate-100 border border-slate-200 transition-colors"
          >
            Sair
          </button>

          <button
            type="button"
            class="md:hidden p-2 rounded-lg border border-slate-200 text-[#475569] hover:text-[#0F172A]"
            aria-label="Abrir menu"
            @click="mobileMenuOpen = !mobileMenuOpen"
          >
            ☰
          </button>
        </div>
      </div>

      <!-- Menu Mobile -->
      <div v-if="mobileMenuOpen" class="md:hidden border-t border-slate-200 bg-white px-4 py-3 space-y-1">
        <NuxtLink
          to="/"
          @click="mobileMenuOpen = false"
          class="block px-3 py-2 rounded-lg text-sm font-medium text-[#0F172A] hover:bg-slate-50"
        >
          Dashboard
        </NuxtLink>
        <NuxtLink
          to="/analytics"
          @click="mobileMenuOpen = false"
          class="block px-3 py-2 rounded-lg text-sm font-medium text-[#0F172A] hover:bg-slate-50"
        >
          Observabilidade
        </NuxtLink>
        <NuxtLink
          to="/pesquisa"
          @click="mobileMenuOpen = false"
          class="block px-3 py-2 rounded-lg text-sm font-medium text-[#047857] hover:bg-[#ECFDF5]"
        >
          Estudo BSI • IFC
        </NuxtLink>
      </div>
    </header>

    <main class="flex-1">
      <slot />
    </main>

    <footer class="border-t border-slate-200 bg-white mt-12">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5 flex flex-wrap items-center justify-between gap-4 text-xs text-[#64748B]">
        <div class="flex items-center gap-2.5">
          <BrandLogo size="sm" />
          <span>• Inteligência de Processos</span>
        </div>
        <div class="flex items-center gap-4">
          <NuxtLink to="/pesquisa" class="hover:text-[#047857] font-medium transition-colors">
            Pesquisa Acadêmica (BSI • IFC Araquari)
          </NuxtLink>
          <a
            :href="swaggerUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="hover:text-[#0F172A] transition-colors"
          >
            Swagger OpenAPI
          </a>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
const route = useRoute();
const { currentUser, clearSession, apiBase } = useApi();

const mobileMenuOpen = ref(false);

const isPublicOrAuthRoute = computed(
  () => route.path === "/login" || route.path.startsWith("/share/") || route.path === "/pesquisa"
);

const swaggerUrl = computed(() => `${apiBase.replace(/\/api\/?$/, "")}/api/docs/`);

function handleLogout() {
  clearSession();
  navigateTo("/login");
}
</script>

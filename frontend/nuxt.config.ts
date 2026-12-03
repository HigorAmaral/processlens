export default defineNuxtConfig({
  compatibilityDate: "2025-01-01",
  devtools: { enabled: false },
  modules: ["@nuxtjs/tailwindcss"],
  css: ["~/assets/css/main.css"],
  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || "http://127.0.0.1:8000/api",
    },
  },
  app: {
    head: {
      title: "ProcessLens — Inteligência de Processos",
      meta: [
        { name: "viewport", content: "width=device-width, initial-scale=1" },
        {
          name: "description",
          content:
            "Diagnóstico inteligente de processos operacionais com Gemini AI, fluxogramas As-Is/To-Be, radar de maturidade e plano 5W2H.",
        },
      ],
    },
  },
});

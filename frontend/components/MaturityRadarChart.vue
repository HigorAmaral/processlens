<template>
  <div class="bg-white border border-slate-200 rounded-xl p-5">
    <h3 class="text-sm font-semibold text-slate-900 mb-3">Radar de Maturidade do Processo (0–100)</h3>
    <ClientOnly>
      <div class="h-64">
        <Radar :data="chartData" :options="chartOptions" />
      </div>
      <template #fallback>
        <div class="h-64 flex items-center justify-center text-sm text-slate-400">
          Carregando gráfico de maturidade...
        </div>
      </template>
    </ClientOnly>
  </div>
</template>

<script setup lang="ts">
import {
  Chart as ChartJS,
  Filler,
  Legend,
  LineElement,
  PointElement,
  RadialLinearScale,
  Tooltip,
} from "chart.js";
import { Radar } from "vue-chartjs";

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend);

const props = defineProps<{
  scores: Record<string, number> | null | undefined;
}>();

const chartData = computed(() => {
  const s = props.scores || {};
  return {
    labels: [
      "Clareza de Papéis",
      "Eficiência de Fluxo",
      "Padronização",
      "Métricas e Controle",
      "Potencial de Automação",
    ],
    datasets: [
      {
        label: "Maturidade",
        data: [
          s.clarity ?? 0,
          s.efficiency ?? 0,
          s.standardization ?? 0,
          s.metrics ?? 0,
          s.automation ?? 0,
        ],
        backgroundColor: "rgba(99, 102, 241, 0.2)",
        borderColor: "rgba(79, 70, 229, 1)",
        pointBackgroundColor: "rgba(79, 70, 229, 1)",
        borderWidth: 2,
      },
    ],
  };
});

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    r: {
      min: 0,
      max: 100,
      ticks: { stepSize: 20, backdropColor: "transparent" },
    },
  },
  plugins: {
    legend: { display: false },
  },
};
</script>

<template>
  <div class="fluxa-card p-5">
    <div class="flex items-center justify-between gap-2 mb-3">
      <h3 class="text-sm font-semibold text-[#0F172A]">Radar de Maturidade PEMM</h3>
      <span class="font-mono text-[11px] px-2 py-0.5 rounded bg-[#ECFDF5] text-[#047857] border border-[#A7F3D0]">
        0–100
      </span>
    </div>
    <ClientOnly>
      <div class="h-64">
        <Radar :data="chartData" :options="chartOptions" />
      </div>
      <template #fallback>
        <div class="h-64 flex items-center justify-center text-sm text-[#64748B]">
          Carregando gráfico PEMM...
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
      "Desenho",
      "Executores",
      "Proprietário",
      "Infraestrutura",
      "Métricas",
    ],
    datasets: [
      {
        label: "Maturidade PEMM",
        data: [
          s.design ?? s.standardization ?? 0,
          s.performers ?? s.clarity ?? 0,
          s.owner ?? s.efficiency ?? 0,
          s.infrastructure ?? s.automation ?? 0,
          s.metrics ?? 0,
        ],
        backgroundColor: "rgba(4, 120, 87, 0.16)",
        borderColor: "#047857",
        pointBackgroundColor: "#047857",
        pointBorderColor: "#FFFFFF",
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
      ticks: { stepSize: 20, backdropColor: "transparent", color: "#64748B" },
      pointLabels: { color: "#0F172A", font: { size: 11, weight: 600 as const } },
      grid: { color: "#E2E8F0" },
    },
  },
  plugins: {
    legend: { display: false },
  },
};
</script>

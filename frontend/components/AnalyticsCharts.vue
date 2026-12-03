<template>
  <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
    <div class="bg-white border border-slate-200 rounded-xl p-5">
      <h3 class="text-sm font-semibold text-slate-900 mb-4">Gargalos por Severidade</h3>
      <ClientOnly>
        <div class="h-64">
          <Doughnut :data="severityChartData" :options="doughnutOptions" />
        </div>
        <template #fallback>
          <div class="h-64 flex items-center justify-center text-sm text-slate-400">Carregando gráfico...</div>
        </template>
      </ClientOnly>
    </div>

    <div class="bg-white border border-slate-200 rounded-xl p-5">
      <h3 class="text-sm font-semibold text-slate-900 mb-4">Top Áreas Mais Afetadas</h3>
      <ClientOnly>
        <div class="h-64">
          <Bar :data="areasChartData" :options="barOptions" />
        </div>
        <template #fallback>
          <div class="h-64 flex items-center justify-center text-sm text-slate-400">Carregando gráfico...</div>
        </template>
      </ClientOnly>
    </div>
  </div>
</template>

<script setup lang="ts">
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  Tooltip,
} from "chart.js";
import { Bar, Doughnut } from "vue-chartjs";

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

const props = defineProps<{
  bottlenecksBySeverity: Record<string, number>;
  topAffectedAreas: Array<{ affected_area: string; count: number }>;
}>();

const severityChartData = computed(() => ({
  labels: ["Crítica", "Alta", "Média", "Baixa"],
  datasets: [
    {
      data: [
        props.bottlenecksBySeverity?.CRITICA || 0,
        props.bottlenecksBySeverity?.ALTA || 0,
        props.bottlenecksBySeverity?.MEDIA || 0,
        props.bottlenecksBySeverity?.BAIXA || 0,
      ],
      backgroundColor: ["#dc2626", "#f97316", "#eab308", "#22c55e"],
    },
  ],
}));

const areasChartData = computed(() => ({
  labels: (props.topAffectedAreas || []).map((a) => a.affected_area),
  datasets: [
    {
      label: "Gargalos",
      data: (props.topAffectedAreas || []).map((a) => a.count),
      backgroundColor: "#4f46e5",
      borderRadius: 6,
    },
  ],
}));

const doughnutOptions = {
  responsive: true,
  maintainAspectRatio: false,
};

const barOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  scales: {
    y: { beginAtZero: true, ticks: { stepSize: 1 } },
  },
};
</script>

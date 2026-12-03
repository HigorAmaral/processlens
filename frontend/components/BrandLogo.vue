<template>
  <span class="inline-flex items-center gap-2.5 select-none">
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 36 36"
      class="shrink-0"
      :class="sizeClass"
      fill="none"
      aria-hidden="true"
    >
      <rect width="36" height="36" rx="9" fill="#ECFDF5" stroke="#A7F3D0" stroke-width="1.5" />
      <!-- Fluxo conectando dois nós em silhueta geométrica de "F" -->
      <path
        d="M11 26V11C11 10.4477 11.4477 10 12 10H25"
        stroke="#047857"
        stroke-width="2.5"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
      <path
        d="M11 18.5H21"
        stroke="#10B981"
        stroke-width="2.5"
        stroke-linecap="round"
      />
      <circle cx="25.5" cy="10" r="2.75" fill="#047857" />
      <circle cx="21.5" cy="18.5" r="2.5" fill="#10B981" />
      <circle cx="11" cy="26" r="2.25" fill="#047857" />
    </svg>

    <span class="flex flex-col leading-none">
      <span class="font-display font-bold tracking-[-0.02em] text-[#0F172A]" :class="wordmarkClass">
        Fluxa
      </span>
      <span v-if="showTagline" class="text-[11px] font-medium text-[#64748B] mt-0.5">
        Inteligência de Processos
      </span>
    </span>
  </span>
</template>

<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    size?: "sm" | "md" | "lg";
    showTagline?: boolean;
  }>(),
  {
    size: "md",
    showTagline: false,
  }
);

const sizeClass = computed(() => {
  if (props.size === "sm") return "w-7 h-7";
  if (props.size === "lg") return "w-11 h-11";
  return "w-9 h-9";
});

const wordmarkClass = computed(() => {
  if (props.size === "sm") return "text-base";
  if (props.size === "lg") return "text-2xl";
  return "text-lg";
});
</script>

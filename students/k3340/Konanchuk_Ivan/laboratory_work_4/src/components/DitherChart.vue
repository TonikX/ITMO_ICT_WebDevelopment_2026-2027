<script setup>
import { computed } from "vue";
import DitherBar from "./DitherBar.vue";

const props = defineProps({
  items: {
    type: Array,
    default: () => [], // [{ id, label, value }]
  },
});

const maxValue = computed(() => {
  const values = props.items.map((item) => Number(item.value) || 0);
  return Math.max(1, ...values);
});
</script>

<template>
  <div class="chart-grid">
    <div v-for="item in items" :key="item.id ?? item.label" class="line">
      <span class="chart-label" :title="item.label">{{ item.label }}</span>
      <DitherBar :percent="((Number(item.value) || 0) / maxValue) * 100" />
      <b>{{ item.value }}</b>
    </div>
  </div>
</template>

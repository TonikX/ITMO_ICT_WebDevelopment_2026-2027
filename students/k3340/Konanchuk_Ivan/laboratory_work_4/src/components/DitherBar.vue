<script setup>
import { onBeforeUnmount, onMounted, ref } from "vue";
import { observeBarElement } from "@/utils/dither";

defineProps({
  percent: {
    type: Number,
    default: 0,
  },
  secondaryPercent: {
    type: Number,
    default: 0,
  },
  dual: {
    type: Boolean,
    default: false,
  },
});

const primaryEl = ref(null);
const secondaryEl = ref(null);
let stopPrimary = null;
let stopSecondary = null;

onMounted(() => {
  stopPrimary = observeBarElement(primaryEl.value);
  if (secondaryEl.value) {
    stopSecondary = observeBarElement(secondaryEl.value);
  }
});

onBeforeUnmount(() => {
  if (stopPrimary) stopPrimary();
  if (stopSecondary) stopSecondary();
});
</script>

<template>
  <div class="bar" aria-hidden="true">
    <i ref="primaryEl" :style="{ width: `${Math.max(0, Math.min(100, percent))}%` }"></i>
    <i
      v-if="dual"
      ref="secondaryEl"
      :style="{ width: `${Math.max(0, Math.min(100, secondaryPercent))}%` }"
    ></i>
  </div>
</template>

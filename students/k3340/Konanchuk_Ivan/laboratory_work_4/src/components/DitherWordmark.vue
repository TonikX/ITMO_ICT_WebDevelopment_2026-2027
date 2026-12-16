<script setup>
import { onBeforeUnmount, onMounted, ref } from "vue";
import { mountWordmark } from "@/utils/dither";

const props = defineProps({
  text: {
    type: String,
    default: "PRINTSTUDIO",
  },
});

const canvasEl = ref(null);
let controller = null;

onMounted(() => {
  if (canvasEl.value) {
    controller = mountWordmark(canvasEl.value, props.text);
  }
});

onBeforeUnmount(() => {
  if (controller) controller.destroy();
});
</script>

<template>
  <canvas ref="canvasEl" class="wordmark-canvas" role="img" :aria-label="text"></canvas>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from "vue";
import { mountPrinterArt } from "@/utils/dither";

const canvasEl = ref(null);
const paused = ref(false);
const reduced = ref(false);
let controller = null;

onMounted(() => {
  if (!canvasEl.value) return;
  controller = mountPrinterArt(canvasEl.value, (state) => {
    paused.value = state.paused;
    reduced.value = state.reduced;
  });
});

onBeforeUnmount(() => {
  if (controller) controller.destroy();
});

function toggleMotion() {
  if (controller) controller.togglePause();
}
</script>

<template>
  <canvas ref="canvasEl" class="hero-art-canvas" aria-hidden="true"></canvas>
  <button
    v-if="!reduced"
    type="button"
    class="motion-toggle"
    :class="{ paused }"
    :title="paused ? 'Продолжить анимацию' : 'Приостановить анимацию'"
    :aria-label="paused ? 'Продолжить анимацию' : 'Приостановить анимацию'"
    @click="toggleMotion"
  ></button>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useThemeStore } from "@/stores/theme";
import { bayerThreshold } from "@/utils/dither";

const props = defineProps({
  items: {
    type: Array,
    default: () => [], // [{ id, label, value, colorVar? }]
  },
  centerLabel: {
    type: String,
    default: "Всего",
  },
  unit: {
    type: String,
    default: "",
  },
});

const DEFAULT_VARS = ["--red", "--steel", "--sage", "--muted"];

const theme = useThemeStore();
const canvasEl = ref(null);
const hoveredId = ref(null);

const SIZE = 216;
const CELL = 2;
const GRID = SIZE / CELL;

const normalizedItems = computed(() =>
  props.items.map((item, idx) => ({
    id: item.id ?? item.label,
    label: item.label,
    value: Math.max(0, Number(item.value) || 0),
    colorVar: item.colorVar || DEFAULT_VARS[idx % DEFAULT_VARS.length],
  })),
);

const total = computed(() => normalizedItems.value.reduce((sum, item) => sum + item.value, 0));

const segments = computed(() => {
  if (!total.value) return [];
  let cursor = -Math.PI / 2;
  return normalizedItems.value
    .filter((item) => item.value > 0)
    .map((item) => {
      const span = (item.value / total.value) * Math.PI * 2;
      const start = cursor;
      const end = cursor + span;
      cursor = end;
      return {
        ...item,
        start,
        end,
        percent: Math.round((item.value / total.value) * 100),
      };
    });
});

const activeSegment = computed(() =>
  hoveredId.value !== null ? segments.value.find((s) => s.id === hoveredId.value) || null : null,
);

function parseHexToRgb(colorStr) {
  const clean = (colorStr || "").trim();
  if (clean.startsWith("#")) {
    const hex = clean.slice(1);
    const full = hex.length === 3 ? hex.split("").map((c) => c + c).join("") : hex;
    return [
      parseInt(full.slice(0, 2), 16) || 0,
      parseInt(full.slice(2, 4), 16) || 0,
      parseInt(full.slice(4, 6), 16) || 0,
    ];
  }
  const match = clean.match(/\d+/g);
  return match ? match.slice(0, 3).map(Number) : [169, 173, 176];
}

function draw() {
  const canvas = canvasEl.value;
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const styles = getComputedStyle(document.body);
  const lineRgb = parseHexToRgb(styles.getPropertyValue("--line"));
  const image = ctx.createImageData(GRID, GRID);
  const data = image.data;

  const cx = GRID / 2;
  const cy = GRID / 2;
  const outerR = GRID * 0.475;
  const innerR = GRID * 0.27;
  const segList = segments.value.map((seg) => ({
    ...seg,
    rgb: parseHexToRgb(styles.getPropertyValue(seg.colorVar)),
  }));

  for (let y = 0; y < GRID; y++) {
    for (let x = 0; x < GRID; x++) {
      const dx = x + 0.5 - cx;
      const dy = y + 0.5 - cy;
      const r = Math.hypot(dx, dy);
      if (r < innerR || r > outerR) continue;

      const t = (r - innerR) / (outerR - innerR); // 0 at inner ring -> 1 at outer rim
      const idx = (y * GRID + x) * 4;

      if (!segList.length) {
        // Пустое кольцо: ровный редкий дизер цветом --line
        if (bayerThreshold(x, y) < 0.24) {
          data[idx] = lineRgb[0];
          data[idx + 1] = lineRgb[1];
          data[idx + 2] = lineRgb[2];
          data[idx + 3] = 255;
        }
        continue;
      }

      let angle = Math.atan2(dy, dx);
      if (angle < -Math.PI / 2) angle += Math.PI * 2;

      const seg = segList.find((s) => angle >= s.start && angle < s.end) || segList[segList.length - 1];
      const isActive = hoveredId.value === seg.id;
      const isDimmed = hoveredId.value !== null && !isActive;

      // Радиальный градиент плотности Bayer 4x4 (плотный внешний край -> мягкий дизер к центру)
      let density = 0.14 + 0.86 * t ** 1.35;
      if (isActive) density = Math.min(1, density + 0.18);
      if (isDimmed) density *= 0.45;

      if (bayerThreshold(x, y) < density) {
        data[idx] = seg.rgb[0];
        data[idx + 1] = seg.rgb[1];
        data[idx + 2] = seg.rgb[2];
        data[idx + 3] = 255;
      }
    }
  }

  ctx.clearRect(0, 0, GRID, GRID);
  ctx.putImageData(image, 0, 0);
}

function onPointerMove(e) {
  const canvas = canvasEl.value;
  if (!canvas || !segments.value.length) return;
  const rect = canvas.getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * GRID;
  const y = ((e.clientY - rect.top) / rect.height) * GRID;
  const dx = x - GRID / 2;
  const dy = y - GRID / 2;
  const r = Math.hypot(dx, dy);
  if (r < GRID * 0.27 || r > GRID * 0.475) {
    hoveredId.value = null;
    return;
  }
  let angle = Math.atan2(dy, dx);
  if (angle < -Math.PI / 2) angle += Math.PI * 2;
  const seg = segments.value.find((s) => angle >= s.start && angle < s.end);
  hoveredId.value = seg ? seg.id : null;
}

function onPointerLeave() {
  hoveredId.value = null;
}

watch([() => props.items, () => theme.isLight, hoveredId], () => {
  requestAnimationFrame(draw);
});

onMounted(() => {
  draw();
});

onBeforeUnmount(() => {
  hoveredId.value = null;
});
</script>

<template>
  <div class="dither-pie">
    <div class="pie-stage">
      <canvas
        ref="canvasEl"
        class="pie-canvas"
        :width="GRID"
        :height="GRID"
        role="img"
        aria-label="Кольцевая диаграмма"
        @pointermove="onPointerMove"
        @pointerleave="onPointerLeave"
      ></canvas>
      <div class="pie-center">
        <strong class="mono">
          {{ activeSegment ? activeSegment.value : total }}<template v-if="unit"> {{ unit }}</template>
        </strong>
        <small>{{ activeSegment ? `${activeSegment.label} (${activeSegment.percent}%)` : centerLabel }}</small>
      </div>
    </div>

    <div class="pie-legend">
      <button
        v-for="item in normalizedItems"
        :key="item.id"
        type="button"
        class="pie-legend-row"
        :class="{ active: hoveredId === item.id, zero: item.value === 0 }"
        @mouseenter="hoveredId = item.value > 0 ? item.id : null"
        @mouseleave="hoveredId = null"
        @focus="hoveredId = item.value > 0 ? item.id : null"
        @blur="hoveredId = null"
      >
        <span class="pie-swatch" :style="{ background: `var(${item.colorVar})` }"></span>
        <span class="pie-legend-name" :title="item.label">{{ item.label }}</span>
        <b class="mono">
          {{ item.value }}<template v-if="total && item.value > 0"> ({{ Math.round((item.value / total) * 100) }}%)</template>
        </b>
      </button>
    </div>
  </div>
</template>

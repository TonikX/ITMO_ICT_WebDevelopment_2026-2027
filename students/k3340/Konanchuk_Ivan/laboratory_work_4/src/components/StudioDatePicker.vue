<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";

const props = defineProps({
  modelValue: {
    type: String,
    default: "", // YYYY-MM-DD
  },
  label: {
    type: String,
    default: "",
  },
});

const emit = defineEmits(["update:modelValue"]);

const MONTHS = [
  "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
  "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
];
const WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"];

const rootEl = ref(null);
const open = ref(false);
const viewYear = ref(2026);
const viewMonth = ref(0);

function parseIso(iso) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(iso || "")) return null;
  const [y, m, d] = iso.split("-").map(Number);
  return { y, m: m - 1, d };
}

function toIso(y, m, d) {
  return `${y}-${String(m + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
}

function moscowTodayIso() {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Europe/Moscow",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(new Date());
  const map = Object.fromEntries(parts.map((p) => [p.type, p.value]));
  return `${map.year}-${map.month}-${map.day}`;
}

const todayIso = moscowTodayIso();

function syncViewToValue(iso) {
  const parsed = parseIso(iso) || parseIso(todayIso);
  if (parsed) {
    viewYear.value = parsed.y;
    viewMonth.value = parsed.m;
  }
}

watch(() => props.modelValue, syncViewToValue, { immediate: true });

const formattedValue = computed(() => {
  const parsed = parseIso(props.modelValue);
  if (!parsed) return "Выберите дату";
  return `${String(parsed.d).padStart(2, "0")}.${String(parsed.m + 1).padStart(2, "0")}.${parsed.y}`;
});

const calendarCells = computed(() => {
  const firstDay = new Date(viewYear.value, viewMonth.value, 1);
  const offset = (firstDay.getDay() + 6) % 7; // Monday = 0
  const daysInMonth = new Date(viewYear.value, viewMonth.value + 1, 0).getDate();
  const prevMonthDays = new Date(viewYear.value, viewMonth.value, 0).getDate();

  const cells = [];
  for (let i = offset - 1; i >= 0; i--) {
    const d = prevMonthDays - i;
    const prevDate = new Date(viewYear.value, viewMonth.value - 1, d);
    cells.push({
      iso: toIso(prevDate.getFullYear(), prevDate.getMonth(), d),
      day: d,
      outside: true,
    });
  }
  for (let d = 1; d <= daysInMonth; d++) {
    cells.push({
      iso: toIso(viewYear.value, viewMonth.value, d),
      day: d,
      outside: false,
    });
  }
  const rest = (7 - (cells.length % 7)) % 7;
  for (let d = 1; d <= rest; d++) {
    const nextDate = new Date(viewYear.value, viewMonth.value + 1, d);
    cells.push({
      iso: toIso(nextDate.getFullYear(), nextDate.getMonth(), d),
      day: d,
      outside: true,
    });
  }
  return cells;
});

function toggleOpen() {
  if (!open.value) syncViewToValue(props.modelValue);
  open.value = !open.value;
}

function shiftMonth(delta) {
  const next = new Date(viewYear.value, viewMonth.value + delta, 1);
  viewYear.value = next.getFullYear();
  viewMonth.value = next.getMonth();
}

function selectDay(iso) {
  emit("update:modelValue", iso);
  open.value = false;
}

function selectToday() {
  selectDay(todayIso);
}

function onOutsideClick(e) {
  if (open.value && rootEl.value && !rootEl.value.contains(e.target)) {
    open.value = false;
  }
}

function onKeyDown(e) {
  if (open.value && e.key === "Escape") {
    open.value = false;
  }
}

onMounted(() => {
  document.addEventListener("mousedown", onOutsideClick);
  document.addEventListener("keydown", onKeyDown);
});

onBeforeUnmount(() => {
  document.removeEventListener("mousedown", onOutsideClick);
  document.removeEventListener("keydown", onKeyDown);
});
</script>

<template>
  <div ref="rootEl" class="date-picker">
    <span v-if="label" class="date-picker-label">{{ label }}</span>
    <button
      type="button"
      class="date-picker-trigger"
      :aria-expanded="open"
      @click="toggleOpen"
    >
      <span class="mono">{{ formattedValue }}</span>
      <svg class="studio-icon date-picker-icon" viewBox="0 0 24 24" aria-hidden="true">
        <rect x="3" y="4" width="18" height="17" />
        <path d="M16 2v4M8 2v4M3 10h18" />
      </svg>
    </button>

    <div v-if="open" class="date-popover" role="dialog" aria-label="Выбор даты">
      <div class="line date-popover-head">
        <button
          type="button"
          class="date-nav-btn"
          aria-label="Предыдущий месяц"
          @click="shiftMonth(-1)"
        >
          ‹
        </button>
        <strong>{{ MONTHS[viewMonth] }} {{ viewYear }}</strong>
        <button
          type="button"
          class="date-nav-btn"
          aria-label="Следующий месяц"
          @click="shiftMonth(1)"
        >
          ›
        </button>
      </div>

      <div class="date-weekdays">
        <span v-for="wd in WEEKDAYS" :key="wd" class="mono">{{ wd }}</span>
      </div>

      <div class="date-grid">
        <button
          v-for="cell in calendarCells"
          :key="cell.iso"
          type="button"
          class="date-cell mono"
          :class="{
            outside: cell.outside,
            today: cell.iso === todayIso,
            selected: cell.iso === modelValue,
          }"
          @click="selectDay(cell.iso)"
        >
          {{ cell.day }}
        </button>
      </div>

      <div class="line date-popover-foot">
        <button type="button" class="text-link" @click="selectToday">Сегодня</button>
        <button type="button" class="text-link" @click="open = false">Закрыть</button>
      </div>
    </div>
  </div>
</template>

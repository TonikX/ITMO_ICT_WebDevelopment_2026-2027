<script setup>
import { computed, onMounted, reactive, ref, watch } from "vue";
import api from "../api.js";

const props = defineProps({ animals: { type: Array, required: true } });
const emit = defineEmits(["created"]);
const catalogs = reactive({ habitats: [], departments: [], cages: [], diets: [], staff: [] });
const error = ref("");
const catalogError = ref("");
const loading = ref(true);
const saving = ref(false);
const today = new Date();
const todayString = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;
const form = reactive({ name: "", birth_date: todayString, arrival_date: todayString, sex: "unknown", kind: "mammal", habitat: "", department: "", cage: "", diet: "", staff_ids: [] });

const keepers = computed(() => catalogs.staff.filter((person) => person.job === "keeper"));
const availableCages = computed(() => {
  const date = form.arrival_date;
  const busyIds = new Set(props.animals.flatMap((animal) => (animal.cage_stays || [])
    .filter((stay) => stay.start_date <= date && (!stay.end_date || stay.end_date > date))
    .map((stay) => Number(stay.cage))));
  return catalogs.cages.filter((cage) => Number(cage.department) === Number(form.department) && !busyIds.has(Number(cage.id)));
});

watch([() => form.department, () => form.arrival_date], () => {
  if (!availableCages.value.some((cage) => Number(cage.id) === Number(form.cage))) form.cage = "";
});
watch(() => [form.name, form.birth_date, form.arrival_date, form.department, form.cage, form.diet, form.staff_ids.length], () => {
  error.value = "";
});

onMounted(async () => {
  try {
    const keys = Object.keys(catalogs);
    const results = await Promise.all(keys.map((key) => api.get(`/api/${key}/`)));
    keys.forEach((key, index) => { catalogs[key] = Array.isArray(results[index].data) ? results[index].data : results[index].data.results || []; });
  } catch (reason) {
    if (reason.response?.status === 401) {
      catalogError.value = "Сессия истекла. Выйди и войди снова.";
    } else {
      catalogError.value = "Не удалось загрузить справочники. Обнови страницу или проверь подключение к API.";
    }
  } finally {
    loading.value = false;
  }
});

function readableError(reason) {
  const detail = reason.response?.data?.detail || "";
  if (detail.includes("needs at least two keepers")) return "Нужно выбрать минимум двух сотрудников с должностью «Смотритель».";
  if (detail.includes("Запись конфликтует со связанными данными")) return "Вольер занят на выбранную дату. Обнови данные и выбери свободный вольер.";
  return detail || "Не удалось сохранить животное. Проверь заполненные поля и повтори попытку.";
}

async function createAnimal() {
  error.value = "";
  if (form.staff_ids.length < 2) { error.value = "Выбери минимум двух смотрителей."; return; }
  if (!availableCages.value.length) { error.value = "Для этого отдела и даты нет свободных вольеров. Добавь вольер в справочниках ЛР4 или выбери другую дату."; return; }
  if (!form.cage || !availableCages.value.some((cage) => Number(cage.id) === Number(form.cage))) { error.value = "Выбери свободный вольер."; return; }
  if (form.birth_date > form.arrival_date) { error.value = "Дата рождения не может быть позже даты поступления."; return; }

  saving.value = true;
  try {
    await api.post("/api/animals/", {
      name: form.name.trim(), birth_date: form.birth_date, sex: form.sex, kind: form.kind,
      habitat: Number(form.habitat), department: Number(form.department), arrival_date: form.arrival_date,
      owned_since: form.arrival_date, seller: null, staff_ids: form.staff_ids.map(Number),
      cage_stays: [{ cage: Number(form.cage), start_date: form.arrival_date, end_date: null }],
      diet_history: [{ diet: Number(form.diet), start_date: form.arrival_date, end_date: null }],
    });
    Object.assign(form, { name: "", birth_date: todayString, arrival_date: todayString, sex: "unknown", kind: "mammal", habitat: "", department: "", cage: "", diet: "", staff_ids: [] });
    emit("created");
  } catch (reason) {
    error.value = readableError(reason);
  } finally {
    saving.value = false;
  }
}
</script>

<template>
  <section class="card">
    <div class="card-heading"><div><p class="eyebrow">Новая запись</p><h2>Добавить животное</h2></div><span class="hint">Поля со * обязательны</span></div>
    <p v-if="catalogError" class="error" role="alert">{{ catalogError }}</p>
    <p v-if="loading" class="muted" aria-live="polite">Загружаю справочники…</p>
    <form v-else class="form-grid" @submit.prevent="createAnimal">
      <label>Кличка *<input v-model.trim="form.name" autocomplete="off" required /></label>
      <label>Дата рождения *<input v-model="form.birth_date" type="date" :max="form.arrival_date" required /></label>
      <label>Вид *<select v-model="form.kind" required><option value="mammal">Млекопитающее</option><option value="bird">Птица</option><option value="reptile">Рептилия</option><option value="other">Другое</option></select></label>
      <label>Пол *<select v-model="form.sex" required><option value="unknown">Неизвестен</option><option value="female">Самка</option><option value="male">Самец</option></select></label>
      <label>Зона обитания *<select v-model="form.habitat" required><option value="">Выберите зону</option><option v-for="item in catalogs.habitats" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
      <label>Отдел *<select v-model="form.department" required><option value="">Выберите отдел</option><option v-for="item in catalogs.departments" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
      <label>Дата поступления *<input v-model="form.arrival_date" type="date" :min="todayString" required /></label>
      <label>Вольер *<select v-model="form.cage" :disabled="!form.department || !availableCages.length" required><option value="">{{ !form.department ? "Сначала выберите отдел" : availableCages.length ? "Выберите свободный вольер" : "Свободных вольеров нет" }}</option><option v-for="item in availableCages" :key="item.id" :value="item.id">{{ item.code }}</option></select></label>
      <label>Рацион *<select v-model="form.diet" required><option value="">Выберите рацион</option><option v-for="item in catalogs.diets" :key="item.id" :value="item.id">{{ item.name }} · версия {{ item.version }}</option></select></label>
      <fieldset class="wide staff-picker"><legend>Смотрители * — выберите минимум двух</legend><p v-if="!keepers.length" class="muted">В справочнике пока нет сотрудников с должностью «Смотритель».</p><label v-for="person in keepers" :key="person.staff_no" class="staff-option"><input v-model="form.staff_ids" type="checkbox" :value="person.staff_no" />{{ person.last_name }} {{ person.first_name }}</label></fieldset>
      <p v-if="form.department && form.arrival_date && !availableCages.length" class="hint wide">На эту дату в отделе нет свободных вольеров. Добавь вольер через ЛР4 → «Справочники» → «Вольеры» или выбери другую дату.</p>
      <p v-if="form.staff_ids.length < 2 && keepers.length" class="hint wide">Выбрано смотрителей: {{ form.staff_ids.length }} из 2 необходимых.</p>
      <p v-if="error" class="error wide" role="alert">{{ error }}</p>
      <button class="primary wide" :disabled="saving || !availableCages.length || keepers.length < 2">{{ saving ? "Сохраняю…" : "Создать животное" }}</button>
    </form>
  </section>
</template>

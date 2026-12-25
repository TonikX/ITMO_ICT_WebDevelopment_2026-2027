<script setup>
import { ref, computed } from "vue";
import { api } from "../api";
import { days, methods } from "../config";
import { money, date, local } from "../format";
defineProps(["doctors"]);
const emit = defineEmits(["error"]);
const queries = [
  {
    title: "Пациенты врача",
    path: "doctor",
    columns: ["patient_name", "card", "visited_at", "total_cost"],
  },
  {
    title: "Телефоны пациентов ЛОРа, родившихся после 1987 года",
    path: "ent-patients-birth-gt-1987",
    columns: ["patient_name", "phone"],
  },
  {
    title: "Врачи по дню недели",
    path: "doctors-working-on-day",
    columns: ["doctor", "starts_at", "ends_at"],
  },
  {
    title: "Количество приёмов по датам",
    path: "appointments-by-date",
    columns: ["date", "appointments_count"],
  },
  {
    title: "Стоимость услуг по датам и врачам",
    path: "revenue-by-day-and-doctor",
    columns: ["date", "doctor", "total_revenue"],
  },
  {
    title: "Оплаченные приёмы пациентов",
    path: "paid-patients",
    columns: [
      "patient_name",
      "card",
      "visited_at",
      "doctor",
      "total_cost",
      "paid_at",
      "method",
    ],
  },
  {
    title: "Отчёт о работе врачей",
    path: "doctors-period-report",
    columns: ["patient_name", "visited_at", "diagnosis", "total_cost", "paid"],
  },
];
const labels = {
  patient_name: "Пациент",
  card: "Карта",
  visited_at: "Приём",
  total_cost: "Стоимость",
  phone: "Телефон",
  doctor: "Врач",
  starts_at: "Начало",
  ends_at: "Окончание",
  date: "Дата",
  appointments_count: "Приёмы",
  total_revenue: "Стоимость услуг",
  paid_at: "Оплата",
  method: "Способ",
  diagnosis: "Диагноз",
  paid: "Оплачен",
};
const selection = ref(queries[0]),
  doctor = ref(),
  day = ref(1),
  start = ref(local(Date.now() - 30 * 86400000).slice(0, 10)),
  end = ref(local(Date.now()).slice(0, 10)),
  groups = ref([]),
  total = ref(),
  loading = ref(false);
const report = computed(() => selection.value.path === "doctors-period-report");
function render(k, v) {
  if (["date", "visited_at", "paid_at"].includes(k)) return date(v);
  if (["total_cost", "total_revenue"].includes(k)) return money(v);
  if (k === "method") return methods[v];
  if (k === "paid") return v ? "Да" : "Нет";
  return v;
}
function queryPath(name) {
  if (name === "doctor") return `doctor/${doctor.value}/patients/`;
  if (name === "doctors-working-on-day") return `${name}/?day=${day.value}`;
  if (name === "doctors-period-report")
    return `${name}/?start_date=${start.value}&end_date=${end.value}`;
  return name + "/";
}

async function show() {
  const name = selection.value.path;
  loading.value = true;
  groups.value = [];
  try {
    const data = await api("/api/analytics/" + queryPath(name));
    if (report.value) {
      groups.value = data.results;
      total.value = data.total_clinic_income;
    } else {
      let rows = data.results || data;
      if (name === "paid-patients") rows = rows.flatMap((patient) => patient.appointments);
      groups.value = [{ appointments: rows }];
    }
  } catch (e) {
    emit("error", e.message);
  } finally {
    loading.value = false;
  }
}
</script>
<template>
  <section>
    <div class="tools">
      <v-select
        label="Выборка"
        return-object
        :items="queries"
        item-value="path"
        :disabled="loading"
        v-model="selection"
        @update:model-value="groups = []"
        style="flex-grow: 3"
      />
      <v-autocomplete
        v-if="selection.path === 'doctor'"
        label="Врач"
        :items="doctors"
        v-model="doctor"
      />
      <v-select
        v-if="selection.path === 'doctors-working-on-day'"
        label="День недели"
        v-model="day"
        :items="days"
      />
      <template v-if="report">
        <v-text-field type="date" label="С" v-model="start" />
        <v-text-field type="date" label="По" v-model="end" />
      </template>
      <v-btn
        color="primary"
        :loading="loading"
        :disabled="selection.path === 'doctor' && !doctor"
        @click="show"
      >
        Сформировать
      </v-btn>
    </div>
  </section>
  <section v-for="group in groups">
    <h3 v-if="group.doctor" class="pa-5">
      {{ group.doctor }} · доход {{ money(group.income) }}
    </h3>
    <v-table v-if="group.appointments.length">
      <thead>
        <tr>
          <th v-for="k in selection.columns">{{ labels[k] }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in group.appointments">
          <td v-for="k in selection.columns">{{ render(k, r[k]) }}</td>
        </tr>
      </tbody>
    </v-table>
    <footer v-else>Записей нет</footer>
  </section>
  <h3 v-if="groups.length && report">Доход клиники · {{ money(total) }}</h3>
</template>

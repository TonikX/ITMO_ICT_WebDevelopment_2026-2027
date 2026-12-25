<script setup>
import { ref, computed, toRef } from "vue";
import { pages } from "../config";
import { key, local } from "../format";
const props = defineProps({ page: String, records: Object });
defineEmits(["edit"]);
const page = toRef(props, "page");
const { db, choices, display } = props.records;
const query = ref(""),
  filters = ref({});
const visit = computed(() => page.value === "appointments");
const config = computed(() => pages[page.value]),
  fields = computed(() => config.value.fields),
  columns = computed(() => config.value.columns || Object.keys(fields.value));
const rows = computed(() => {
  const search = query.value?.trim().toLowerCase();
  const { date, doctor, status } = filters.value;
  return (db[page.value] || []).filter((row) => {
    if (visit.value) {
      if (date && local(row.visited_at).slice(0, 10) !== date) return false;
      if (doctor && row.doctor_id !== doctor) return false;
      if (status && display(row, "payment") !== status) return false;
    }
    if (!search) return true;
    return columns.value
      .map((field) => display(row, field))
      .join(" ")
      .toLowerCase()
      .includes(search);
  });
});
</script>

<template>
  <section>
    <div class="tools">
      <v-text-field
        clearable
        v-model="query"
        prepend-inner-icon="mdi-magnify"
        :label="page === 'patients' ? 'ФИО или номер карты' : 'Поиск'"
      />
      <template v-if="visit">
        <v-text-field v-model="filters.date" type="date" label="Дата" clearable />
        <v-autocomplete
          v-model="filters.doctor"
          :items="choices('doctor')"
          label="Врач"
          clearable
        />
        <v-select
          v-model="filters.status"
          clearable
          label="Оплата"
          :items="['Оплачен', 'К оплате']"
        />
      </template>
    </div>
    <v-table hover>
      <thead>
        <tr>
          <th v-for="k in columns" :key="k">
            {{
              fields[k] ||
              {
                full_name: "ФИО",
                doctor: "Врач",
                payment: "Статус",
                total_cost: "Стоимость",
              }[k]
            }}
          </th>
          <th />
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in rows" :key="key(r)" @click="$emit('edit', r)" class="click">
          <td v-for="k in columns" :key="k">
            <v-chip
              v-if="['payment', 'is_active'].includes(k)"
              size="small"
              :color="r[k] ? 'primary' : '#a45b0a'"
            >
              {{ display(r, k) }}
            </v-chip>
            <template v-else>{{ display(r, k) }}</template>
          </td>
          <td>
            <v-btn variant="text" icon="mdi-chevron-right" size="small" title="Открыть" />
          </td>
        </tr>
      </tbody>
    </v-table>
    <footer>
      {{ rows.length ? "Записей · " + rows.length : "Нет записей" }}
    </footer>
  </section>
</template>

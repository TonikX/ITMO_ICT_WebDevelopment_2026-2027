(function () {
  window.ZooComponents = window.ZooComponents || {};
  window.ZooComponents.ReportsPage = {
    props: ["reportActions", "reportTitle", "report", "reportSections", "reportLabel", "reportValue", "neighborId"],
    emits: ["update:neighborId", "runReport", "runNeighbors"],
    template: `
      <div>
        <div class="mb-5"><div class="eyebrow">Пять запросов варианта 19 и сводка</div><h1 class="title">Отчёты и запросы</h1><div class="muted">Выбери запрос. Результат появится ниже в виде таблицы.</div></div>
        <v-row><v-col v-for="item in reportActions" :key="item.path" cols="12" sm="6" lg="4"><v-card class="panel report-card pa-4 h-100"><div class="section-title">{{ item.title }}</div><div class="muted text-body-2 my-3">{{ item.description }}</div><v-btn color="primary" variant="tonal" @click="$emit('runReport', item)">Выполнить запрос</v-btn></v-card></v-col></v-row>
        <v-card class="panel pa-5 mt-3"><div class="section-title">Соседи по зданию</div><div class="muted text-body-2 mb-3">Укажи номер животного, чтобы найти соседей по текущему зданию.</div><div class="d-flex align-center flex-wrap ga-2"><v-text-field :model-value="neighborId" type="number" min="1" label="Номер животного" density="compact" hide-details style="max-width:240px" @update:model-value="$emit('update:neighborId', $event)" /><v-btn color="primary" @click="$emit('runNeighbors')">Найти соседей</v-btn></div></v-card>
        <v-card v-if="report !== null" class="panel pa-5 mt-5"><div class="d-flex flex-wrap justify-space-between align-center ga-3 mb-4"><div class="section-title">{{ reportTitle }}</div><v-chip size="small" color="primary" variant="tonal">Результат запроса</v-chip></div><v-alert v-if="Array.isArray(report) && !report.length" type="info" variant="tonal">По этому запросу сейчас нет записей.</v-alert><template v-for="section in reportSections" :key="section.title"><div v-if="reportSections.length > 1" class="section-title text-body-1 mt-4 mb-2">{{ section.title }}</div><div v-if="section.rows.length" class="table-scroll"><v-table density="comfortable"><thead><tr><th v-for="(value,key) in section.rows[0]" :key="key">{{ reportLabel(key) }}</th></tr></thead><tbody><tr v-for="(row,index) in section.rows" :key="index"><td v-for="(value,key) in row" :key="key">{{ reportValue(key,value) }}</td></tr></tbody></v-table></div><div v-else-if="!Array.isArray(report)" class="muted text-body-2">Нет данных.</div></template><v-alert v-if="report.total" class="mt-3" type="info" variant="tonal">Всего животных: {{ report.total.animal_count }} · сумма: {{ reportValue('total_cost',report.total.total_cost) }}</v-alert></v-card>
      </div>`,
  };
})();

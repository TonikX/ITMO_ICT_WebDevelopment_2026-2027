(function () {
  window.ZooComponents = window.ZooComponents || {};
  window.ZooComponents.AnimalsPage = {
    props: ["animals", "labels", "departmentName", "staffName"],
    emits: ["addAnimal", "details", "move", "edit", "remove"],
    template: `
      <div>
        <div class="d-flex flex-wrap justify-space-between align-end ga-4 mb-5"><div><div class="eyebrow">Учёт и перемещения</div><h1 class="title">Животные</h1><div class="muted">Карточки, сотрудники и история переселений</div></div><v-btn color="primary" prepend-icon="mdi-plus" @click="$emit('addAnimal')">Добавить животное</v-btn></div>
        <v-card class="panel pa-3"><div class="table-scroll"><v-table><thead><tr><th>Животное</th><th>Вид</th><th>Отдел</th><th>Сотрудники</th><th class="text-right">Действия</th></tr></thead><tbody><tr v-for="animal in animals" :key="animal.id"><td><button class="animal-link" @click="$emit('details', animal)">{{ animal.name }}</button><div class="muted text-caption">№ {{ animal.id }} · {{ animal.birth_date }}</div></td><td>{{ labels[animal.kind] || animal.kind }}</td><td>{{ departmentName(animal.department) }}</td><td><div class="staff-names">{{ (animal.staff || []).map(staffName).join(', ') || '—' }}</div></td><td class="text-right"><v-btn size="small" variant="text" @click="$emit('details', animal)">Карточка</v-btn><v-btn size="small" variant="text" @click="$emit('move', animal)">Переселить</v-btn><v-btn size="small" variant="text" @click="$emit('edit', animal)">Изменить</v-btn><v-btn size="small" color="error" variant="text" @click="$emit('remove', animal)">Удалить</v-btn></td></tr><tr v-if="!animals.length"><td colspan="5" class="muted text-center py-8">Животных пока нет.</td></tr></tbody></v-table></div></v-card>
      </div>`,
  };
})();

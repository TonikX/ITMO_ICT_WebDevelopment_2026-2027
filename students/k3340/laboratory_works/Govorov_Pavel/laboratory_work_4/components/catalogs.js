(function () {
  window.ZooComponents = window.ZooComponents || {};
  window.ZooComponents.CatalogsPage = {
    props: ["resourceKey", "resources", "currentResource", "catalogs", "catalogValue"],
    emits: ["update:resourceKey", "add", "edit", "remove"],
    template: `
      <div>
        <div class="mb-5"><div class="eyebrow">Справочная информация</div><h1 class="title">Справочники</h1></div>
        <v-card class="panel pa-5"><v-select :model-value="resourceKey" :items="Object.entries(resources).map(([value, resource]) => ({ title: resource.title, value }))" label="Раздел" style="max-width: 440px" @update:model-value="$emit('update:resourceKey', $event)" /><div class="d-flex justify-space-between align-center mb-3"><div class="section-title">{{ currentResource.title }}</div><v-btn color="primary" prepend-icon="mdi-plus" @click="$emit('add')">Добавить</v-btn></div><div class="table-scroll"><v-table><thead><tr><th v-for="field in currentResource.fields" :key="field[0]">{{ field[1] }}</th><th class="text-right">Действия</th></tr></thead><tbody><tr v-for="item in catalogs[resourceKey]" :key="item[currentResource.key || 'id']"><td v-for="field in currentResource.fields" :key="field[0]">{{ catalogValue(item, field) }}</td><td class="text-right"><v-btn size="small" variant="text" @click="$emit('edit', item)">Изменить</v-btn><v-btn size="small" color="error" variant="text" @click="$emit('remove', item)">Удалить</v-btn></td></tr><tr v-if="!catalogs[resourceKey].length"><td :colspan="currentResource.fields.length + 1" class="muted text-center py-6">Записей пока нет.</td></tr></tbody></v-table></div></v-card>
      </div>`,
  };
})();

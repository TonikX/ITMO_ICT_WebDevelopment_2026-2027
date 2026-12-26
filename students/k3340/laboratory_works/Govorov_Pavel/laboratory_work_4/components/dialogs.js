(function () {
  window.ZooComponents = window.ZooComponents || {};

  window.ZooComponents.AnimalDialog = {
    props: ["open", "saving", "editing", "form", "history", "catalogs", "labels", "keepers", "keeperCount", "availableCages", "newCageId", "newDietId", "extraPanel"],
    emits: ["update:open", "update:extraPanel", "save", "close"],
    template: `
      <v-dialog :model-value="open" max-width="920" scrollable @update:model-value="$emit('update:open', $event)">
        <v-card rounded="xl">
          <v-card-title class="pa-6 pb-2"><div class="eyebrow">Животное</div><div class="section-title">{{ editing ? 'Изменить карточку' : 'Новая карточка' }}</div><div class="muted text-body-2">Заполни обязательные поля, вольер выбирается среди свободных на дату поступления.</div></v-card-title>
          <v-card-text class="px-6">
            <v-row>
              <v-col cols="12" sm="6"><v-text-field v-model="form.name" label="Кличка *" variant="outlined" /></v-col>
              <v-col cols="12" sm="6"><v-select v-model="form.kind" label="Вид *" :items="[{title:'Млекопитающее',value:'mammal'},{title:'Птица',value:'bird'},{title:'Рептилия',value:'reptile'},{title:'Другое',value:'other'}]" variant="outlined" /></v-col>
              <v-col cols="12" sm="6"><v-text-field v-model="form.birth_date" type="date" label="Дата рождения *" variant="outlined" /></v-col>
              <v-col cols="12" sm="6"><v-select v-model="form.sex" label="Пол *" :items="[{title:'Самка',value:'female'},{title:'Самец',value:'male'},{title:'Неизвестен',value:'unknown'}]" variant="outlined" /></v-col>
              <v-col cols="12" sm="6"><v-select v-model="form.habitat" label="Зона обитания *" :items="catalogs.habitats.map(item=>({title:item.name+' · '+item.country,value:item.id}))" variant="outlined" /></v-col>
              <v-col cols="12" sm="6"><v-select v-model="form.department" label="Отдел *" :items="catalogs.departments.map(item=>({title:item.name,value:item.id}))" variant="outlined" /></v-col>
              <v-col v-if="form.kind === 'reptile'" cols="12" sm="6"><v-text-field v-model="form.temp_c" type="number" step="0.1" label="Нормальная температура, °C" variant="outlined" /></v-col>
              <v-col cols="12" sm="6"><v-text-field v-model="form.arrival_date" type="date" label="Дата поступления *" variant="outlined" /></v-col>
              <v-col cols="12" sm="6"><v-text-field v-model="form.owned_since" type="date" label="В зоопарке с" variant="outlined" clearable /></v-col>
              <v-col cols="12" sm="6"><v-select v-model="form.seller" label="Организация-продавец" :items="catalogs.sellers.map(item=>({title:item.name,value:item.id}))" variant="outlined" clearable /></v-col>
              <v-col cols="12"><v-select v-model="form.staff_ids" label="Сотрудники (минимум два смотрителя)" :items="catalogs.staff.map(item=>({title:[item.last_name,item.first_name,item.middle_name].filter(Boolean).join(' ')+' · '+labels[item.job],value:item.staff_no}))" multiple chips variant="outlined" /><div class="muted text-caption">Выбрано смотрителей: {{ keeperCount }} из 2 необходимых. Ветеринаров можно добавить отдельно.</div></v-col>
              <v-col v-if="!editing" cols="12" sm="6"><v-select :model-value="newCageId" label="Свободный вольер *" :items="availableCages.map(item=>({title:item.code,value:item.id}))" :disabled="!form.department || !availableCages.length" variant="outlined" @update:model-value="$emit('update:newCageId', $event)" /></v-col>
              <v-col v-if="!editing" cols="12" sm="6"><v-select :model-value="newDietId" label="Рацион *" :items="catalogs.diets.map(item=>({title:item.name+' · версия '+item.version,value:item.id}))" variant="outlined" @update:model-value="$emit('update:newDietId', $event)" /></v-col>
            </v-row>
            <v-alert v-if="!editing && form.department && !availableCages.length" type="warning" variant="tonal" class="mb-3">В этом отделе нет свободного вольера на выбранную дату. Выбери другую дату или добавь вольер в разделе «Справочники».</v-alert>
            <template v-if="editing">
              <div class="section-title mt-3 mb-2">История размещения</div><div class="muted text-caption mb-2">Даты в формате ГГГГ-ММ-ДД. Для обычного переселения используй кнопку «Переселить» в карточке животного.</div><v-textarea v-model="history.cage_stays" rows="3" variant="outlined" />
              <div class="section-title mt-3 mb-2">Рационы</div><div class="muted text-caption mb-2">Историю рационов можно изменить в формате JSON-массива.</div><v-textarea v-model="history.diet_history" rows="3" variant="outlined" />
            </template>
            <v-expansion-panels :model-value="extraPanel" class="mb-3" @update:model-value="$emit('update:extraPanel', $event)"><v-expansion-panel title="Дополнительные данные"><v-expansion-panel-text><div class="muted text-caption mb-2">У птиц winter_trips содержит place, leave_date и return_date. У рептилий hibernations содержит start_date и end_date. rentals содержит zoo, direction, start_date, end_date и cost.</div><v-textarea v-model="history.winter_trips" label="Зимовки птиц (JSON)" rows="2" variant="outlined" /><v-textarea v-model="history.hibernations" label="Спячка рептилий (JSON)" rows="2" variant="outlined" /><v-textarea v-model="history.rentals" label="Аренда (JSON)" rows="2" variant="outlined" /></v-expansion-panel-text></v-expansion-panel></v-expansion-panels>
          </v-card-text>
          <v-card-actions class="pa-6 pt-0"><v-spacer /><v-btn variant="text" :disabled="saving" @click="$emit('close')">Отмена</v-btn><v-btn color="primary" :loading="saving" :disabled="saving || (!editing && !availableCages.length)" @click="$emit('save')">{{ saving ? 'Сохраняю…' : 'Сохранить' }}</v-btn></v-card-actions>
        </v-card>
      </v-dialog>`,
  };

  window.ZooComponents.MoveDialog = {
    props: ["open", "saving", "error", "form", "dateMin", "animal", "availableCages", "cageName"],
    emits: ["update:open", "save", "clearError"],
    template: `
      <v-dialog :model-value="open" max-width="560" @update:model-value="$emit('update:open', $event)">
        <v-card rounded="xl">
          <v-card-title class="pa-6"><div class="eyebrow">История размещения</div><div class="section-title">Переселение {{ animal?.name }}</div></v-card-title>
          <v-card-text class="px-6">
            <v-alert v-if="error" class="mb-3" type="error" variant="tonal">{{ error }}</v-alert>
            <v-text-field :model-value="cageName(form.currentCage)" label="Текущий вольер" readonly variant="outlined" />
            <v-text-field v-model="form.start_date" type="date" label="Дата переселения" :min="dateMin" variant="outlined" @update:model-value="$emit('clearError')" />
            <v-alert type="info" variant="tonal" class="mb-3">Переселение вступит в силу {{ form.start_date }}. До этой даты текущий вольер — {{ cageName(form.currentCage) }}.</v-alert>
            <v-select v-model="form.cage" label="Свободный вольер на выбранную дату" :items="availableCages.map(item=>({title:item.code,value:item.id}))" :disabled="!availableCages.length" variant="outlined" @update:model-value="$emit('clearError')" />
            <v-alert v-if="!availableCages.length" type="warning" variant="tonal">На эту дату нет свободных вольеров в отделе. Выбери другую дату или добавь вольер в справочниках.</v-alert>
          </v-card-text>
          <v-card-actions class="pa-6 pt-0"><v-spacer /><v-btn variant="text" :disabled="saving" @click="$emit('update:open', false)">Отмена</v-btn><v-btn color="primary" :loading="saving" @click="$emit('save')">Оформить переселение</v-btn></v-card-actions>
        </v-card>
      </v-dialog>`,
  };

  window.ZooComponents.DetailsDialog = {
    props: ["open", "animal", "labels", "departmentName", "relatedName", "staffName", "cageName"],
    emits: ["update:open"],
    template: `
      <v-dialog :model-value="open" max-width="720" @update:model-value="$emit('update:open', $event)">
        <v-card v-if="animal" rounded="xl">
          <v-card-title class="pa-6"><div class="eyebrow">Карточка животного № {{ animal.id }}</div><div class="section-title">{{ animal.name }}</div></v-card-title>
          <v-card-text class="px-6"><v-row>
            <v-col cols="6"><div class="muted">Вид</div>{{ labels[animal.kind] }}</v-col><v-col cols="6"><div class="muted">Пол</div>{{ labels[animal.sex] }}</v-col><v-col cols="6"><div class="muted">Дата рождения</div>{{ animal.birth_date }}</v-col><v-col cols="6"><div class="muted">Отдел</div>{{ departmentName(animal.department) }}</v-col>
            <v-col cols="12"><div class="muted">Зона обитания</div>{{ relatedName('habitats', animal.habitat) }}</v-col>
            <v-col cols="12"><div class="muted">Закреплённые сотрудники</div><v-chip v-for="person in animal.staff" :key="person.staff_no" class="mr-1 mt-1" size="small">{{ staffName(person) }} · {{ labels[person.job] }}</v-chip></v-col>
            <v-col cols="12"><div class="muted mb-1">История размещения</div><div v-for="stay in animal.cage_stays" :key="stay.start_date">{{ cageName(stay.cage) }} · {{ stay.start_date }} — {{ stay.end_date || 'по настоящее время' }}</div></v-col>
            <v-col cols="12"><div class="muted mb-1">Рационы</div><div v-for="diet in animal.diet_history" :key="diet.start_date">{{ relatedName('diets', diet.diet) }} · {{ diet.start_date }} — {{ diet.end_date || 'по настоящее время' }}</div></v-col>
          </v-row></v-card-text>
          <v-card-actions class="pa-6 pt-0"><v-spacer /><v-btn color="primary" @click="$emit('update:open', false)">Закрыть</v-btn></v-card-actions>
        </v-card>
      </v-dialog>`,
  };

  window.ZooComponents.CatalogDialog = {
    props: ["open", "editing", "resource", "form", "catalogs"],
    emits: ["update:open", "save"],
    template: `
      <v-dialog :model-value="open" max-width="650" @update:model-value="$emit('update:open', $event)">
        <v-card rounded="xl"><v-card-title class="pa-6"><div class="section-title">{{ editing ? 'Изменить' : 'Добавить' }} · {{ resource.title }}</div></v-card-title>
          <v-card-text class="px-6"><template v-for="field in resource.fields" :key="field[0]">
            <v-select v-if="field[2] === 'select'" v-model="form[field[0]]" :label="field[1]" :items="(catalogs[field[3]] || []).map(item=>({title:item.name || item.code,value:item.id ?? item.code}))" variant="outlined" :clearable="field[4]" />
            <v-select v-else-if="field[2] === 'choice'" v-model="form[field[0]]" :label="field[1]" :items="field[3].map(pair=>({title:pair[1],value:pair[0]}))" variant="outlined" />
            <v-checkbox v-else-if="field[2] === 'boolean'" v-model="form[field[0]]" :label="field[1]" />
            <v-text-field v-else v-model="form[field[0]]" :label="field[1]" :type="field[2] === 'number' ? 'number' : field[2] === 'date' ? 'date' : 'text'" variant="outlined" :disabled="editing && field[0] === (resource.key || '')" />
          </template></v-card-text>
          <v-card-actions class="pa-6 pt-0"><v-spacer /><v-btn variant="text" @click="$emit('update:open', false)">Отмена</v-btn><v-btn color="primary" @click="$emit('save')">Сохранить</v-btn></v-card-actions>
        </v-card>
      </v-dialog>`,
  };
})();

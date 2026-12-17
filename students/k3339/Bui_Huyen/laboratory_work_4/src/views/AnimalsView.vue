<template>
  <section class="animals-page">
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-6">
      <div><div class="text-overline text-primary font-weight-bold">УПРАВЛЕНИЕ ЗООПАРКОМ</div><h1 class="text-h4 font-weight-bold">Животные</h1><p class="text-body-2 text-medium-emphasis mt-1">Карточки животных, поиск, фильтрация и полный CRUD.</p></div>
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreate">Добавить животное</v-btn>
    </div>
    <v-alert v-if="errorMessage" type="error" variant="tonal" closable class="mb-4">{{ errorMessage }}</v-alert>
    <v-card rounded="lg" elevation="0" class="border">
      <v-card-text class="d-flex flex-wrap ga-3">
        <v-text-field v-model="search" label="Поиск по кличке" prepend-inner-icon="mdi-magnify" variant="outlined" density="comfortable" hide-details clearable class="search-field" />
        <v-select v-model="genderFilter" :items="genderOptions" label="Пол" variant="outlined" density="comfortable" hide-details clearable class="filter-field" />
        <v-select v-model="speciesFilter" :items="speciesOptions" item-title="title" item-value="value" label="Вид" variant="outlined" density="comfortable" hide-details clearable class="filter-field" />
        <v-select v-model="habitatFilter" :items="habitatOptions" item-title="title" item-value="value" label="Зона обитания" variant="outlined" density="comfortable" hide-details clearable class="filter-field" />
        <v-btn variant="tonal" prepend-icon="mdi-refresh" :loading="loading" @click="load">Обновить</v-btn>
      </v-card-text>
      <v-divider /><v-progress-linear v-if="loading" indeterminate color="primary" />
      <v-data-table :headers="headers" :items="filteredAnimals" :items-per-page="10" item-value="id_animal" hover>
        <template #item.name="{ item }"><div class="font-weight-medium">{{ item.name }}</div><div class="text-caption text-medium-emphasis">ID: {{ item.id_animal }}</div></template>
        <template #item.gender="{ item }"><v-chip size="small" :color="item.gender === 'M' ? 'blue' : 'pink'" variant="tonal">{{ item.gender === 'M' ? 'Самец' : 'Самка' }}</v-chip></template>
        <template #item.species="{ item }">{{ speciesName(item.species) }}</template>
        <template #item.habitat_zone="{ item }">{{ habitatName(item.habitat_zone) }}</template>
        <template #item.actions="{ item }"><div class="d-flex justify-end ga-1"><v-btn icon="mdi-eye-outline" size="small" variant="text" aria-label="Подробнее" @click="openDetails(item)" /><v-btn icon="mdi-pencil-outline" size="small" variant="text" aria-label="Изменить" @click="openEdit(item)" /><v-btn icon="mdi-delete-outline" size="small" color="error" variant="text" aria-label="Удалить" @click="askDelete(item)" /></div></template>
        <template #no-data><div class="py-8 text-center text-medium-emphasis">Записи не найдены.</div></template>
      </v-data-table>
    </v-card>
    <v-dialog v-model="formDialog" max-width="680" persistent><v-card rounded="lg"><v-card-title class="pa-5">{{ editing ? 'Изменить животное' : 'Новое животное' }}</v-card-title><v-divider /><v-card-text class="pa-5">
      <v-alert v-if="formError" type="error" variant="tonal" class="mb-4">{{ formError }}</v-alert>
      <v-form ref="formRef" @submit.prevent="save"><v-row>
        <v-col cols="12" sm="6"><v-text-field v-model="form.name" label="Кличка" :rules="[required]" variant="outlined" /></v-col>
        <v-col cols="12" sm="6"><v-text-field v-model="form.birth_date" label="Дата рождения" type="date" :rules="[required, validBirthDate]" variant="outlined" /></v-col>
        <v-col cols="12" sm="6"><v-select v-model="form.gender" :items="genderOptions" label="Пол" :rules="[required]" variant="outlined" /></v-col>
        <v-col cols="12" sm="6"><v-select v-model="form.species" :items="speciesOptions" item-title="title" item-value="value" label="Вид" :rules="[required]" variant="outlined" /></v-col>
        <v-col cols="12"><v-select v-model="form.habitat_zone" :items="habitatOptions" item-title="title" item-value="value" label="Зона обитания" :rules="[required]" variant="outlined" /></v-col>
        <v-col cols="12"><v-textarea v-model="form.care_notes" label="Заметки по уходу" rows="3" variant="outlined" /></v-col>
      </v-row></v-form>
    </v-card-text><v-card-actions class="px-5 pb-5"><v-spacer /><v-btn variant="text" @click="formDialog = false">Отмена</v-btn><v-btn color="primary" :loading="saving" @click="save">{{ editing ? 'Сохранить' : 'Создать' }}</v-btn></v-card-actions></v-card></v-dialog>
    <v-dialog v-model="detailsDialog" max-width="900"><v-card v-if="selectedAnimal" rounded="lg"><v-card-title class="pa-5 d-flex align-center"><div><div class="text-overline text-primary">ПРОФИЛЬ ЖИВОТНОГО</div><div class="text-h5 font-weight-bold">{{ selectedAnimal.name }}</div></div><v-spacer/><v-chip color="primary" variant="tonal">ID {{ selectedAnimal.id_animal }}</v-chip></v-card-title><v-divider/><v-tabs v-model="detailTab" color="primary"><v-tab value="general">Основное</v-tab><v-tab value="diet">Рацион</v-tab><v-tab value="placement">Размещение</v-tab><v-tab value="staff">Сотрудники</v-tab><v-tab value="care">Особые периоды</v-tab></v-tabs><v-card-text class="pa-5"><v-window v-model="detailTab"><v-window-item value="general"><v-row><v-col cols="12" sm="6"><v-list density="comfortable"><v-list-item title="Дата рождения" :subtitle="selectedAnimal.birth_date"/><v-list-item title="Пол" :subtitle="selectedAnimal.gender === 'M' ? 'Самец' : 'Самка'"/><v-list-item title="Вид" :subtitle="speciesName(selectedAnimal.species)"/><v-list-item title="Зона обитания" :subtitle="habitatName(selectedAnimal.habitat_zone)"/></v-list></v-col><v-col cols="12" sm="6"><div class="text-subtitle-2 mb-2">Характеристики и уход</div><div class="text-body-2 text-medium-emphasis">{{ selectedAnimal.care_notes || 'Дополнительные характеристики и заметки не указаны.' }}</div><div class="text-subtitle-2 mt-4">Характеристики вида</div><div class="text-body-2 text-medium-emphasis">{{ speciesDescription(selectedAnimal.species) }}</div></v-col></v-row></v-window-item><v-window-item v-for="tab in relatedTabs" :key="tab.key" :value="tab.key"><div class="d-flex flex-wrap justify-end ga-2 mb-3"><v-btn v-for="action in tab.actions" :key="action.label" size="small" variant="tonal" color="primary" :to="{ name: `resource-${action.resource}`, query: { animalId: selectedAnimal.id_animal } }">{{ action.label }}</v-btn></div><v-progress-linear v-if="relatedLoading" indeterminate/><v-alert v-else-if="!related[tab.key]?.length" type="info" variant="tonal">Связанные записи не найдены.</v-alert><v-table v-else density="comfortable"><thead><tr><th v-for="column in tab.columns" :key="column">{{ column }}</th></tr></thead><tbody><tr v-for="(row,index) in related[tab.key]" :key="index"><td v-for="field in tab.fields" :key="field">{{ row[field] ?? '—' }}</td></tr></tbody></v-table></v-window-item></v-window></v-card-text><v-card-actions class="px-5 pb-5"><v-spacer/><v-btn color="primary" @click="detailsDialog = false">Закрыть</v-btn></v-card-actions></v-card></v-dialog>
    <v-dialog v-model="deleteDialog" max-width="440"><v-card rounded="lg"><v-card-title class="pa-5">Удалить животное?</v-card-title><v-card-text>Запись «{{ selectedAnimal?.name }}» будет удалена. Связанные ограничения базы данных могут запретить операцию.</v-card-text><v-card-actions class="px-5 pb-5"><v-spacer /><v-btn variant="text" @click="deleteDialog = false">Отмена</v-btn><v-btn color="error" :loading="saving" @click="remove">Удалить</v-btn></v-card-actions></v-card></v-dialog>
    <v-snackbar v-model="snackbar" :color="snackbarColor" timeout="3000">{{ snackbarText }}</v-snackbar>
  </section>
</template>
<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { animalsApi, type Animal } from '@/api/animals'
import { listResource, createResource, updateResource, deleteResource, type ApiRecord } from '@/api/resources'
import { getApiError } from '@/api/http'
const animals = ref<Animal[]>([]), species = ref<ApiRecord[]>([]), habitats = ref<ApiRecord[]>([])
const loading = ref(false), saving = ref(false), errorMessage = ref(''), formError = ref(''), search = ref('')
const genderFilter = ref<string | null>(null), speciesFilter = ref<number | null>(null), habitatFilter = ref<number | null>(null)
const formDialog = ref(false), detailsDialog = ref(false), deleteDialog = ref(false), editing = ref(false)
const detailTab = ref('general'), relatedLoading = ref(false)
const related = ref<Record<string, ApiRecord[]>>({})
const relatedTabs = [
  { key: 'diet', fields: ['diet','start','end'], columns: ['Рацион','Начало','Окончание'], actions: [{ label: 'Управлять рационами', resource: 'animal-diets' }] },
  { key: 'placement', fields: ['enclosure','start','end'], columns: ['Вольер','Начало','Окончание'], actions: [{ label: 'Управлять размещением', resource: 'animal-placements' }] },
  { key: 'staff', fields: ['specialist','start','end'], columns: ['Специалист','Начало','Окончание'], actions: [{ label: 'Назначить смотрителя', resource: 'animal-keepers' }, { label: 'Назначить ветеринара', resource: 'animal-veterinarians' }] },
  { key: 'care', fields: ['type','details','start','end'], columns: ['Тип','Данные','Начало','Окончание'], actions: [{ label: 'Зимовка птиц', resource: 'bird-wintering' }, { label: 'Спячка', resource: 'animal-hibernation' }] },
]
const selectedAnimal = ref<Animal | null>(null), snackbar = ref(false), snackbarText = ref(''), snackbarColor = ref('success'), formRef = ref()
const form = reactive({ name: '', birth_date: '', gender: 'M' as 'M' | 'F', care_notes: '', habitat_zone: null as number | null, species: null as number | null })
const required = (value: unknown) => !!value || 'Обязательное поле'
const validBirthDate = (value: unknown) => !value || String(value) <= new Date().toISOString().slice(0, 10) || 'Дата рождения не может быть в будущем'
const headers = [{ title: 'Животное', key: 'name' }, { title: 'Пол', key: 'gender' }, { title: 'Дата рождения', key: 'birth_date' }, { title: 'Вид', key: 'species' }, { title: 'Зона обитания', key: 'habitat_zone' }, { title: '', key: 'actions', sortable: false, align: 'end' as const }]
const genderOptions = [{ title: 'Самец', value: 'M' }, { title: 'Самка', value: 'F' }]
const speciesOptions = computed(() => species.value.map(x => ({ title: String(x.name_species), value: Number(x.id_species) })))
const habitatOptions = computed(() => habitats.value.map(x => ({ title: String(x.name_habitat_zone), value: Number(x.id_habitat_zone) })))
const filteredAnimals = computed(() => animals.value.filter(a => (!search.value || a.name.toLowerCase().includes(search.value.toLowerCase())) && (!genderFilter.value || a.gender === genderFilter.value) && (!speciesFilter.value || a.species === speciesFilter.value) && (!habitatFilter.value || a.habitat_zone === habitatFilter.value)))
function speciesName(id: number) { return String(species.value.find(x => Number(x.id_species) === id)?.name_species ?? `#${id}`) }
function habitatName(id: number) { return String(habitats.value.find(x => Number(x.id_habitat_zone) === id)?.name_habitat_zone ?? `#${id}`) }
function speciesDescription(id: number) { const item = species.value.find(x => Number(x.id_species) === id); if (!item) return '—'; const parts = [item.descr_species, item.normal_temp ? `Нормальная температура: ${item.normal_temp}` : null].filter(Boolean); return parts.join(' · ') || '—' }
function notify(message: string, color = 'success') { snackbarText.value = message; snackbarColor.value = color; snackbar.value = true }
async function load() { loading.value = true; errorMessage.value = ''; try { const [a,s,h] = await Promise.all([animalsApi.list(), listResource('species'), listResource('habitat-zones')]); animals.value = a; species.value = s; habitats.value = h } catch (e) { errorMessage.value = getApiError(e) } finally { loading.value = false } }
function resetForm() { Object.assign(form, { name: '', birth_date: '', gender: 'M', care_notes: '', habitat_zone: null, species: null }); formError.value = '' }
function openCreate() { editing.value = false; selectedAnimal.value = null; resetForm(); formDialog.value = true }
function openEdit(item: Animal) { editing.value = true; selectedAnimal.value = item; Object.assign(form, { name: item.name, birth_date: item.birth_date, gender: item.gender, care_notes: item.care_notes || '', habitat_zone: item.habitat_zone, species: item.species }); formError.value = ''; formDialog.value = true }
async function openDetails(item: Animal) {
  selectedAnimal.value = item; detailTab.value = 'general'; detailsDialog.value = true; related.value = {}
  relatedLoading.value = true
  try {
    const [diets, placements, keepers, vets, wintering, hibernations, dietCatalog, enclosures, employees] = await Promise.all([
      listResource('animal-diets'), listResource('animal-placements'), listResource('animal-keepers'),
      listResource('animal-veterinarians'), listResource('bird-wintering'), listResource('animal-hibernation'),
      listResource('diets'), listResource('enclosures'), listResource('employees'),
    ])
    const id = item.id_animal
    related.value = {
      diet: diets.filter(r => Number(r.animal) === id).map(r => ({ diet: String(dietCatalog.find(d => Number(d.id_diet) === Number(r.diet))?.name_diet ?? `#${r.diet}`), start: r.start_diet, end: r.end_diet })),
      placement: placements.filter(r => Number(r.animal) === id).map(r => ({ enclosure: String(enclosures.find(e => Number(e.id_enclosure) === Number(r.enclosure))?.num_enclosure ?? `#${r.enclosure}`), start: r.start_placement, end: r.end_placement })),
      staff: [
        ...keepers.filter(r => Number(r.animal) === id).map(r => ({ specialist: `Смотритель: ${employees.find(e => Number(e.id_employee) === Number(r.keeper))?.full_name ?? `#${r.keeper}`}`, start: r.keeper_start, end: r.keeper_end })),
        ...vets.filter(r => Number(r.animal) === id).map(r => ({ specialist: `Ветеринар: ${employees.find(e => Number(e.id_employee) === Number(r.veterinarian))?.full_name ?? `#${r.veterinarian}`}`, start: r.vet_start, end: r.vet_end })),
      ],
      care: [
        ...wintering.filter(r => Number(r.animal) === id).map(r => ({ type: 'Зимовка птиц', details: `${r.code || ''} ${r.country_wintering || ''}`.trim(), start: r.departure_date, end: r.arrival_date })),
        ...hibernations.filter(r => Number(r.animal) === id).map(r => ({ type: 'Спячка', details: '—', start: r.start_hibernation, end: r.end_hibernation })),
      ],
    }
  } catch { /* Основная карточка остаётся доступной, даже если связанный endpoint недоступен. */ }
  finally { relatedLoading.value = false }
}
function askDelete(item: Animal) { selectedAnimal.value = item; deleteDialog.value = true }
async function save() { const v = await formRef.value?.validate(); if (v && !v.valid) return; saving.value = true; formError.value = ''; const payload: ApiRecord = { ...form, habitat_zone: Number(form.habitat_zone), species: Number(form.species), care_notes: form.care_notes || null }; try { if (editing.value && selectedAnimal.value) await updateResource('animals', selectedAnimal.value.id_animal, payload); else await createResource('animals', payload); formDialog.value = false; await load(); notify(editing.value ? 'Данные животного обновлены.' : 'Животное добавлено.') } catch (e) { formError.value = getApiError(e) } finally { saving.value = false } }
async function remove() { if (!selectedAnimal.value) return; saving.value = true; try { await deleteResource('animals', selectedAnimal.value.id_animal); deleteDialog.value = false; await load(); notify('Животное удалено.') } catch (e) { notify(getApiError(e), 'error') } finally { saving.value = false } }
onMounted(load)
</script>
<style scoped>.animals-page{max-width:1500px;margin:0 auto}.search-field{min-width:240px;max-width:420px;flex:1 1 280px}.filter-field{min-width:160px;max-width:220px}</style>

<template>
  <section class="resource-page">
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-6">
      <div><div class="text-overline text-primary font-weight-bold">УПРАВЛЕНИЕ ДАННЫМИ</div><h1 class="text-h4 font-weight-bold">{{ config.title }}</h1><p class="text-body-2 text-medium-emphasis mt-1">{{ config.description }}</p></div>
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreate">Добавить</v-btn>
    </div>
    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4" closable @click:close="errorMessage = ''">{{ errorMessage }}</v-alert>
    <v-card rounded="lg" elevation="0" class="border">
      <v-card-text class="d-flex flex-wrap align-center ga-3">
        <v-text-field v-model="search" label="Поиск по записям" prepend-inner-icon="mdi-magnify" clearable hide-details density="comfortable" variant="outlined" class="search-field" />
        <v-select v-if="filterFields.length" v-model="filterKey" :items="filterFields" item-title="title" item-value="key" label="Фильтр по полю" clearable hide-details density="comfortable" variant="outlined" class="filter-field" />
        <v-select v-if="activeFilterOptions.length" v-model="filterValue" :items="activeFilterOptions" item-title="title" item-value="value" label="Значение" clearable hide-details density="comfortable" variant="outlined" class="filter-field" />
        <v-btn variant="tonal" prepend-icon="mdi-refresh" :loading="loading" @click="load">Обновить</v-btn>
        <v-chip variant="tonal" color="primary">Записей: {{ filteredRows.length }}</v-chip>
      </v-card-text>
      <v-divider /><v-progress-linear v-if="loading" indeterminate color="primary" />
      <v-data-table :headers="tableHeaders" :items="filteredRows" :items-per-page="10" hover>
        <template v-for="column in config.columns" #[`item.${column.key}`]="{ item }" :key="column.key"><span>{{ displayColumn(item, column.key) }}</span></template>
        <template #item.actions="{ item }"><div class="d-flex justify-end ga-1"><v-btn icon="mdi-eye-outline" size="small" variant="text" aria-label="Подробнее" @click="openDetails(item)"/><v-btn icon="mdi-pencil-outline" size="small" variant="text" aria-label="Изменить" :disabled="!hasPrimaryKey(item)" @click="openEdit(item)"/><v-btn icon="mdi-delete-outline" size="small" color="error" variant="text" aria-label="Удалить" :disabled="!hasPrimaryKey(item)" @click="askDelete(item)"/></div></template>
        <template #no-data><div class="py-8 text-center text-medium-emphasis">Нет данных для отображения.</div></template>
      </v-data-table>
    </v-card>

    <v-dialog v-model="detailsDialog" max-width="650"><v-card v-if="selected" rounded="lg"><v-card-title class="pa-5">Информация о записи</v-card-title><v-divider/><v-card-text class="pa-5"><v-list density="comfortable"><v-list-item v-for="column in config.columns" :key="column.key" :title="column.title" :subtitle="displayColumn(selected, column.key)"/></v-list></v-card-text><v-card-actions class="px-5 pb-5"><v-spacer/><v-btn variant="text" @click="detailsDialog = false">Закрыть</v-btn><v-btn color="primary" @click="editSelected">Изменить</v-btn></v-card-actions></v-card></v-dialog>

    <v-dialog v-model="dialog" max-width="720" persistent><v-card rounded="lg"><v-card-title class="pa-5">{{ editing ? 'Изменить запись' : 'Новая запись' }}</v-card-title><v-divider/><v-card-text class="pa-5"><v-alert v-if="formError" type="error" variant="tonal" class="mb-4" style="white-space:pre-line">{{ formError }}</v-alert><v-form ref="formRef" @submit.prevent="save"><v-row>
      <v-col v-for="field in config.fields" :key="field.key" cols="12" :sm="field.type === 'textarea' ? 12 : 6">
        <v-select v-if="field.type === 'select'" v-model="form[field.key]" :items="fieldOptions[field.key] || field.options || []" item-title="title" item-value="value" :label="field.label" :rules="field.required ? [required] : []" variant="outlined" clearable :disabled="isLockedField(field.key)" />
        <v-textarea v-else-if="field.type === 'textarea'" v-model="form[field.key]" :label="field.label" :rules="field.required ? [required] : []" variant="outlined" rows="2" />
        <v-switch v-else-if="field.type === 'boolean'" v-model="form[field.key]" :label="field.label" color="primary" />
        <v-text-field v-else v-model="form[field.key]" :label="field.label" :type="field.type === 'number' ? 'number' : field.type === 'date' ? 'date' : field.type === 'email' ? 'email' : 'text'" :min="field.type === 'number' ? 0 : undefined" :rules="fieldRules(field)" :hint="field.hint" variant="outlined" />
      </v-col>
    </v-row></v-form></v-card-text><v-card-actions class="px-5 pb-5"><v-spacer/><v-btn variant="text" @click="dialog = false">Отмена</v-btn><v-btn color="primary" :loading="saving" @click="save">{{ editing ? 'Сохранить' : 'Создать' }}</v-btn></v-card-actions></v-card></v-dialog>

    <v-dialog v-model="deleteDialog" max-width="440"><v-card rounded="lg"><v-card-title class="pa-5">Удалить запись?</v-card-title><v-card-text>Вы уверены, что хотите удалить выбранную запись? Если на неё ссылаются другие данные, сервер может запретить удаление.</v-card-text><v-card-actions class="px-5 pb-5"><v-spacer/><v-btn variant="text" @click="deleteDialog = false">Отмена</v-btn><v-btn color="error" :loading="saving" @click="remove">Удалить</v-btn></v-card-actions></v-card></v-dialog>
    <v-snackbar v-model="snackbar" :color="snackbarColor" timeout="3500">{{ snackbarText }}</v-snackbar>
  </section>
</template>
<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { resourceConfigs, listResource, createResource, updateResource, deleteResource, type ApiRecord, type ResourceConfig, type SelectOption, type FieldConfig } from '@/api/resources'
import { getApiError } from '@/api/http'
const route = useRoute()
const fallbackResourceConfig: ResourceConfig = resourceConfigs.species!
const config = computed<ResourceConfig>(() => {
  const key = String(route.meta.resourceKey ?? '')
  return resourceConfigs[key] ?? fallbackResourceConfig
})
const rows = ref<ApiRecord[]>([]), loading = ref(false), saving = ref(false), search = ref(''), errorMessage = ref(''), formError = ref('')
const dialog = ref(false), detailsDialog = ref(false), deleteDialog = ref(false), editing = ref(false), selected = ref<ApiRecord | null>(null), formRef = ref()
const snackbar = ref(false), snackbarText = ref(''), snackbarColor = ref('success')
const form = reactive<Record<string, any>>({}), fieldOptions = reactive<Record<string, SelectOption[]>>({})
const filterKey = ref(''), filterValue = ref<number|string|null>(null)
const required = (v: unknown) => (v !== null && v !== undefined && String(v).trim() !== '') || 'Обязательное поле'
const tableHeaders = computed(() => [...config.value.columns.map(c => ({ title: c.title, key: c.key })), { title: 'Действия', key: 'actions', sortable: false, align: 'end' as const }])
const filterFields = computed(() => config.value.fields.filter(f => f.type === 'select' && (fieldOptions[f.key]?.length || f.options?.length)).map(f => ({ key: f.key, title: f.label })))
const activeFilterOptions = computed(() => filterKey.value ? fieldOptions[filterKey.value] || config.value.fields.find(f => f.key === filterKey.value)?.options || [] : [])
const filteredRows = computed(() => rows.value.filter(row => {
  const matchesSearch = !search.value || config.value.searchKeys.some(key => String(row[key] ?? '').toLowerCase().includes(search.value.toLowerCase())) || config.value.fields.some(f => String(resolveLabel(f.key, row[f.key]) ?? '').toLowerCase().includes(search.value.toLowerCase()))
  const matchesFilter = !filterKey.value || filterValue.value === null || String(row[filterKey.value]) === String(filterValue.value)
  const routeAnimal = route.query.animalId
  const matchesAnimal = !routeAnimal || !config.value.fields.some(f => f.key === 'animal') || String(row.animal) === String(routeAnimal)
  return matchesSearch && matchesFilter && matchesAnimal
}))
function displayValue(value: unknown) { if (typeof value === 'boolean') return value ? 'Да' : 'Нет'; if (value === null || value === undefined || value === '') return '—'; const labels: Record<string, string> = { MAMMAL: 'Млекопитающие', BIRD: 'Птицы', REPTILE: 'Пресмыкающиеся', SUMMER: 'Летнее', WINTER: 'Зимнее', INDIVIDUAL: 'Индивидуальный', COMMUNAL: 'Коммунальный', IN: 'Входящая', OUT: 'Исходящая' }; return labels[String(value)] ?? String(value) }
function resolveLabel(key: string, value: unknown) { const opts = fieldOptions[key]; const found = opts?.find(o => String(o.value) === String(value)); return found?.title }
function displayColumn(row: ApiRecord, key: string) { const field = config.value.fields.find(f => f.key === key); const related = field ? resolveLabel(key, row[key]) : undefined; return related ?? displayValue(row[key]) }
function notify(message: string, color = 'success') { snackbarText.value = message; snackbarColor.value = color; snackbar.value = true }
function isLockedField(key: string) { return key === 'animal' && Boolean(route.query.animalId) }
function fieldRules(field: FieldConfig) { const rules: ((v: unknown) => true|string)[] = field.required ? [required] : []; if (field.type === 'email') rules.push(v => !v || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(v)) || 'Введите корректный email'); if (field.type === 'number') rules.push(v => v === '' || v === null || Number(v) >= 0 || 'Значение не может быть отрицательным'); return rules }
async function loadOptions() { for (const field of config.value.fields) { if (!field.optionsEndpoint) continue; try { const options = await listResource(field.optionsEndpoint); fieldOptions[field.key] = options.map(item => ({ title: String(item[field.optionTitle || 'id'] ?? item[field.optionValue || 'id']), value: item[field.optionValue || 'id'] as number|string })) } catch { fieldOptions[field.key] = [] } } }
async function load() { loading.value = true; errorMessage.value = ''; try { rows.value = await listResource(config.value.endpoint) } catch (e) { errorMessage.value = getApiError(e) } finally { loading.value = false } }
function resetForm() { for (const key of Object.keys(form)) delete form[key]; for (const field of config.value.fields) form[field.key] = field.type === 'boolean' ? false : field.type === 'select' ? null : ''; if (route.query.animalId && config.value.fields.some(f => f.key === 'animal')) form.animal = Number(route.query.animalId); formError.value = '' }
function openCreate() { editing.value = false; selected.value = null; resetForm(); dialog.value = true }
function openEdit(row: ApiRecord) { editing.value = true; selected.value = row; resetForm(); for (const field of config.value.fields) form[field.key] = row[field.key] ?? (field.type === 'boolean' ? false : ''); dialog.value = true }
function openDetails(row: ApiRecord) { selected.value = row; detailsDialog.value = true }
function editSelected() { if (!selected.value) return; detailsDialog.value = false; openEdit(selected.value) }
function askDelete(row: ApiRecord) { selected.value = row; deleteDialog.value = true }
function hasPrimaryKey(row: ApiRecord) { return row[config.value.idField] !== undefined && row[config.value.idField] !== null }
function recordId(row: ApiRecord) { const value = row[config.value.idField]; if (value === undefined || value === null) throw new Error(`Не найден ключ записи: ${config.value.idField}`); return value as string|number }
function validateDateRanges(payload: ApiRecord) { const pairs: ReadonlyArray<readonly [start: string, end: string]> = [['start_diet','end_diet'],['start_placement','end_placement'],['keeper_start','keeper_end'],['vet_start','vet_end'],['start_hibernation','end_hibernation'],['departure_date','arrival_date'],['start_rental','end_rental']]; for (const [start, end] of pairs) { const startValue = payload[start]; const endValue = payload[end]; if (startValue && endValue && String(endValue) < String(startValue)) throw new Error(`Дата окончания (${end}) не может быть раньше даты начала (${start}).`) } }
async function save() { const result = await formRef.value?.validate(); if (result && !result.valid) return; saving.value = true; formError.value = ''; const payload: ApiRecord = {}; for (const field of config.value.fields) { const value = form[field.key]; payload[field.key] = field.type === 'number' ? (value === '' || value === null ? null : Number(value)) : field.type === 'select' && value !== null && value !== '' && !Number.isNaN(Number(value)) ? Number(value) : value === '' ? null : value } try { validateDateRanges(payload); if (editing.value && selected.value) await updateResource(config.value.endpoint, recordId(selected.value), payload); else await createResource(config.value.endpoint, payload); dialog.value = false; await load(); notify(editing.value ? 'Запись обновлена.' : 'Запись создана.') } catch (e) { formError.value = getApiError(e) } finally { saving.value = false } }
async function remove() { if (!selected.value) return; saving.value = true; try { await deleteResource(config.value.endpoint, recordId(selected.value)); deleteDialog.value = false; await load(); notify('Запись удалена.') } catch (e) { notify(getApiError(e), 'error') } finally { saving.value = false } }
async function initialize() { filterKey.value = ''; filterValue.value = null; await loadOptions(); await load() }
watch(() => config.value.key, initialize)
watch(filterKey, () => { filterValue.value = null })
onMounted(initialize)
</script>
<style scoped>.resource-page{max-width:1500px;margin:0 auto}.search-field{max-width:420px;min-width:230px;flex:1 1 260px}.filter-field{min-width:180px;max-width:240px}</style>

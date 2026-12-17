import api from './http'

export type ApiRecord = Record<string, unknown>
export type SelectOption = { title: string; value: number | string }

export async function listResource<T extends ApiRecord = ApiRecord>(endpoint: string): Promise<T[]> {
  const { data } = await api.get<T[] | { results: T[] }>(`/api/${endpoint}/`)
  return Array.isArray(data) ? data : data.results
}

export async function getResource<T extends ApiRecord = ApiRecord>(endpoint: string, id: number | string): Promise<T> {
  const { data } = await api.get<T>(`/api/${endpoint}/${id}/`)
  return data
}

export async function createResource<T extends ApiRecord = ApiRecord>(endpoint: string, payload: ApiRecord): Promise<T> {
  const { data } = await api.post<T>(`/api/${endpoint}/`, payload)
  return data
}

export async function updateResource<T extends ApiRecord = ApiRecord>(endpoint: string, id: number | string, payload: ApiRecord): Promise<T> {
  const { data } = await api.patch<T>(`/api/${endpoint}/${id}/`, payload)
  return data
}

export async function deleteResource(endpoint: string, id: number | string): Promise<void> {
  await api.delete(`/api/${endpoint}/${id}/`)
}

export interface FieldConfig {
  key: string
  label: string
  type?: 'text' | 'number' | 'date' | 'textarea' | 'select' | 'boolean' | 'email'
  required?: boolean
  optionsEndpoint?: string
  optionValue?: string
  optionTitle?: string
  options?: SelectOption[]
  hint?: string
}

export interface ColumnConfig {
  key: string
  title: string
}

export interface ResourceConfig {
  key: string
  endpoint: string
  title: string
  singular: string
  description: string
  idField: string
  fields: FieldConfig[]
  columns: ColumnConfig[]
  searchKeys: string[]
}

const choice = (values: string[]): SelectOption[] => values.map((v) => ({ title: v, value: v }))

export const resourceConfigs: Record<string, ResourceConfig> = {
  species: {
    key: 'species', endpoint: 'species', title: 'Виды животных', singular: 'вид',
    description: 'Справочник биологических видов и классов животных.',
    idField: 'id_species',
    fields: [
      { key: 'name_species', label: 'Название вида', required: true },
      { key: 'animal_class', label: 'Класс животных', type: 'select', required: true, options: choice(['MAMMAL', 'BIRD', 'REPTILE']) },
      { key: 'descr_species', label: 'Описание', type: 'textarea' },
      { key: 'normal_temp', label: 'Нормальная температура', type: 'number' },
    ],
    columns: [{ key: 'id_species', title: 'ID' }, { key: 'name_species', title: 'Название' }, { key: 'animal_class', title: 'Класс' }, { key: 'normal_temp', title: 'Температура' }],
    searchKeys: ['name_species', 'animal_class'],
  },
  'habitat-zones': {
    key: 'habitat-zones', endpoint: 'habitat-zones', title: 'Зоны обитания', singular: 'зону',
    description: 'Географические зоны естественного обитания животных.',
    idField: 'id_habitat_zone',
    fields: [
      { key: 'name_habitat_zone', label: 'Название зоны', required: true },
      { key: 'continent', label: 'Континент', required: true },
      { key: 'country_habitat', label: 'Страна', required: true },
      { key: 'description_habitat_zone', label: 'Описание', type: 'textarea' },
    ],
    columns: [{ key: 'id_habitat_zone', title: 'ID' }, { key: 'name_habitat_zone', title: 'Название' }, { key: 'continent', title: 'Континент' }, { key: 'country_habitat', title: 'Страна' }],
    searchKeys: ['name_habitat_zone', 'continent', 'country_habitat'],
  },
  'diet-types': {
    key: 'diet-types', endpoint: 'diet-types', title: 'Типы питания', singular: 'тип питания',
    description: 'Справочник типов рациона.',
    idField: 'id',
    fields: [{ key: 'name_diet_type', label: 'Название', required: true }, { key: 'descr_diet_type', label: 'Описание', type: 'textarea' }],
    columns: [{ key: 'id', title: 'ID' }, { key: 'name_diet_type', title: 'Название' }, { key: 'descr_diet_type', title: 'Описание' }],
    searchKeys: ['name_diet_type', 'descr_diet_type'],
  },
  diets: {
    key: 'diets', endpoint: 'diets', title: 'Рационы', singular: 'рацион',
    description: 'Рационы питания с привязкой к типу питания.',
    idField: 'id_diet',
    fields: [
      { key: 'num_diet', label: 'Номер рациона', type: 'number', required: true },
      { key: 'name_diet', label: 'Название', required: true },
      { key: 'diet_type', label: 'Тип питания', type: 'select', required: true, optionsEndpoint: 'diet-types', optionValue: 'id', optionTitle: 'name_diet_type' },
      { key: 'descr_diet', label: 'Описание', type: 'textarea' },
    ],
    columns: [{ key: 'id_diet', title: 'ID' }, { key: 'num_diet', title: '№' }, { key: 'name_diet', title: 'Название' }, { key: 'diet_type', title: 'ID типа' }],
    searchKeys: ['name_diet', 'num_diet'],
  },
  'animal-diets': {
    key: 'animal-diets', endpoint: 'animal-diets', title: 'Назначение рационов', singular: 'назначение',
    description: 'История назначения рационов животным.',
    idField: 'id',
    fields: [
      { key: 'animal', label: 'Животное', type: 'select', required: true, optionsEndpoint: 'animals', optionValue: 'id_animal', optionTitle: 'name' },
      { key: 'diet', label: 'Рацион', type: 'select', required: true, optionsEndpoint: 'diets', optionValue: 'id_diet', optionTitle: 'name_diet' },
      { key: 'start_diet', label: 'Начало действия', type: 'date', required: true },
      { key: 'end_diet', label: 'Окончание действия', type: 'date' },
    ],
    columns: [{ key: 'id', title: 'ID' }, { key: 'animal', title: 'ID животного' }, { key: 'diet', title: 'ID рациона' }, { key: 'start_diet', title: 'С' }, { key: 'end_diet', title: 'По' }],
    searchKeys: ['animal', 'diet', 'start_diet'],
  },
  departments: {
    key: 'departments', endpoint: 'departments', title: 'Отделы', singular: 'отдел',
    description: 'Организационная структура зоопарка.',
    idField: 'id_dept',
    fields: [{ key: 'name_dept', label: 'Название отдела', required: true }, { key: 'descr_dept', label: 'Описание', type: 'textarea' }],
    columns: [{ key: 'id_dept', title: 'ID' }, { key: 'name_dept', title: 'Название' }, { key: 'descr_dept', title: 'Описание' }],
    searchKeys: ['name_dept', 'descr_dept'],
  },
  buildings: {
    key: 'buildings', endpoint: 'buildings', title: 'Здания', singular: 'здание',
    description: 'Летние и зимние здания, принадлежащие отделам.',
    idField: 'id_building',
    fields: [
      { key: 'name_building', label: 'Название здания', required: true },
      { key: 'building_type', label: 'Тип здания', type: 'select', required: true, options: choice(['SUMMER', 'WINTER']) },
      { key: 'department', label: 'Отдел', type: 'select', required: true, optionsEndpoint: 'departments', optionValue: 'id_dept', optionTitle: 'name_dept' },
    ],
    columns: [{ key: 'id_building', title: 'ID' }, { key: 'name_building', title: 'Название' }, { key: 'building_type', title: 'Тип' }, { key: 'department', title: 'ID отдела' }],
    searchKeys: ['name_building', 'building_type', 'department'],
  },
  enclosures: {
    key: 'enclosures', endpoint: 'enclosures', title: 'Вольеры', singular: 'вольер',
    description: 'Учет индивидуальных и коммунальных вольеров.',
    idField: 'id_enclosure',
    fields: [
      { key: 'num_enclosure', label: 'Номер вольера', required: true },
      { key: 'building', label: 'Здание', type: 'select', required: true, optionsEndpoint: 'buildings', optionValue: 'id_building', optionTitle: 'name_building' },
      { key: 'type_enclosure', label: 'Тип', type: 'select', required: true, options: choice(['INDIVIDUAL', 'COMMUNAL']) },
      { key: 'is_isolated', label: 'Изолированный', type: 'boolean' },
    ],
    columns: [{ key: 'id_enclosure', title: 'ID' }, { key: 'num_enclosure', title: 'Номер' }, { key: 'building', title: 'ID здания' }, { key: 'type_enclosure', title: 'Тип' }, { key: 'is_isolated', title: 'Изоляция' }],
    searchKeys: ['num_enclosure', 'type_enclosure'],
  },
  features: {
    key: 'features', endpoint: 'features', title: 'Особенности вольеров', singular: 'особенность',
    description: 'Справочник характеристик вольеров.',
    idField: 'id_feature',
    fields: [{ key: 'name_feature', label: 'Название особенности', required: true }],
    columns: [{ key: 'id_feature', title: 'ID' }, { key: 'name_feature', title: 'Название' }],
    searchKeys: ['name_feature'],
  },
  'enclosure-features': {
    key: 'enclosure-features', endpoint: 'enclosure-features', title: 'Оснащение вольеров', singular: 'связь',
    description: 'Связь вольеров с их особенностями.',
    idField: 'id',
    fields: [
      { key: 'enclosure', label: 'Вольер', type: 'select', required: true, optionsEndpoint: 'enclosures', optionValue: 'id_enclosure', optionTitle: 'num_enclosure' },
      { key: 'feature', label: 'Особенность', type: 'select', required: true, optionsEndpoint: 'features', optionValue: 'id_feature', optionTitle: 'name_feature' },
    ],
    columns: [{ key: 'id', title: 'ID' }, { key: 'enclosure', title: 'ID вольера' }, { key: 'feature', title: 'ID особенности' }],
    searchKeys: ['enclosure', 'feature'],
  },
  'animal-placements': {
    key: 'animal-placements', endpoint: 'animal-placements', title: 'История размещения', singular: 'размещение',
    description: 'История размещения животных по вольерам.',
    idField: 'id',
    fields: [
      { key: 'animal', label: 'Животное', type: 'select', required: true, optionsEndpoint: 'animals', optionValue: 'id_animal', optionTitle: 'name' },
      { key: 'enclosure', label: 'Вольер', type: 'select', required: true, optionsEndpoint: 'enclosures', optionValue: 'id_enclosure', optionTitle: 'num_enclosure' },
      { key: 'start_placement', label: 'Дата начала', type: 'date', required: true },
      { key: 'end_placement', label: 'Дата окончания', type: 'date' },
    ],
    columns: [{ key: 'id', title: 'ID' }, { key: 'animal', title: 'ID животного' }, { key: 'enclosure', title: 'ID вольера' }, { key: 'start_placement', title: 'С' }, { key: 'end_placement', title: 'По' }],
    searchKeys: ['animal', 'enclosure', 'start_placement'],
  },
  employees: {
    key: 'employees', endpoint: 'employees', title: 'Сотрудники', singular: 'сотрудника',
    description: 'Карточки сотрудников зоопарка.',
    idField: 'id_employee',
    fields: [
      { key: 'num_employee', label: 'Табельный номер', required: true },
      { key: 'full_name', label: 'ФИО', required: true },
      { key: 'birth_date_emp', label: 'Дата рождения', type: 'date', required: true },
      { key: 'phone', label: 'Телефон', required: true },
      { key: 'email', label: 'Email', type: 'email' },
    ],
    columns: [{ key: 'id_employee', title: 'ID' }, { key: 'num_employee', title: 'Табельный №' }, { key: 'full_name', title: 'ФИО' }, { key: 'phone', title: 'Телефон' }, { key: 'email', title: 'Email' }],
    searchKeys: ['num_employee', 'full_name', 'phone', 'email'],
  },
  keepers: {
    key: 'keepers', endpoint: 'keepers', title: 'Смотрители', singular: 'смотрителя',
    description: 'Сотрудники, имеющие роль смотрителя.',
    idField: 'employee',
    fields: [{ key: 'employee', label: 'Сотрудник', type: 'select', required: true, optionsEndpoint: 'employees', optionValue: 'id_employee', optionTitle: 'full_name' }],
    columns: [{ key: 'employee', title: 'ID сотрудника' }, { key: 'employee_name', title: 'ФИО' }],
    searchKeys: ['employee'],
  },
  veterinarians: {
    key: 'veterinarians', endpoint: 'veterinarians', title: 'Ветеринары', singular: 'ветеринара',
    description: 'Сотрудники, имеющие роль ветеринара.',
    idField: 'employee',
    fields: [{ key: 'employee', label: 'Сотрудник', type: 'select', required: true, optionsEndpoint: 'employees', optionValue: 'id_employee', optionTitle: 'full_name' }],
    columns: [{ key: 'employee', title: 'ID сотрудника' }, { key: 'employee_name', title: 'ФИО' }],
    searchKeys: ['employee'],
  },
  'animal-keepers': {
    key: 'animal-keepers', endpoint: 'animal-keepers', title: 'Назначения смотрителей', singular: 'назначение',
    description: 'Периоды закрепления смотрителей за животными.',
    idField: 'id',
    fields: [
      { key: 'animal', label: 'Животное', type: 'select', required: true, optionsEndpoint: 'animals', optionValue: 'id_animal', optionTitle: 'name' },
      { key: 'keeper', label: 'Смотритель', type: 'select', required: true, optionsEndpoint: 'keepers', optionValue: 'employee', optionTitle: 'employee_name' },
      { key: 'keeper_start', label: 'Дата начала', type: 'date', required: true },
      { key: 'keeper_end', label: 'Дата окончания', type: 'date' },
    ],
    columns: [{ key: 'id', title: 'ID' }, { key: 'animal', title: 'ID животного' }, { key: 'keeper', title: 'ID смотрителя' }, { key: 'keeper_start', title: 'С' }, { key: 'keeper_end', title: 'По' }],
    searchKeys: ['animal', 'keeper', 'keeper_start'],
  },
  'animal-veterinarians': {
    key: 'animal-veterinarians', endpoint: 'animal-veterinarians', title: 'Назначения ветеринаров', singular: 'назначение',
    description: 'Периоды ветеринарного наблюдения за животными.',
    idField: 'id',
    fields: [
      { key: 'animal', label: 'Животное', type: 'select', required: true, optionsEndpoint: 'animals', optionValue: 'id_animal', optionTitle: 'name' },
      { key: 'veterinarian', label: 'Ветеринар', type: 'select', required: true, optionsEndpoint: 'veterinarians', optionValue: 'employee', optionTitle: 'employee_name' },
      { key: 'vet_start', label: 'Дата начала', type: 'date', required: true },
      { key: 'vet_end', label: 'Дата окончания', type: 'date' },
    ],
    columns: [{ key: 'id', title: 'ID' }, { key: 'animal', title: 'ID животного' }, { key: 'veterinarian', title: 'ID ветеринара' }, { key: 'vet_start', title: 'С' }, { key: 'vet_end', title: 'По' }],
    searchKeys: ['animal', 'veterinarian', 'vet_start'],
  },
  'bird-wintering': {
    key: 'bird-wintering', endpoint: 'bird-wintering', title: 'Зимовка птиц', singular: 'запись зимовки',
    description: 'Планирование перелетов и периодов зимовки птиц.',
    idField: 'id_wintering',
    fields: [
      { key: 'animal', label: 'Птица', type: 'select', required: true, optionsEndpoint: 'animals', optionValue: 'id_animal', optionTitle: 'name' },
      { key: 'code', label: 'Код', required: true },
      { key: 'country_wintering', label: 'Страна зимовки', required: true },
      { key: 'departure_date', label: 'Дата отправления', type: 'date', required: true },
      { key: 'arrival_date', label: 'Дата прибытия', type: 'date', required: true },
    ],
    columns: [{ key: 'id_wintering', title: 'ID' }, { key: 'animal', title: 'ID птицы' }, { key: 'code', title: 'Код' }, { key: 'country_wintering', title: 'Страна' }, { key: 'departure_date', title: 'Отправление' }, { key: 'arrival_date', title: 'Прибытие' }],
    searchKeys: ['code', 'country_wintering', 'animal'],
  },
  'animal-hibernation': {
    key: 'animal-hibernation', endpoint: 'animal-hibernation', title: 'Спячка животных', singular: 'период спячки',
    description: 'Учет периодов зимней спячки животных.',
    idField: 'id_hibernation',
    fields: [
      { key: 'animal', label: 'Животное', type: 'select', required: true, optionsEndpoint: 'animals', optionValue: 'id_animal', optionTitle: 'name' },
      { key: 'start_hibernation', label: 'Начало спячки', type: 'date' },
      { key: 'end_hibernation', label: 'Окончание спячки', type: 'date' },
    ],
    columns: [{ key: 'id_hibernation', title: 'ID' }, { key: 'animal', title: 'ID животного' }, { key: 'start_hibernation', title: 'Начало' }, { key: 'end_hibernation', title: 'Окончание' }],
    searchKeys: ['animal', 'start_hibernation', 'end_hibernation'],
  },
  organizations: {
    key: 'organizations', endpoint: 'organizations', title: 'Организации-партнеры', singular: 'организацию',
    description: 'Зоопарки и другие организации-партнеры.',
    idField: 'id_org',
    fields: [
      { key: 'name_org', label: 'Название организации', required: true },
      { key: 'address', label: 'Адрес', required: true },
      { key: 'phone_org', label: 'Телефон', required: true },
      { key: 'email_org', label: 'Email', type: 'email' },
    ],
    columns: [{ key: 'id_org', title: 'ID' }, { key: 'name_org', title: 'Название' }, { key: 'address', title: 'Адрес' }, { key: 'phone_org', title: 'Телефон' }, { key: 'email_org', title: 'Email' }],
    searchKeys: ['name_org', 'address', 'phone_org', 'email_org'],
  },
  'animal-purchases': {
    key: 'animal-purchases', endpoint: 'animal-purchases', title: 'Приобретение животных', singular: 'запись о приобретении',
    description: 'Учет приобретенных животных и организаций-продавцов.',
    idField: 'animal',
    fields: [
      { key: 'animal', label: 'Животное', type: 'select', required: true, optionsEndpoint: 'animals', optionValue: 'id_animal', optionTitle: 'name' },
      { key: 'seller', label: 'Продавец', type: 'select', required: true, optionsEndpoint: 'organizations', optionValue: 'id_org', optionTitle: 'name_org' },
      { key: 'cost_purchase', label: 'Стоимость', type: 'number' },
      { key: 'purchase_date', label: 'Дата покупки', type: 'date' },
    ],
    columns: [{ key: 'animal', title: 'ID животного' }, { key: 'seller', title: 'ID продавца' }, { key: 'cost_purchase', title: 'Стоимость' }, { key: 'purchase_date', title: 'Дата' }],
    searchKeys: ['animal', 'seller', 'purchase_date'],
  },
  'animal-rentals': {
    key: 'animal-rentals', endpoint: 'animal-rentals', title: 'Аренда животных', singular: 'договор аренды',
    description: 'Учет входящей и исходящей аренды животных.',
    idField: 'id_rental',
    fields: [
      { key: 'animal', label: 'Животное', type: 'select', required: true, optionsEndpoint: 'animals', optionValue: 'id_animal', optionTitle: 'name' },
      { key: 'direction', label: 'Направление', type: 'select', required: true, options: choice(['IN', 'OUT']) },
      { key: 'partner', label: 'Организация-партнер', type: 'select', required: true, optionsEndpoint: 'organizations', optionValue: 'id_org', optionTitle: 'name_org' },
      { key: 'start_rental', label: 'Начало аренды', type: 'date', required: true },
      { key: 'end_rental', label: 'Окончание аренды', type: 'date', required: true },
      { key: 'cost_rental', label: 'Стоимость', type: 'number', required: true },
    ],
    columns: [{ key: 'id_rental', title: 'ID' }, { key: 'animal', title: 'ID животного' }, { key: 'direction', title: 'Направление' }, { key: 'partner', title: 'ID партнера' }, { key: 'start_rental', title: 'С' }, { key: 'end_rental', title: 'По' }, { key: 'cost_rental', title: 'Стоимость' }],
    searchKeys: ['animal', 'direction', 'partner', 'start_rental'],
  },
}

export const directories = {
  agents: {
    title: 'Страховые агенты',
    endpoint: '/api/agents/',
    directorOnly: true,
    fields: [
      { key: 'full_name', title: 'ФИО' },
      { key: 'passport', title: 'Паспорт' },
      { key: 'phone', title: 'Телефон' },
      { key: 'email', title: 'Email', type: 'email' },
    ],
  },
  organizations: {
    title: 'Организации',
    endpoint: '/api/organizations/',
    fields: [
      { key: 'code', title: 'Код' },
      { key: 'full_name', title: 'Полное наименование' },
      { key: 'short_name', title: 'Краткое наименование' },
      { key: 'address', title: 'Адрес' },
      { key: 'bank_number', title: 'Банковский счёт' },
      { key: 'specialization', title: 'Специализация' },
    ],
  },

  persons: {
    title: 'Физические лица',
    endpoint: '/api/persons/',
    fields: [
      { key: 'full_name', title: 'ФИО' },
      { key: 'age', title: 'Возраст', type: 'number' },
    ],
  },

  'risk-categories': {
    title: 'Категории риска',
    endpoint: '/api/risk-categories/',
    fields: [
      { key: 'name', title: 'Наименование' },
    ],
  },
}

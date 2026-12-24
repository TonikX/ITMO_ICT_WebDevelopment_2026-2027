import type { Author, Employee } from '@/types/api'

export const EMPLOYEE_ROLES = { manager: 'Менеджер', editor: 'Редактор' }
export const CONTRACT_STATUSES = { draft: 'Черновик', signed: 'Подписан', cancelled: 'Отменён' }
export const ORDER_STATUSES = {
  new: 'Новый',
  paid: 'Оплачен',
  completed: 'Выполнен',
  cancelled: 'Отменён',
}
export const TRANSACTION_TYPES = { income: 'Приход', expense: 'Расход' }
export const YES_NO = { true: 'Да', false: 'Нет' }
export const EMPTY = '—'

const RUBLES = new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' })
const MONTH = new Intl.DateTimeFormat('ru-RU', { month: 'long', timeZone: 'UTC' })

export function money(value: string): string {
  return RUBLES.format(Number(value))
}
export function date(value: string | null): string {
  return value ? value.split('-').reverse().join('.') : EMPTY
}
export function monthName(month: number): string {
  const name = MONTH.format(new Date(Date.UTC(2024, month - 1, 1)))
  return name.charAt(0).toUpperCase() + name.slice(1)
}
export function personName(person: Pick<Author, 'first_name' | 'last_name'>): string {
  return person.last_name + ' ' + person.first_name
}
export function employeeName(person: Employee): string {
  return personName(person) + ' (' + EMPLOYEE_ROLES[person.role] + ')'
}
export function optionLabel(
  options: { title: string; value: string }[],
  id: string | null,
): string {
  return options.find((option) => option.value === id)?.title ?? EMPTY
}
export function choices(labels: Record<string, string>): { title: string; value: string }[] {
  return Object.entries(labels).map(([value, title]) => ({ title, value }))
}

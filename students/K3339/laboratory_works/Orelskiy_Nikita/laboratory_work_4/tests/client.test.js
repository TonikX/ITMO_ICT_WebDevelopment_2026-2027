import { describe, expect, it, vi, beforeEach } from 'vitest'
import { api, errorText, currentUser, logout, read, user } from '../src/api.js'
import { selectedFields, dateTime, duration, inputTime, moscowTime, outcome } from '../src/format.js'

describe('Время восхождений', () => {
  it('показывает план по Москве, в том числе при смене даты', () => {
    const utc = '2026-07-12T22:15:00Z'
    expect(inputTime(utc)).toBe('2026-07-13T01:15')
    expect(dateTime(utc)).toContain('13.07.2026')
    expect(new Date(moscowTime(inputTime(utc))).getTime()).toBe(Date.parse(utc))
  })

  it('различает нулевую и неизвестную длительность', () => {
    expect(duration(0)).toBe('0 мин')
    expect(duration(null)).toBe('Нет данных')
    expect(duration(1531)).toBe('1 дн. 1 ч 31 мин')
  })

  it('различает неудачную попытку и отсутствие результата', () => {
    expect(outcome(false)).toBe('Вершина не достигнута')
    expect(outcome(null)).toBe('Нет результата')
    expect(outcome(true)).toBe('Вершина достигнута')
  })
})

describe('Формы', () => {
  it('передает только редактируемые поля', () => {
    const card = { id: 8, full_name: 'Петр Иванов', username: 'petya', club: 2 }
    expect(selectedFields(card, ['club', 'user'])).toEqual({ club: 2, user: null })
  })

  it('выводит отказ при попытке удалить связанную запись', () => {
    const response = { status: 409, data: { detail: 'Нельзя удалить запись.' } }
    expect(errorText({ response })).toBe('Нельзя удалить запись.')
  })

  it('выделяет поле с ошибкой и не показывает тело ошибки сервера', () => {
    expect(errorText({ response: { status: 400, data: { email: ['Некорректный адрес.'] } } })).toContain('Почта')
    expect(errorText({ response: { status: 500, data: 'traceback' } })).not.toContain('traceback')
  })
})

describe('Сеанс', () => {
  beforeEach(() => {
    user.value = null
    vi.stubGlobal('sessionStorage', { getItem: vi.fn(), removeItem: vi.fn() })
  })

  it('не передает авторизацию гостя', async () => {
    api.defaults.adapter = async config => ({ data: config.headers.Authorization })
    expect(await read('auth/users/')).toBeUndefined()
  })

  it('добавляет токен из вкладки и обновляет профиль', async () => {
    sessionStorage.getItem.mockReturnValue('example')
    api.defaults.adapter = async config => {
      expect(config.headers.Authorization).toBe('Token example')
      expect(config.url).toBe('auth/users/me/')
      return { data: { username: 'anna', is_staff: false } }
    }
    await currentUser()
    expect(user.value.username).toBe('anna')
  })

  it('завершает сеанс после ответа 401', async () => {
    user.value = { username: 'anna' }
    sessionStorage.getItem.mockReturnValue('example')
    api.defaults.adapter = async () => Promise.reject({ response: { status: 401 } })
    await expect(currentUser()).rejects.toMatchObject({ response: { status: 401 } })
    expect(user.value).toBeNull()
    expect(sessionStorage.removeItem).toHaveBeenCalledWith('clubToken')
  })

  it('закрывает сеанс на устройстве даже при потере связи', async () => {
    user.value = { username: 'anna' }
    api.defaults.adapter = async () => Promise.reject(new Error('offline'))
    await logout()
    expect(user.value).toBeNull()
    expect(sessionStorage.removeItem).toHaveBeenCalledWith('clubToken')
  })
})

it('показывает вложенную ошибку результата участника', () => {
  const data = { participants: [{}, { incident_description: ['Добавьте описание.'] }] }
  expect(errorText({ response: { status: 400, data } })).toBe('Участники. Подробности. Добавьте описание.')
})

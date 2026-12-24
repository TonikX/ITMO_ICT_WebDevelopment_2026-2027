import { afterEach, expect, test, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { api } from './api'
import WarriorForm from './components/WarriorForm.vue'
import Warriors from './views/Warriors.vue'

afterEach(() => vi.restoreAllMocks())

test('после POST форма очищается, повторный GET заполняет список', async () => {
  const warrior = { id: 1, name: 'Анна', race: 's', level: 0 }
  const get = vi.spyOn(api, 'get')
    .mockResolvedValueOnce({ data: { count: 0, results: [] } })
    .mockResolvedValueOnce({ data: { count: 1, results: [warrior] } })
  const post = vi.spyOn(api, 'post').mockResolvedValue({ status: 201 })
  const wrapper = mount(Warriors)
  await flushPromises()
  expect(wrapper.text()).toContain('Список пока пуст')
  await wrapper.get('input').setValue(' Анна ')
  await wrapper.get('select').setValue('s')
  await wrapper.get('form').trigger('submit')
  await flushPromises()
  expect(post).toHaveBeenCalledWith('/warrior/create1', { name: 'Анна', race: 's' })
  expect(get).toHaveBeenCalledTimes(2)
  expect(wrapper.get('tbody').text()).toContain('Анна')
  expect(wrapper.get('input').element.value).toBe('')
})

test('ошибка 400 сохраняет поля и не создает событие', async () => {
  vi.spyOn(api, 'post').mockRejectedValue({ response: { status: 400, data: { name: ['Ошибка ввода'] } } })
  const wrapper = mount(WarriorForm)
  await wrapper.get('input').setValue('Иван')
  await wrapper.get('select').setValue('d')
  await wrapper.get('form').trigger('submit')
  await flushPromises()
  expect(wrapper.get('[role=alert]').text()).toContain('400')
  expect(wrapper.get('input').element.value).toBe('Иван')
  expect(wrapper.emitted('created')).toBeUndefined()
})

test('сбой обновления не очищает старый список', async () => {
  vi.spyOn(api, 'get')
    .mockResolvedValueOnce({ data: { count: 1, results: [{ id: 2, name: 'Олег', race: 't', level: 3 }] } })
    .mockRejectedValueOnce(new Error('offline'))
  const wrapper = mount(Warriors)
  await flushPromises()
  await wrapper.get('section button').trigger('click')
  await flushPromises()
  expect(wrapper.get('[role=alert]').exists()).toBe(true)
  expect(wrapper.get('tbody').text()).toContain('Олег')
})

test('в ответе example_2310 нет уровня, выводятся имя и раса', async () => {
  const warrior = { id: 2, name: 'Ирина', race: 'd' }
  vi.spyOn(api, 'get').mockResolvedValue({ data: { count: 1, results: [warrior] } })
  const wrapper = mount(Warriors)
  await flushPromises()
  expect(wrapper.findAll('th')).toHaveLength(2)
  expect(wrapper.find('tbody').text()).toContain('Ирина')
  expect(wrapper.find('tbody').text()).toContain('Разработчик')
})

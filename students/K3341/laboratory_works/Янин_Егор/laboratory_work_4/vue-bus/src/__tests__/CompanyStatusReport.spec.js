import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'

const { mockGet } = vi.hoisted(() => ({
  mockGet: vi.fn(),
}))

vi.mock('@/api', () => ({
  default: {
    get: mockGet,
  },
}))

import CompanyStatusReport from '@/components/reports/CompanyStatusReport.vue'

const stubs = {
  'v-alert': { template: '<div><slot /></div>' },
  'v-btn': { template: '<button><slot /></button>' },
  'v-card': { template: '<div><slot /></div>' },
  'v-card-subtitle': { template: '<div><slot /></div>' },
  'v-card-text': { template: '<div><slot /></div>' },
  'v-card-title': { template: '<div><slot /></div>' },
  'v-col': { template: '<div><slot /></div>' },
  'v-expansion-panel': {
    props: ['title'],
    template: '<div><h2>{{ title }}</h2><slot /></div>',
  },
  'v-expansion-panel-text': { template: '<div><slot /></div>' },
  'v-expansion-panels': { template: '<div><slot /></div>' },
  'v-list': { template: '<ul><slot /></ul>' },
  'v-list-item': {
    props: ['title', 'subtitle'],
    template: '<li>{{ title }} {{ subtitle }}</li>',
  },
  'v-progress-linear': true,
  'v-row': { template: '<div><slot /></div>' },
  'v-text-field': true,
}

describe('CompanyStatusReport', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockGet.mockImplementation((url) => {
      const responses = {
        '/api/schedules/': [
          { id: 1, work_date: '2026-12-17', driver: 10, route: 5, bus: 1 },
          { id: 2, work_date: '2026-12-17', driver: 11, route: 5, bus: 1 },
          { id: 3, work_date: '2026-12-17', driver: 11, route: 5, bus: 2 },
          { id: 4, work_date: '2026-12-17', driver: 12, route: 9, bus: 3 },
        ],
        '/api/bus-types/': [
          { id: 2, type_name: 'Городской', capacity: 50 },
          { id: 3, type_name: 'Экспресс', capacity: 40 },
          { id: 4, type_name: 'Микроавтобус', capacity: 20 },
        ],
        '/api/buses/all/': [
          { id: 1, registration_number: 'А111АА 77', bus_type: 2, is_active: true },
          { id: 2, registration_number: 'А222АА 77', bus_type: 2, is_active: true },
          { id: 3, registration_number: 'Е333ЕЕ 77', bus_type: 3, is_active: true },
        ],
        '/api/routes/all/': [
          {
            id: 5,
            route_number: '41',
            start_point: 'Север',
            end_point: 'Юг',
            movement_start: '06:00:00',
            movement_end: '23:00:00',
            interval_minutes: 10,
            duration_minutes: 45,
          },
          {
            id: 9,
            route_number: '12',
            start_point: 'А',
            end_point: 'Б',
            movement_start: '07:00:00',
            movement_end: '22:00:00',
            interval_minutes: 15,
            duration_minutes: 30,
          },
        ],
        '/api/drivers/all/': [
          {
            id: 10,
            name: 'Иван',
            surname: 'Иванов',
            birth_date: '1990-12-18',
            hire_date: '2010-12-18',
          },
          {
            id: 11,
            name: 'Петр',
            surname: 'Петров',
            birth_date: '1980-12-17',
            hire_date: '2020-12-17',
          },
          {
            id: 12,
            name: 'Анна',
            surname: 'Сидорова',
            birth_date: '2000-01-01',
            hire_date: '2022-01-01',
          },
        ],
      }
      return Promise.resolve({ data: responses[url] })
    })
  })

  it('groups unique buses and drivers from schedules for the selected date', async () => {
    const wrapper = mount(CompanyStatusReport, { global: { stubs } })
    await flushPromises()
    mockGet.mockClear()
    wrapper.vm.selectedDate = '2026-12-17'
    await wrapper.vm.loadReport()
    await flushPromises()

    expect(mockGet).toHaveBeenCalledWith('/api/schedules/', {
      params: { work_date: '2026-12-17' },
    })
    expect(wrapper.vm.summary).toEqual({
      busCount: 3,
      routeCount: 2,
      driverCount: 3,
      averageAge: expect.any(Number),
      averageExperience: expect.any(Number),
    })

    const cityBusType = wrapper.vm.busTypes.find((type) => type.id === 2)
    expect(cityBusType.busCount).toBe(2)
    expect(cityBusType.driverCount).toBe(2)
    expect(cityBusType.routes).toHaveLength(1)
    expect(cityBusType.routes[0].buses).toHaveLength(2)
    expect(cityBusType.routes[0].drivers).toHaveLength(2)
    expect(cityBusType.routes[0].averageAge).toBe(40.5)
    expect(cityBusType.routes[0].averageExperience).toBe(10.5)
    expect(wrapper.vm.busTypes.find((type) => type.id === 4).busCount).toBe(0)
    expect(wrapper.text()).toContain('А111АА 77')
    expect(wrapper.text()).toContain('Маршрут №41')
    expect(wrapper.text()).toContain('Водители (2)')
  })

  it('shows an explicit error when any required API request fails', async () => {
    mockGet.mockRejectedValue(new Error('Network unavailable'))
    const wrapper = mount(CompanyStatusReport, { global: { stubs } })
    await flushPromises()

    expect(wrapper.vm.errorMessage).toBe('Network unavailable')
    expect(wrapper.vm.reportDate).toBe('')
  })
})

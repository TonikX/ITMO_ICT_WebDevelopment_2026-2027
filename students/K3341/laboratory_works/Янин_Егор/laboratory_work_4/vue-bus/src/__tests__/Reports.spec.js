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

import DriversByClassReport from '@/components/reports/DriversByClassReport.vue'
import FleetByBusTypeReport from '@/components/reports/FleetByBusTypeReport.vue'
import RouteDriversReport from '@/components/reports/RouteDriversReport.vue'
import RouteMovementReport from '@/components/reports/RouteMovementReport.vue'

const stubs = {
  'v-alert': { template: '<div><slot /></div>' },
  'v-btn': { template: '<button><slot /></button>' },
  'v-card': { template: '<div><slot /></div>' },
  'v-card-text': { template: '<div><slot /></div>' },
  'v-card-title': { template: '<h2><slot /></h2>' },
  'v-col': { template: '<div><slot /></div>' },
  'v-expansion-panel': {
    props: ['title', 'text'],
    template: '<div><h3>{{ title }}</h3><div>{{ text }}</div><slot /></div>',
  },
  'v-expansion-panel-text': { template: '<div><slot /></div>' },
  'v-expansion-panels': { template: '<div><slot /></div>' },
  'v-progress-linear': true,
  'v-row': { template: '<div><slot /></div>' },
  'v-select': true,
  'v-table': { template: '<table><slot /></table>' },
  'v-text-field': true,
}

describe('Report components', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('loads and filters the route movement report through the API', async () => {
    mockGet.mockResolvedValue({
      data: [{
        id: 1,
        route_number: '12',
        movement_start: '06:00:00',
        movement_end: '23:00:00',
      }],
    })
    const wrapper = mount(RouteMovementReport, { global: { stubs } })
    await flushPromises()

    expect(mockGet).toHaveBeenNthCalledWith(1, '/api/reports/routes/', { params: {} })
    expect(wrapper.text()).toContain('12')

    wrapper.vm.routeNumber = '12'
    wrapper.vm.movementStartAfter = '07:00'
    await wrapper.vm.fetchReport()
    expect(mockGet).toHaveBeenNthCalledWith(2, '/api/reports/routes/', {
      params: { search: '12', movement_start_after: '07:00' },
    })
  })

  it('renders active driver counts by class', async () => {
    mockGet.mockResolvedValue({
      data: [{ id: 2, name: 'Первый класс', active_driver_count: 3 }],
    })
    const wrapper = mount(DriversByClassReport, { global: { stubs } })
    await flushPromises()

    expect(mockGet).toHaveBeenCalledWith('/api/reports/drivers/by-class/')
    expect(wrapper.text()).toContain('Первый класс')
    expect(wrapper.text()).toContain('3')
  })

  it('renders route, bus, and driver data grouped by bus type', async () => {
    mockGet.mockResolvedValue({
      data: [{
        id: 1,
        type_name: 'Городской',
        capacity: 50,
        routes: [{
          id: 7,
          route_number: '41',
          start_point: 'Север',
          end_point: 'Юг',
          movement_start: '06:00:00',
          movement_end: '23:00:00',
          interval_minutes: 10,
          duration_minutes: 45,
          buses: [{ id: 3, registration_number: 'А111АА 77' }],
          drivers: [{ id: 4, name: 'Иван', surname: 'Иванов', phone: '+79990000000' }],
        }],
      }],
    })
    const wrapper = mount(FleetByBusTypeReport, { global: { stubs } })
    await flushPromises()

    expect(mockGet).toHaveBeenCalledWith('/api/reports/buses/by-type/', { params: {} })
    expect(wrapper.text()).toContain('Городской')
    expect(wrapper.text()).toContain('А111АА 77')
    expect(wrapper.text()).toContain('Иванов Иван')
  })

  it('loads route schedules for the selected route', async () => {
    mockGet.mockImplementation((url) => Promise.resolve({
      data: url === '/api/routes/'
        ? [{ id: 8, route_number: '21' }]
        : {
          route: {
            id: 8,
            route_number: '21',
            start_point: 'А',
            end_point: 'Б',
            movement_start: '06:00:00',
            movement_end: '23:00:00',
            interval_minutes: 15,
            duration_minutes: 30,
          },
          drivers: [{
            id: 9,
            name: 'Сергей',
            surname: 'Сергеев',
            phone: '+79998887766',
            driver_class: { id: 2, name: 'II класс' },
            schedules: [{
              work_date: '2026-12-01',
              shift_start: '08:00:00',
              shift_end: '12:00:00',
              bus: {
                registration_number: 'К111АВ 77',
                bus_type: { type_name: 'Экспресс' },
              },
              note: '',
            }],
          }],
        },
    }))
    const wrapper = mount(RouteDriversReport, { global: { stubs } })
    await flushPromises()

    expect(mockGet).toHaveBeenCalledWith('/api/routes/')
    expect(mockGet).toHaveBeenCalledWith('/api/reports/routes/8/')
    expect(wrapper.text()).toContain('К111АВ 77')
    expect(wrapper.text()).toContain('2026-12-01')
  })
})

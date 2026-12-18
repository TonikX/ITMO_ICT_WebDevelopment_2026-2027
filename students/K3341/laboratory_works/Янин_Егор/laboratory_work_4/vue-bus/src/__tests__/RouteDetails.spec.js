import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'

const { mockDelete, mockGet } = vi.hoisted(() => ({
  mockDelete: vi.fn(),
  mockGet: vi.fn(),
}))

vi.mock('@/api', () => ({
  default: {
    delete: mockDelete,
    get: mockGet,
  },
}))

import RouteDetails from '../views/RouteDetails.vue'

const route = {
  id: 4,
  route_number: '12',
  start_point: 'Станция',
  end_point: 'Площадь',
  movement_start: '06:00:00',
  movement_end: '23:00:00',
  interval_minutes: 15,
  duration_minutes: 45,
}

describe('RouteDetails', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockGet.mockResolvedValue({ data: route })
    mockDelete.mockResolvedValue({ status: 204 })
  })

  it('deletes the route after confirmation and returns to the route list', async () => {
    vi.stubGlobal('confirm', vi.fn().mockReturnValue(true))
    const router = { replace: vi.fn() }
    const wrapper = mount(RouteDetails, {
      props: { id: '4' },
      global: {
        mocks: { $router: router },
        stubs: {
          'v-alert': true,
          'v-btn': true,
          'v-card': { template: '<div><slot /></div>' },
          'v-card-text': { template: '<div><slot /></div>' },
          'v-container': { template: '<div><slot /></div>' },
          'v-progress-linear': true,
        },
      },
    })
    await flushPromises()

    await wrapper.vm.deleteRoute()

    expect(mockDelete).toHaveBeenCalledWith('/api/routes/delete/4/')
    expect(router.replace).toHaveBeenCalledWith({ name: 'Routes' })
    vi.unstubAllGlobals()
  })
})

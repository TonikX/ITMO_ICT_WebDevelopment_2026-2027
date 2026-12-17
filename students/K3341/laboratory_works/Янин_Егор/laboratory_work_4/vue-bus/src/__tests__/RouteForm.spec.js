import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'

const { mockPatch, mockPost } = vi.hoisted(() => ({
  mockPatch: vi.fn(),
  mockPost: vi.fn(),
}))

vi.mock('@/api', () => ({
  default: {
    patch: mockPatch,
    post: mockPost,
  },
}))

import RouteForm from '../components/RouteForm.vue'

const existingRoute = {
  id: 4,
  route_number: '12',
  start_point: 'Станция',
  end_point: 'Площадь',
  movement_start: '06:00:00',
  movement_end: '23:00:00',
  interval_minutes: 15,
  duration_minutes: 45,
}

function mountRouteForm(route = null) {
  return mount(RouteForm, {
    props: { route },
    global: {
      stubs: [
        'v-alert',
        'v-btn',
        'v-col',
        'v-container',
        'v-form',
        'v-row',
        'v-text-field',
      ],
    },
  })
}

describe('RouteForm', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockPatch.mockResolvedValue({ data: existingRoute })
    mockPost.mockResolvedValue({ data: existingRoute })
  })

  it('creates a route with its schedule and travel duration', async () => {
    const wrapper = mountRouteForm()
    Object.assign(wrapper.vm.form, {
      route_number: ' 12 ',
      start_point: ' Станция ',
      end_point: ' Площадь ',
      movement_start: '06:00',
      movement_end: '23:00',
      interval_minutes: '15',
      duration_minutes: '45',
    })

    await wrapper.vm.submit()

    expect(mockPost).toHaveBeenCalledWith('/api/routes/', {
      route_number: '12',
      start_point: 'Станция',
      end_point: 'Площадь',
      movement_start: '06:00',
      movement_end: '23:00',
      interval_minutes: 15,
      duration_minutes: 45,
    })
    expect(wrapper.emitted('saved')).toBeTruthy()
  })

  it('edits an existing route and formats time values for the form', async () => {
    const wrapper = mountRouteForm(existingRoute)
    await flushPromises()
    expect(wrapper.vm.form.movement_start).toBe('06:00')
    wrapper.vm.form.route_number = '13'

    await wrapper.vm.submit()

    expect(mockPatch).toHaveBeenCalledWith('/api/routes/4/', expect.objectContaining({
      route_number: '13',
      interval_minutes: 15,
    }))
    expect(mockPost).not.toHaveBeenCalled()
  })
})

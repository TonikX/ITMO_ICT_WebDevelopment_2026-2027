import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import api from '@/api'
import HomeView from '@/views/HomeView.vue'

vi.mock('@/api', () => ({
  default: {
    get: vi.fn(),
  },
}))

describe('HomeView', () => {
  beforeEach(() => {
    api.get.mockReset()
  })

  it('shows counts from the active buses, drivers, and routes APIs', async () => {
    api.get
      .mockResolvedValueOnce({ data: [{ id: 1 }, { id: 2 }] })
      .mockResolvedValueOnce({ data: [{ id: 1 }] })
      .mockResolvedValueOnce({ data: [{ id: 1 }, { id: 2 }, { id: 3 }] })

    const wrapper = mount(HomeView)
    await flushPromises()

    expect(api.get).toHaveBeenNthCalledWith(1, '/api/buses/')
    expect(api.get).toHaveBeenNthCalledWith(2, '/api/drivers/')
    expect(api.get).toHaveBeenNthCalledWith(3, '/api/routes/')
    expect(wrapper.text()).toContain('2')
    expect(wrapper.text()).toContain('1')
    expect(wrapper.text()).toContain('3')
  })

  it('shows an error when the dashboard data cannot be loaded', async () => {
    api.get.mockRejectedValue(new Error('Network unavailable'))

    const wrapper = mount(HomeView)
    await flushPromises()

    expect(wrapper.text()).toContain('Network unavailable')
  })
})

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import api from '@/api'
import ProfileView from '@/views/ProfileView.vue'

vi.mock('@/api', () => ({
  default: {
    get: vi.fn(),
    patch: vi.fn(),
  },
}))

describe('ProfileView', () => {
  beforeEach(() => {
    api.get.mockReset()
    api.patch.mockReset()
  })

  it('loads and patches personal data through Djoser endpoints', async () => {
    api.get.mockResolvedValue({
      data: {
        id: 1,
        username: 'ivan',
        first_name: 'Иван',
        last_name: 'Иванов',
        email: 'ivan@example.com',
        phone: '+79990000000',
        role: 'dispatcher',
      },
    })
    api.patch.mockResolvedValue({
      data: {
        id: 1,
        username: 'ivan',
        first_name: 'Иван',
        last_name: 'Иванов',
        email: 'ivan@example.com',
        phone: '+79991111111',
        role: 'dispatcher',
      },
    })

    const wrapper = mount(ProfileView)
    await flushPromises()

    expect(api.get).toHaveBeenCalledWith('/auth/users/me/')

    await wrapper.vm.saveProfile()
    await flushPromises()

    expect(api.patch).toHaveBeenCalledWith('/auth/users/me/', {
      username: 'ivan',
      first_name: 'Иван',
      last_name: 'Иванов',
      email: 'ivan@example.com',
      phone: '+79990000000',
    })
    expect(wrapper.text()).toContain('Личные данные сохранены.')
  })
})

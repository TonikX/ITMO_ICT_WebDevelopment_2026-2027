import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'

const { mockGet, mockPatch, mockPost } = vi.hoisted(() => ({
  mockGet: vi.fn(),
  mockPatch: vi.fn(),
  mockPost: vi.fn(),
}))

vi.mock('@/api', () => ({
  default: {
    get: mockGet,
    patch: mockPatch,
    post: mockPost,
  },
}))

import DriverForm from '../components/DriverForm.vue'

const existingDriver = {
  id: 7,
  user: 12,
  routes: [],
  surname: 'Иванов',
  name: 'Иван',
  patronymic: 'Иванович',
  phone: '+79991234567',
  birth_date: '1980-01-02',
  passport_series: '1234',
  passport_number: '123456',
  passport_issued_by: 'ОВД',
  passport_issue_date: '2000-01-02',
  hire_date: '2020-01-02',
  salary: '50000.00',
  driver_class: 2,
}

function mountDriverForm(driver = null) {
  return mount(DriverForm, {
    props: { driver },
    global: {
      stubs: [
        'v-alert',
        'v-btn',
        'v-col',
        'v-container',
        'v-form',
        'v-row',
        'v-select',
        'v-text-field',
      ],
    },
  })
}

describe('DriverForm', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockGet.mockResolvedValue({ data: [{ id: 2, name: 'Второй класс' }] })
    mockPatch.mockResolvedValue({ data: existingDriver })
    mockPost.mockResolvedValue({ data: existingDriver })
  })

  it('creates a driver with account, passport, salary, and date fields', async () => {
    const wrapper = mountDriverForm()
    await flushPromises()
    Object.assign(wrapper.vm.form, {
      user: '12',
      surname: 'Иванов',
      name: 'Иван',
      patronymic: 'Иванович',
      phone: '+79991234567',
      birth_date: '1980-01-02',
      passport_series: '1234',
      passport_number: '123456',
      passport_issued_by: 'ОВД',
      passport_issue_date: '2000-01-02',
      hire_date: '2020-01-02',
      salary: '50000.00',
      driver_class: 2,
    })

    await wrapper.vm.submit()

    expect(mockPost).toHaveBeenCalledWith('/api/drivers/', expect.objectContaining({
      user: 12,
      passport_series: '1234',
      passport_number: '123456',
      passport_issued_by: 'ОВД',
      passport_issue_date: '2000-01-02',
      birth_date: '1980-01-02',
      hire_date: '2020-01-02',
      salary: '50000.00',
      driver_class: 2,
    }))
  })

  it('updates an existing driver without changing its account relation', async () => {
    const wrapper = mountDriverForm(existingDriver)
    await flushPromises()
    wrapper.vm.form.name = 'Петр'

    await wrapper.vm.submit()

    expect(mockPatch).toHaveBeenCalledWith('/api/drivers/7/', expect.objectContaining({
      name: 'Петр',
      driver_class: 2,
    }))
    expect(mockPatch.mock.calls[0][1]).not.toHaveProperty('user')
    expect(mockPost).not.toHaveBeenCalled()
  })
})

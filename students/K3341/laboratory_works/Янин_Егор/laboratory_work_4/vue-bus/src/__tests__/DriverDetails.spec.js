import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'

const { mockDelete, mockGet, mockPatch } = vi.hoisted(() => ({
  mockDelete: vi.fn(),
  mockGet: vi.fn(),
  mockPatch: vi.fn(),
}))

vi.mock('@/api', () => ({
  default: {
    delete: mockDelete,
    get: mockGet,
    patch: mockPatch,
  },
}))

import DriverDetails from '../views/DriverDetails.vue'
import DriverForm from '../components/DriverForm.vue'

const driver = {
  id: 7,
  user: 12,
  routes: [3],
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

function mountDriverDetails() {
  const router = { replace: vi.fn() }
  const wrapper = mount(DriverDetails, {
    props: { id: '7' },
    global: {
      mocks: { $router: router },
      stubs: {
        'v-alert': true,
        'v-btn': true,
        'v-card': { template: '<div><slot /></div>' },
        'v-card-text': { template: '<div><slot /></div>' },
        'v-col': { template: '<div><slot /></div>' },
        'v-container': { template: '<div><slot /></div>' },
        'v-form': { template: '<form><slot /></form>' },
        'v-progress-linear': true,
        'v-row': { template: '<div><slot /></div>' },
        'v-select': true,
        'v-text-field': true,
      },
    },
  })

  return { router, wrapper }
}

describe('DriverDetails', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockGet.mockImplementation((url) => Promise.resolve({
      data: url.endsWith('/driver-classes/')
        ? [{ id: 2, name: 'Второй класс' }]
        : driver,
    }))
    mockPatch.mockResolvedValue({ data: driver })
    mockDelete.mockResolvedValue({ status: 204 })
  })

  it('loads the driver into the shared edit form', async () => {
    const { wrapper } = mountDriverDetails()
    await flushPromises()
    await wrapper.vm.$nextTick()

    const form = wrapper.findComponent(DriverForm)
    expect(form.props('driver')).toEqual(driver)
    expect(form.vm.form.driver_class).toBe(2)

    form.vm.form.name = 'Петр'
    await form.vm.submit()

    expect(mockPatch).toHaveBeenCalledWith('/api/drivers/7/', expect.objectContaining({
      name: 'Петр',
      driver_class: 2,
    }))
    expect(form.vm.successMessage).toBe('Данные водителя сохранены.')
  })

  it('deletes only after the confirmation is accepted', async () => {
    const confirm = vi.fn()
      .mockReturnValueOnce(false)
      .mockReturnValueOnce(true)
    vi.stubGlobal('confirm', confirm)
    const { router, wrapper } = mountDriverDetails()
    await flushPromises()

    await wrapper.vm.deleteDriver()
    expect(mockDelete).not.toHaveBeenCalled()

    await wrapper.vm.deleteDriver()
    expect(confirm).toHaveBeenCalled()
    expect(mockDelete).toHaveBeenCalledWith('/api/drivers/7/delete/')
    expect(router.replace).toHaveBeenCalledWith({ name: 'DriverManagment' })
    vi.unstubAllGlobals()
  })
})

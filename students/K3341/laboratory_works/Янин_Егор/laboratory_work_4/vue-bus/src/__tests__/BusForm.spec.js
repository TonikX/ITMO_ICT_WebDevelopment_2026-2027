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

import BusForm from '../components/BusForm.vue'

const existingBus = {
  id: 8,
  registration_number: 'А123ВС 77',
  bus_type: 3,
}

function mountBusForm(bus = null) {
  return mount(BusForm, {
    props: { bus },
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

describe('BusForm', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockGet.mockResolvedValue({
      data: [{ id: 3, type_name: 'Городской', capacity: 40 }],
    })
    mockPatch.mockResolvedValue({ data: existingBus })
    mockPost.mockResolvedValue({ data: existingBus })
  })

  it('creates a bus with its registration number and selected bus type', async () => {
    const wrapper = mountBusForm()
    await flushPromises()
    Object.assign(wrapper.vm.form, {
      registration_number: ' А123ВС 77 ',
      bus_type: '3',
    })

    await wrapper.vm.submit()

    expect(mockPost).toHaveBeenCalledWith('/api/buses/', {
      registration_number: 'А123ВС 77',
      bus_type: 3,
    })
    expect(wrapper.emitted('saved')).toBeTruthy()
  })

  it('updates an existing bus using its ID', async () => {
    const wrapper = mountBusForm(existingBus)
    await flushPromises()
    wrapper.vm.form.registration_number = 'В456ОР 78'

    await wrapper.vm.submit()

    expect(mockPatch).toHaveBeenCalledWith('/api/buses/8/', {
      registration_number: 'В456ОР 78',
      bus_type: 3,
    })
    expect(mockPost).not.toHaveBeenCalled()
  })
})

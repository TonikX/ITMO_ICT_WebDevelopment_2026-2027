import { beforeEach, describe, expect, it, vi } from 'vitest'
import { mount } from '@vue/test-utils'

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

import ScheduleForm from '../components/ScheduleForm.vue'

const existingSchedule = {
  id: 12,
  driver: 1,
  bus: 2,
  route: 3,
  work_date: '2026-12-17',
  shift_start: '08:00:00',
  shift_end: '16:00:00',
  note: '',
}

function mountForm(options = {}) {
  return mount(ScheduleForm, {
    props: {
      date: '2026-12-17',
      schedules: [],
      ...options,
    },
    global: {
      stubs: [
        'v-alert',
        'v-btn',
        'v-card',
        'v-card-actions',
        'v-card-text',
        'v-card-title',
        'v-col',
        'v-form',
        'v-row',
        'v-select',
        'v-spacer',
        'v-text-field',
        'v-textarea',
      ],
    },
  })
}

describe('ScheduleForm', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockPatch.mockResolvedValue({ data: existingSchedule })
    mockPost.mockResolvedValue({ data: existingSchedule })
  })

  it('creates a schedule with numeric resource ids', async () => {
    const wrapper = mountForm()
    Object.assign(wrapper.vm.form, {
      driver: '1',
      bus: '2',
      route: '3',
      shift_start: '08:00',
      shift_end: '16:00',
      note: '  Утренняя смена  ',
    })

    await wrapper.vm.submit()

    expect(mockPost).toHaveBeenCalledWith('/api/schedules/', {
      driver: 1,
      bus: 2,
      route: 3,
      work_date: '2026-12-17',
      shift_start: '08:00',
      shift_end: '16:00',
      note: 'Утренняя смена',
    })
    expect(wrapper.emitted('saved')).toBeTruthy()
  })

  it('blocks overlapping shifts that reuse either the driver or bus', async () => {
    const wrapper = mountForm({
      schedule: { ...existingSchedule, id: 13 },
      schedules: [existingSchedule],
    })
    wrapper.vm.form.shift_start = '15:30'
    wrapper.vm.form.shift_end = '18:00'

    expect(wrapper.vm.conflictMessage).toContain('водитель')
    await wrapper.vm.submit()
    expect(mockPatch).not.toHaveBeenCalled()
  })

  it('updates the assignment when replacing a driver or bus', async () => {
    const wrapper = mountForm({
      schedule: existingSchedule,
      action: 'bus',
    })
    wrapper.vm.form.bus = '9'

    await wrapper.vm.submit()

    expect(mockPatch).toHaveBeenCalledWith('/api/schedules/12/', expect.objectContaining({
      driver: 1,
      bus: 9,
      route: 3,
    }))
    expect(mockPost).not.toHaveBeenCalled()
  })
})

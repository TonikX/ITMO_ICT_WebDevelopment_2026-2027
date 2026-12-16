import { nextTick } from 'vue'
import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import DriverList from '../components/DriverList.vue'

describe('DriverList', () => {
  it('filters drivers by case-insensitive name and driver class', async () => {
    const wrapper = mount(DriverList, {
      props: {
        drivers: [
          { id: 1, name: 'Иван', surname: 'Иванов', patronymic: '', phone: '111', driver_class: 1 },
          { id: 2, name: 'Иван', surname: 'Петров', patronymic: '', phone: '222', driver_class: 2 },
          { id: 3, name: 'Петр', surname: 'Сидоров', patronymic: '', phone: '333', driver_class: 2 },
        ],
        driverClasses: [
          { id: 1, name: 'Первый' },
          { id: 2, name: 'Второй' },
        ],
      },
      global: {
        stubs: {
          'v-col': { template: '<div><slot /></div>' },
          'v-container': { template: '<div><slot /></div>' },
          'v-list': { template: '<div><slot /></div>' },
          'v-list-item': {
            props: ['title'],
            template: '<div class="driver">{{ title }}</div>',
          },
          'v-row': { template: '<div><slot /></div>' },
          'v-select': true,
          'v-text-field': true,
        },
      },
    })

    wrapper.vm.nameFilter = 'иван'
    wrapper.vm.classFilter = 2
    await nextTick()

    expect(wrapper.findAll('.driver').map((item) => item.text())).toEqual([
      'Петров Иван',
    ])
  })
})

import { nextTick } from 'vue'
import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import RouteList from '../components/RouteList.vue'

describe('RouteList', () => {
  it('filters routes by number and either endpoint without case sensitivity', async () => {
    const wrapper = mount(RouteList, {
      props: {
        routes: [
          { id: 1, route_number: '12', start_point: 'Станция', end_point: 'Площадь' },
          { id: 2, route_number: '24', start_point: 'Аэропорт', end_point: 'Вокзал' },
          { id: 3, route_number: '31', start_point: 'Парк', end_point: 'Станция' },
        ],
      },
      global: {
        stubs: {
          'v-alert': { template: '<div><slot /></div>' },
          'v-container': { template: '<div><slot /></div>' },
          'v-list': { template: '<div><slot /></div>' },
          'v-list-item': {
            props: ['title'],
            template: '<div class="route">{{ title }}</div>',
          },
          'v-text-field': true,
        },
      },
    })

    wrapper.vm.search = 'СТАНЦИЯ'
    await nextTick()

    expect(wrapper.findAll('.route').map((item) => item.text())).toEqual([
      'Маршрут №12',
      'Маршрут №31',
    ])
  })
})

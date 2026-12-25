<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, Plus } from '@lucide/vue'
import { byId, data, date, money, sessionDate } from './api'
import Actions from './Actions.vue'
import EditDialog from './EditDialog.vue'
import LotForm from './LotForm.vue'
import ItemFields from './ItemFields.vue'

const route = useRoute()
const router = useRouter()
const lot = computed(() => byId('lots', Number(route.params.id)))
const back = computed(() => lot.value ? '/trades?session=' + lot.value.trade_session : '/trades')
const editing = ref(false)
const itemForm = ref(null)
const items = computed(() => lot.value.items.map(item => {
  const product = byId('products', item.product)
  return { ...item, product, manufacturer: byId('manufacturers', product.manufacturer) }
}))
</script>

<template>
  <RouterLink class="link inline back" :to="back"><ArrowLeft :size="17" />К торгам</RouterLink>
  <p v-if="!lot">Партия не найдена.</p>
  <template v-else>
    <div class="row heading">
      <h1>Партия {{ lot.lot_number }}</h1>
      <Actions resource="lots" :id="lot.id" :name="'партию ' + lot.lot_number"
        @edit="editing = true" @deleted="router.replace('/trades')" />
    </div>
    <dl class="panel facts">
      <div><dt>Торги (МСК)</dt><dd>{{ sessionDate(byId('trade-sessions', lot.trade_session).started_at) }}</dd></div>
      <div><dt>Брокер</dt><dd>{{ byId('brokers', lot.broker).full_name }}</dd></div>
      <div><dt>Оплата</dt><dd>{{ lot.is_prepaid ? 'Предоплата' : 'При отгрузке' }}</dd></div>
      <div><dt>Выставлена</dt><dd>{{ date(lot.offered_on) }}</dd></div>
      <div><dt>Договор</dt><dd>{{ date(lot.contract_signed_on) }}</dd></div>
      <div><dt>Отгрузка</dt><dd>{{ date(lot.shipped_on) }}</dd></div>
    </dl>
    <div class="sheet">
      <div class="row pad">
        <h2>Состав партии</h2>
        <v-btn v-if="items.length < data.products.length" @click="itemForm = { lot: lot.id, product: '' }">
          <Plus />Добавить товар
        </v-btn>
      </div>
      <table>
        <thead><tr><th>Код</th><th>Товар</th><th>Производитель</th><th class="num">Количество</th>
          <th class="num">Цена за ед.</th><th></th></tr></thead>
        <tbody>
          <tr v-for="item in items" :key="item.id">
            <td>{{ item.product.product_code }}</td><td>{{ item.product.product_name }}</td>
            <td>{{ item.manufacturer.manufacturer_name }}</td>
            <td class="num">{{ Number(item.quantity).toLocaleString('ru-RU') }} {{ item.product.unit_of_measure }}</td>
            <td class="num">{{ money(item.unit_price) }}</td>
            <td><Actions resource="lot-items" :id="item.id" :name="item.product.product_name"
              @edit="itemForm = { id: item.id, product: item.product.id, quantity: item.quantity, unit_price: item.unit_price }" /></td>
          </tr>
        </tbody>
        <tfoot><tr><td colspan="4">Итого</td><td class="num">{{ money(lot.total) }}</td><td></td></tr></tfoot>
      </table>
    </div>
    <LotForm v-if="editing" :lot="lot" @close="editing = false" />
    <EditDialog v-if="itemForm" title="Позиция партии" resource="lot-items" :record="itemForm" wide
      @close="itemForm = null">
      <ItemFields :item="itemForm" :used="lot.items.map(row => row.product)" />
    </EditDialog>
  </template>
</template>

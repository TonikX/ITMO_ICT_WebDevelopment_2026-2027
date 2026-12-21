<script setup>
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import { Plus } from '@lucide/vue'
import { data, byId, date, money } from './api'
import Actions from './Actions.vue'
import EditDialog from './EditDialog.vue'

const products = useRoute().path === '/products'
const child = products ? 'products' : 'brokers'
const parent = products ? 'manufacturers' : 'offices'
const nameKey = products ? 'manufacturer_name' : 'office_name'
const relation = products ? 'manufacturer' : 'office'
const groupName = products ? 'Производитель' : 'Контора'
const groupsTitle = products ? 'Производители' : 'Конторы'
const title = products ? 'Товары' : 'Брокеры'
const selected = ref(null)
const groups = ref(false)
const form = ref(null)
const rows = computed(() => data[child].filter(row => !selected.value || row[relation] === selected.value))

function edit(row) {
  if (groups.value) {
    form.value = { id: row?.id, [nameKey]: row?.[nameKey] || '' }
  } else {
    form.value = row ? { ...row } : { [relation]: selected.value || '' }
  }
}
</script>

<template>
  <div class="row heading">
    <h1>{{ products ? 'Товары и производители' : 'Конторы и брокеры' }}</h1>
    <v-btn :disabled="!groups && !data[parent].length" @click="edit()">
      <Plus />{{ groups ? (products ? 'Добавить производителя' : 'Добавить контору')
        : (products ? 'Добавить товар' : 'Добавить брокера') }}
    </v-btn>
  </div>
  <div class="row toolbar">
    <div class="tabs">
      <button :class="{ chosen: !groups }" @click="groups = false">{{ title }}</button>
      <button :class="{ chosen: groups }" @click="groups = true">{{ groupsTitle }}</button>
    </div>
    <select v-if="!groups" :aria-label="groupName" v-model="selected">
      <option :value="null">{{ products ? 'Все производители' : 'Все конторы' }}</option>
      <option v-for="group in data[parent]" :key="group.id" :value="group.id">{{ group[nameKey] }}</option>
    </select>
  </div>
  <div class="sheet">
    <p v-if="!data[parent].length" class="empty">
      {{ products ? 'Сначала добавьте производителя.' : 'Сначала добавьте контору.' }}
      <button class="link" @click="groups = true; edit()">Добавить</button>
    </p>
    <table v-else-if="groups">
      <thead><tr><th>{{ groupName }}</th><th>{{ title }}</th><th></th></tr></thead>
      <tbody>
        <tr v-for="group in data[parent]" :key="group.id">
          <td><button class="link" @click="selected = group.id; groups = false">{{ group[nameKey] }}</button></td>
          <td>{{ data[child].filter(item => item[relation] === group.id).length }}</td>
          <td><Actions :resource="parent" :id="group.id" :name="group[nameKey]"
            @edit="edit(group)" @deleted="selected = null" /></td>
        </tr>
      </tbody>
    </table>
    <p v-else-if="!rows.length" class="empty">В этом списке пока нет записей.</p>
    <table v-else>
      <thead>
        <tr v-if="products">
          <th>Код</th><th>Товар</th><th>Производитель</th><th>Дата выпуска</th>
          <th>Срок хранения, дн.</th><th>Ед. изм.</th><th></th>
        </tr>
        <tr v-else><th>ФИО брокера</th><th>Контора</th><th>Ежемесячный взнос</th><th></th></tr>
      </thead>
      <tbody>
        <tr v-for="row in rows" :key="row.id">
          <template v-if="products">
            <td>{{ row.product_code }}</td><td>{{ row.product_name }}</td>
            <td>{{ byId(parent, row.manufacturer)?.manufacturer_name }}</td>
            <td>{{ date(row.produced_on) }}</td><td>{{ row.shelf_life_days }}</td><td>{{ row.unit_of_measure }}</td>
          </template>
          <template v-else>
            <td>{{ row.full_name }}</td><td>{{ byId(parent, row.office)?.office_name }}</td>
            <td>{{ money(row.monthly_office_fee) }}</td>
          </template>
          <td><Actions :resource="child" :id="row.id" :name="row.product_code || row.full_name" @edit="edit(row)" /></td>
        </tr>
      </tbody>
    </table>
  </div>

  <EditDialog v-if="form" :title="groups ? groupName : (products ? 'Товар' : 'Брокер')"
    :resource="groups ? parent : child" :record="form" @close="form = null"
    @saved="selected = groups || !selected ? null : $event[relation]">
    <label v-if="groups">Название<input required maxlength="150" v-model.trim="form[nameKey]"></label>
    <template v-else>
      <label>{{ groupName }}
        <select required v-model="form[relation]">
          <option value="" disabled>Выберите из списка</option>
          <option v-for="group in data[parent]" :key="group.id" :value="group.id">{{ group[nameKey] }}</option>
        </select>
      </label>
      <template v-if="products">
        <label>Код товара<input v-model.trim="form.product_code" required maxlength="50"></label>
        <label>Название товара<input v-model.trim="form.product_name" required maxlength="150"></label>
        <label>Дата выпуска<input v-model="form.produced_on" type="date" required></label>
        <div class="columns">
          <label>Срок хранения, дн.<input v-model="form.shelf_life_days" type="number" min="0" required></label>
          <label>Единица измерения<input v-model.trim="form.unit_of_measure" required maxlength="20"></label>
        </div>
      </template>
      <template v-else>
        <label>ФИО брокера<input v-model.trim="form.full_name" required maxlength="200"></label>
        <label>Ежемесячный взнос, ₽<input v-model="form.monthly_office_fee" type="number" min="0" step="0.01" required></label>
      </template>
    </template>
  </EditDialog>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Plus, CalendarDays, ChevronRight } from '@lucide/vue'
import { data, byId, sessionDate, date, money } from './api'
import Actions from './Actions.vue'
import EditDialog from './EditDialog.vue'
import LotForm from './LotForm.vue'

const route = useRoute()
const router = useRouter()
const sessions = computed(() => data['trade-sessions'])
const selected = computed(() => byId('trade-sessions', Number(route.query.session)) || sessions.value[0])
const lots = computed(() => data.lots.filter(lot => lot.trade_session === selected.value?.id))
const sessionForm = ref(null)
const newLot = ref(false)

function select(id) {
  router.replace({ path: '/trades', query: id ? { session: id } : {} })
}

function edit(session) {
  sessionForm.value = session
    ? { id: session.id, started_at: session.started_at.slice(0, 16) }
    : { started_at: '' }
}
</script>

<template>
  <div class="row heading">
    <h1>Торги</h1>
    <v-btn @click="edit()"><Plus />Добавить торги</v-btn>
  </div>
  <div v-if="!sessions.length" class="panel empty">
    <CalendarDays :size="36" /><h2>Торгов пока нет</h2>
    <p>Добавьте дату и время начала торгов, чтобы выставить первую партию.</p>
  </div>
  <div v-else class="workspace">
    <aside>
      <h3>Дата торгов · МСК</h3>
      <button v-for="session in sessions" :key="session.id"
        :class="{ chosen: selected.id === session.id }" @click="select(session.id)">
        {{ sessionDate(session.started_at) }}<ChevronRight :size="16" />
      </button>
    </aside>
    <section class="sheet">
      <div class="row pad">
        <div class="inline">
          <h2>{{ sessionDate(selected.started_at) }}</h2>
          <Actions resource="trade-sessions" :id="selected.id" :name="'торги ' + sessionDate(selected.started_at)"
            @edit="edit(selected)" @deleted="select(null)" />
        </div>
        <v-btn v-if="data.brokers.length && data.products.length" @click="newLot = true">
          <Plus />Новая партия
        </v-btn>
      </div>
      <p v-if="!data.brokers.length || !data.products.length" class="pad">
        Для создания партии добавьте
        <RouterLink class="link" to="/brokers">брокера</RouterLink> и
        <RouterLink class="link" to="/products">товар</RouterLink>.
      </p>
      <p v-else-if="!lots.length" class="empty">На эти торги пока не выставили ни одной партии.</p>
      <table v-else>
        <thead>
          <tr><th>Партия</th><th>Брокер</th><th>Выставлена</th><th>Статус</th><th class="num">Стоимость</th></tr>
        </thead>
        <tbody>
          <tr v-for="lot in lots" :key="lot.id">
            <td><RouterLink class="link" :to="'/lots/' + lot.id">{{ lot.lot_number }}</RouterLink></td>
            <td>{{ byId('brokers', lot.broker)?.full_name }}</td>
            <td>{{ date(lot.offered_on) }}</td>
            <td><span class="status" :class="{ shipped: lot.shipped_on, signed: lot.contract_signed_on && !lot.shipped_on }">
              {{ lot.shipped_on ? 'Отгружена' : lot.contract_signed_on ? 'Договор заключён' : 'На торгах' }}
            </span></td>
            <td class="num">{{ money(lot.total) }}</td>
          </tr>
        </tbody>
      </table>
    </section>
  </div>
  <EditDialog v-if="sessionForm" title="Торги" resource="trade-sessions" :record="sessionForm"
    @saved="select($event.id)" @close="sessionForm = null">
    <label>Дата и время начала (МСК)<input v-model="sessionForm.started_at" type="datetime-local" required></label>
  </EditDialog>
  <LotForm v-if="newLot" :session="selected.id" @close="newLot = false" />
</template>

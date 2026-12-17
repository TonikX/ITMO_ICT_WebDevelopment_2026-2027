<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { db, money, available, value, find } from '../api'
import { columns } from '../schema'
import Editor from '../components/Editor.vue'
import Grid from '../components/Grid.vue'

const router = useRouter()
const action = ref(null)
const deals = computed(() => [...db.deals].sort((a,b)=>b.signed_on.localeCompare(a.signed_on) || b.id-a.id).slice(0,5))
const turnover = computed(() => db.deals.reduce((sum,d)=>sum+Number(d.total_amount),0))
const lots = computed(available)

function openDeal(row) {
  action.value = null
  router.push('/deals?id='+row.id)
}
</script>
<template>
  <div class="heading">
    <h1>Обзор биржи</h1>
    <v-btn class="primary" @click="action={name:'deals'}">Заключить сделку</v-btn>
  </div>
  <p class="summary">Заключено сделок: <b>{{ db.deals.length }}</b> на сумму <b>{{ money(turnover) }}</b>. Свободных партий: <b>{{ lots.length }}</b>.</p>
  <section class="offers">
    <div class="row"><h2>Партии в продаже</h2><router-link class="push" to="/lots">Все партии</router-link></div>
    <div class="scroll">
      <table>
        <thead><tr><th>Партия</th><th>Сессия</th><th>Условия оплаты</th><th>Сумма</th><th>Действие</th></tr></thead>
        <tbody>
          <tr v-for="lot in lots" :key="lot.id">
            <td><router-link :to="'/lots?id='+lot.id">{{ lot.lot_number }}</router-link></td>
            <td><router-link :to="'/sessions?id='+lot.session">{{ find('sessions',lot.session).session_number }}</router-link></td>
            <td>{{ lot.prepayment ? 'Предоплата' : 'При отгрузке' }}</td>
            <td>{{ money(value(lot.id)) }}</td>
            <td><button @click="action={name:'deals',data:{lot:lot.id}}">Заключить сделку</button></td>
          </tr>
        </tbody>
      </table>
      <p v-if="!lots.length" class="empty">Нет свободных партий с товарами</p>
    </div>
  </section>
  <section class="latest">
    <div class="row"><h2>Последние сделки</h2><router-link class="push" to="/deals">Все сделки</router-link></div>
    <Grid :cols="columns.deals" :rows="deals" clickable @select="openDeal"/>
  </section>
  <Editor :action="action" @close="action=null" @saved="openDeal"/>
</template>

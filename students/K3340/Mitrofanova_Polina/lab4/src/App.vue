<script setup>
import {ref} from 'vue'
import {api, token, session} from './api'
import Account from './Account.vue'
const links = {books:'Книги', readers:'Читатели', rooms:'Залы', loans:'Выдачи', reports:'Отчёты', account:'Профиль'}
const warning = ref('')
async function logout() {
  try { await api('auth/token/logout/', 'POST') }
  catch { warning.value = 'Сеанс закрыт локально. Сервер не подтвердил отзыв токена.' }
  finally { session(null) }
}
</script>
<template>
  <header><nav class="container d-flex align-items-center flex-wrap gap-3 py-3">
    <strong class="me-auto fs-4">▥ &nbsp;Фонд</strong>
    <template v-if="token">
      <RouterLink v-for="(label,key) in links" :key="key" :to="'/'+key">{{ label }}</RouterLink>
      <button class="btn btn-outline-light btn-sm" @click="logout">Выйти</button>
    </template>
    <span v-else>Рабочее место библиотекаря</span>
  </nav></header>
  <main class="container py-5">
    <RouterView v-if="token" :key="$route.path"/>
    <template v-else>
      <p v-if="warning" class="alert alert-warning">{{warning}}</p>
      <Account @login="warning=''"/>
    </template>
  </main>
</template>

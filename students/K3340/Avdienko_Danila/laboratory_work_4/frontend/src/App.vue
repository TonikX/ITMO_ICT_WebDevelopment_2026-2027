<script setup>
import { ref } from 'vue'
import AuthView from './views/AuthView.vue'
import HotelView from './views/HotelView.vue'

const token = ref('')

function saveToken(accessToken) {
  token.value = accessToken // открываем гостиницу после входа
}

function clearToken() {
  token.value = '' // возвращаемся на вход после изменения учётных данных
}
</script>

<template>
  <v-app>
    <v-main>
      <v-container>
        <h1>Гостиница</h1>
        <AuthView v-if="!token" @login="saveToken" />
        <HotelView v-else :token="token" @signed-out="clearToken" />
      </v-container>
    </v-main>
  </v-app>
</template>
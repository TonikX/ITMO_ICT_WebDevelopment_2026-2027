<script setup>
import { ref } from 'vue'
import RoomsView from './RoomsView.vue'
import ProfileView from './ProfileView.vue'
import StaysView from './StaysView.vue'
import EmployeesView from './EmployeesView.vue'
import CleaningView from './CleaningView.vue'
import ReportsView from './ReportsView.vue'

const props = defineProps(['token'])
const emit = defineEmits(['signedOut'])
const page = ref('rooms') // после входа открываем экран номеров
</script>

<template>
  <v-btn @click="page = 'rooms'">Номера</v-btn>
  <v-btn @click="page = 'stays'">Проживания</v-btn>
  <v-btn @click="page = 'employees'">Сотрудники</v-btn>
  <v-btn @click="page = 'cleaning'">Уборка номеров</v-btn>
  <v-btn @click="page = 'reports'">Отчёты</v-btn>
  <v-btn @click="page = 'profile'">Профиль</v-btn>

  <RoomsView v-if="page === 'rooms'" :token="props.token" />
  <StaysView v-else-if="page === 'stays'" :token="props.token" />
  <EmployeesView v-else-if="page === 'employees'" :token="props.token" />
  <CleaningView v-else-if="page === 'cleaning'" :token="props.token" />
  <ReportsView v-else-if="page === 'reports'" :token="props.token" />
  <ProfileView v-else :token="props.token" @saved="emit('signedOut')" />
</template>
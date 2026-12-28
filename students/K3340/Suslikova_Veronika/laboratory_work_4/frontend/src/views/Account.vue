<template>
  <h1 class="mb-3">Учётная запись: {{ me.username }}</h1>
  <p v-if="me.managed_department">Руководитель отдела «{{ me.managed_department.name }}»</p>
  <p v-if="me.is_admin">Администратор</p>
  <v-card v-for="e in me.employees" :key="e.id" class="mb-2" :title="e.full_name"
    :subtitle="`Сотрудник №${e.id}, ${e.position_info.title}, ${e.department_info.name}`"
    :text="`Работает с ${e.start_date}. Телефон отдела: ${e.department_info.phone}`" />
  <v-card v-if="me.customer" class="mb-2" :title="me.customer.organization_name || me.customer.contact_name"
    :subtitle="`Заказчик №${me.customer.id}, ${me.customer.contact_name}`"
    :text="`${me.customer.phone} ${me.customer.email} ${me.customer.organization_address}`" />
  <p class="my-3">Личные данные меняет только администратор.</p>
  <v-form style="max-width: 420px" @submit.prevent="change">
    <v-text-field v-model="f.current_password" type="password" label="Текущий пароль" />
    <v-text-field v-model="f.new_password" type="password" label="Новый пароль" />
    <v-alert v-if="message" class="mb-3">{{ message }}</v-alert>
    <v-btn type="submit" color="primary">Сменить пароль</v-btn>
  </v-form>
</template>
<script setup>
import { reactive, ref } from 'vue'
import { api, session, errorText } from '@/api'
const me = session.me, message = ref('')
const f = reactive({ current_password: '', new_password: '' })
async function change() {
  try {
    await api.post('/auth/users/set_password/', f)
    Object.assign(f, { current_password: '', new_password: '' })
    message.value = 'Пароль изменён'
  } catch (e) { message.value = errorText(e) }
}
</script>

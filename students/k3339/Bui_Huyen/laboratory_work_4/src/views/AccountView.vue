<template>
  <section class="account-page">
    <div class="mb-6"><div class="text-overline text-primary font-weight-bold">ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ</div><h1 class="text-h4 font-weight-bold">Учётная запись</h1><p class="text-body-2 text-medium-emphasis mt-1">Просмотр и изменение данных вашей учётной записи.</p></div>
    <v-row>
      <v-col cols="12" md="7"><v-card rounded="lg" elevation="0" border><v-card-title class="pa-5">Основная информация</v-card-title><v-divider/><v-card-text class="pa-5"><v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert><v-alert v-if="success" type="success" variant="tonal" class="mb-4">{{ success }}</v-alert><v-form @submit.prevent="saveProfile"><v-text-field :model-value="auth.user?.role === 'Admin' ? 'Администратор' : auth.user?.role === 'Staff' ? 'Сотрудник' : auth.user?.role === 'Unassigned' ? 'Роль не назначена' : 'Не удалось получить роль из API'" label="Роль пользователя" variant="outlined" prepend-inner-icon="mdi-shield-account-outline" readonly/><v-text-field :model-value="form.username" label="Имя пользователя" variant="outlined" prepend-inner-icon="mdi-account-outline" readonly/><v-text-field v-model="form.first_name" label="Имя" variant="outlined"/><v-text-field v-model="form.last_name" label="Фамилия" variant="outlined"/><v-text-field v-model="form.email" label="Электронная почта" type="email" variant="outlined" prepend-inner-icon="mdi-email-outline"/><div class="d-flex justify-end"><v-btn color="primary" type="submit" :loading="saving">Сохранить изменения</v-btn></div></v-form></v-card-text></v-card></v-col>
      <v-col cols="12" md="5"><v-card rounded="lg" elevation="0" border><v-card-title class="pa-5">Изменение пароля</v-card-title><v-divider/><v-card-text class="pa-5"><v-form @submit.prevent="changePassword"><v-text-field v-model="password.current" label="Текущий пароль" type="password" variant="outlined" :rules="[required]"/><v-text-field v-model="password.new" label="Новый пароль" type="password" variant="outlined" :rules="[required]"/><v-text-field v-model="password.confirm" label="Повторите новый пароль" type="password" variant="outlined" :rules="[required]"/><v-btn block color="primary" type="submit" :loading="passwordSaving">Изменить пароль</v-btn></v-form></v-card-text></v-card></v-col>
    </v-row>
  </section>
</template>
<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import api from '@/api/http'
import { useAuthStore } from '@/stores/auth'
import { getApiError } from '@/api/http'
const auth = useAuthStore()
const form = reactive({ username: auth.user?.username || '', first_name: auth.user?.first_name || '', last_name: auth.user?.last_name || '', email: auth.user?.email || '' })
const password = reactive({ current: '', new: '', confirm: '' })
const saving = ref(false), passwordSaving = ref(false), error = ref(''), success = ref('')
const required = (v: string) => !!v || 'Обязательное поле'
watch(() => auth.user, (u) => { if (u) { form.username = u.username; form.first_name = u.first_name || ''; form.last_name = u.last_name || ''; form.email = u.email || '' } }, { deep: true })
async function saveProfile() {
  saving.value = true; error.value = ''; success.value = ''
  try { const { data } = await api.patch('/auth/users/me/', { first_name: form.first_name, last_name: form.last_name, email: form.email }); auth.user = { ...auth.user!, ...data }; success.value = 'Данные учётной записи сохранены.' }
  catch (e) { error.value = getApiError(e) } finally { saving.value = false }
}
async function changePassword() {
  error.value = ''; success.value = ''
  if (password.new !== password.confirm) { error.value = 'Новый пароль и подтверждение не совпадают.'; return }
  passwordSaving.value = true
  try { await api.post('/auth/users/set_password/', { current_password: password.current, new_password: password.new }); password.current = ''; password.new = ''; password.confirm = ''; success.value = 'Пароль успешно изменён.' }
  catch (e) { error.value = getApiError(e) } finally { passwordSaving.value = false }
}
</script>
<style scoped>.account-page{max-width:1250px;margin:0 auto}</style>

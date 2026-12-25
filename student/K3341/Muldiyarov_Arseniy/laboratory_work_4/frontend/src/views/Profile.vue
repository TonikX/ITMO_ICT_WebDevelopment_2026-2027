<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, errorText } from '../api'
import { auth, refreshUser, clearAuth, logout } from '../auth'
const router = useRouter()
const email = ref(auth.user?.email || '')
const username = ref(auth.user?.username || ''), usernamePassword = ref('')
const oldPassword = ref(''), newPassword = ref(''), repeat = ref('')
const busy = ref(''), error = ref(''), message = ref('')
async function perform(key, fn) {
  busy.value=key; error.value=''; message.value=''
  try { await fn() } catch(e) { error.value=errorText(e) } finally { busy.value='' }
}
function saveEmail() { return perform('email', async () => {
  await api.patch('/auth/users/me/',{email:email.value})
  await refreshUser(); message.value='Email обновлён.'
}) }
function saveUsername() { return perform('username', async () => {
  await api.post('/auth/users/set_username/',{new_username:username.value,current_password:usernamePassword.value})
  await refreshUser(); usernamePassword.value=''; message.value='Имя пользователя обновлено.'
}) }
function savePassword() {
  if(newPassword.value!==repeat.value) { error.value='Пароли не совпадают.'; return }
  return perform('password',async()=>{
    await api.post('/auth/users/set_password/',{new_password:newPassword.value,current_password:oldPassword.value})
    clearAuth(); await router.replace({name:'login'})
  })
}
function signOut() { return perform('logout',async()=>{ await logout(); await router.replace('/') }) }
</script>
<template>
  <div class="page-heading"><div><h1>Профиль</h1><p class="subtitle">{{auth.user?.username}} · {{auth.user?.is_staff?'Администратор':'Пользователь'}}</p></div>
    <v-btn variant="outlined" color="secondary" :disabled="!!busy" :loading="busy==='logout'" @click="signOut">Выйти</v-btn></div>
  <v-alert v-if="error" type="error" class="mb-4">{{error}}</v-alert>
  <v-alert v-if="message" type="success" class="mb-4">{{message}}</v-alert>
  <div class="grid">
    <section class="panel"><h2 class="section-title">Электронная почта</h2>
      <form @submit.prevent="saveEmail"><v-text-field v-model="email" label="Email" type="email" required autocomplete="email" />
        <v-btn color="primary" type="submit" :disabled="!!busy" :loading="busy==='email'">Сохранить email</v-btn></form>
    </section>
    <section class="panel"><h2 class="section-title">Имя пользователя</h2>
      <form @submit.prevent="saveUsername"><v-text-field v-model="username" label="Новое имя" required />
        <v-text-field v-model="usernamePassword" type="password" label="Текущий пароль" required autocomplete="current-password" />
        <v-btn color="primary" type="submit" :disabled="!!busy" :loading="busy==='username'">Изменить имя</v-btn></form>
    </section>
    <section class="panel"><h2 class="section-title">Пароль</h2>
      <form @submit.prevent="savePassword">
        <v-text-field v-model="oldPassword" label="Текущий пароль" type="password" required autocomplete="current-password" />
        <v-text-field v-model="newPassword" label="Новый пароль" type="password" required autocomplete="new-password" />
        <v-text-field v-model="repeat" label="Повторите пароль" type="password" required autocomplete="new-password" />
        <p class="text-caption text-medium-emphasis mb-3">После смены пароля потребуется войти снова.</p>
        <v-btn color="primary" type="submit" :disabled="!!busy" :loading="busy==='password'">Изменить пароль</v-btn>
      </form>
    </section>
  </div>
</template>

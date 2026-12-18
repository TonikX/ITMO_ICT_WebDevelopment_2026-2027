<script setup>
import {ref, computed, onMounted} from 'vue'
import {api, token, session} from './api'
const emit = defineEmits(['login'])
const mode = ref(token.value ? 'profile' : 'login')
const titles = {login:'Вход', register:'Регистрация', profile:'Профиль', password:'Смена пароля'}
const next = computed(() => ({
  login:'register', register:'login', profile:'password', password:'profile'
})[mode.value])
const form = ref({})
const error = ref('')
const notice = ref('')
const busy = ref(false)
async function switchTo(next) {
  mode.value = next
  error.value = notice.value = ''
  form.value = {}
  if (next === 'profile') {
    busy.value = true
    try { form.value = await api('auth/users/me/') }
    catch (e) { error.value = e.message }
    finally { busy.value = false }
  }
}
onMounted(() => switchTo(mode.value))
async function submit() {
  busy.value = true
  error.value = notice.value = ''
  const data = form.value
  try {
    if (mode.value === 'login') {
      session((await api('auth/token/login/', 'POST', data)).auth_token)
      emit('login')
    } else if (mode.value === 'register') {
      await api('auth/users/', 'POST', data)
      await switchTo('login')
      form.value.username = data.username
      notice.value = 'Аккаунт создан. Введите пароль.'
    } else if (mode.value === 'password') {
      await api('auth/users/set_password/', 'POST', data)
      form.value = {}
      notice.value = 'Пароль изменён'
    } else {
      await api('auth/users/me/', 'PATCH', {email:data.email})
      notice.value = 'Почта обновлена'
    }
  } catch(e) { error.value = e.message }
  finally { busy.value = false }
}
</script>
<template>
  <form class="panel mx-auto account" @submit.prevent="submit">
    <h1>{{titles[mode]}}</h1>
    <fieldset :disabled="busy">
      <label v-if="mode!=='password'">Логин<input class="form-control" v-model.trim="form.username" required :disabled="!!token"></label>
      <label v-if="mode==='register'||mode==='profile'">Электронная почта<input type="email" class="form-control" v-model.trim="form.email" required></label>
      <template v-if="!token">
        <label>Пароль<input class="form-control" type="password" v-model="form.password" required></label>
        <label v-if="mode==='register'">Повторите пароль<input class="form-control" type="password" v-model="form.re_password" required></label>
      </template>
      <template v-if="mode==='password'">
        <label>Текущий пароль<input class="form-control" type="password" v-model="form.current_password" required></label>
        <label>Новый пароль<input class="form-control" type="password" v-model="form.new_password" required></label>
      </template>
      <p class="text-danger" role="alert">{{error}}</p><p role="status">{{notice}}</p>
      <button class="btn btn-primary w-100">{{token?'Сохранить':mode==='login'?'Войти':'Зарегистрироваться'}}</button>
      <button type="button" class="btn btn-link w-100 mt-2" @click="switchTo(next)">{{titles[next]}}</button>
    </fieldset>
  </form>
</template>

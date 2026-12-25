<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, session, clear } from './api'
const router = useRouter()
const page = useRoute().params.section
const register = page === 'register'
const mode = ref('email'),
  error = ref('')
const form = ref({
  email: session.user?.email || '',
  username: session.user?.username || '',
})
async function submit() {
  error.value = ''
  const { email, username, password, repeat, current_password } = form.value
  try {
    if (
      (register || (page === 'profile' && mode.value === 'password')) &&
      password !== repeat
    )
      throw Error('Пароли не совпадают')
    if (page === 'profile') {
      if (mode.value === 'email') {
        session.user = await api.patch('users/me/', { email })
        session.message = 'Почта обновлена'
      } else {
        await api.post('users/set_' + mode.value + '/', {
          current_password,
          ['new_' + mode.value]:
            mode.value === 'password' ? password : username,
        })
        clear()
        session.message = 'Данные изменены. Войдите заново.'
      }
      return
    }
    if (register) await api.post('users/', { username, email, password })
    const result = await api.post('token/login/', { username, password })
    sessionStorage.token = result.auth_token
    session.user = await api.get('users/me/')
    router.replace(session.user.is_employee ? '/loans' : '/profile')
  } catch (e) {
    error.value = e.message
  }
}
</script>
<template>
  <section class="account">
    <template v-if="page === 'profile'">
      <h1>Мой профиль</h1>
      <p>
        {{ session.user?.username }} ·
        {{ session.user?.is_employee ? 'Сотрудник' : 'Пользователь' }}
      </p>
      <p v-if="!session.user?.is_employee">
        Для работы с фондом администратор должен предоставить права сотрудника.
      </p>
      <select v-model="mode" @change="error = ''">
        <option value="email">Изменить почту</option>
        <option value="username">Изменить логин</option>
        <option value="password">Изменить пароль</option>
      </select>
    </template>
    <template v-else
      ><small>ЭЛЕКТРОННАЯ БИБЛИОТЕКА</small>
      <h1>{{ register ? 'Регистрация' : 'Вход в систему' }}</h1>
      <p>
        {{ register ? 'Уже есть аккаунт?' : 'Впервые здесь?' }}
        <router-link :to="register ? '/login' : '/register'">{{
          register ? 'Войти' : 'Создать аккаунт'
        }}</router-link>
      </p></template
    >
    <form @submit.prevent="submit">
      <label v-if="page !== 'profile' || mode === 'username'"
        >Логин<input
          required
          autocomplete="username"
          v-model.trim="form.username"
      /></label>
      <label v-if="register || (page === 'profile' && mode === 'email')"
        >Электронная почта<input
          type="email"
          required
          v-model.trim="form.email"
      /></label>
      <label v-if="page === 'profile' && mode !== 'email'"
        >Текущий пароль<input
          required
          type="password"
          v-model="form.current_password"
      /></label>
      <label v-if="page !== 'profile' || mode === 'password'"
        >{{ page === 'profile' ? 'Новый пароль' : 'Пароль'
        }}<input
          required
          type="password"
          :minlength="page === 'login' ? 1 : 8"
          v-model="form.password"
      /></label>
      <label v-if="register || (page === 'profile' && mode === 'password')"
        >Повторите пароль<input required type="password" v-model="form.repeat"
      /></label>
      <p class="error" v-if="error">{{ error }}</p>
      <v-btn size="large" type="submit" :loading="!!session.busy">{{
        register
          ? 'Зарегистрироваться'
          : page === 'profile'
            ? 'Сохранить'
            : 'Войти'
      }}</v-btn>
    </form>
    <router-link class="guest" to="/books">Открыть каталог →</router-link>
  </section>
</template>

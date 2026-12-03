<script setup>
import { computed, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { http, errorText } from '../api'
import { login } from '../auth'

const route = useRoute()
const router = useRouter()
const register = computed(() => route.path === '/register')
const values = reactive({ username: '', email: '', password: '', repeat: '' })
const error = ref('')
const busy = ref(false)
const registered = ref(false)
const form = ref(null)
const required = (value) => !!value?.trim() || 'Заполни поле'

async function submit() {
  if (busy.value) return
  if (!(await form.value.validate()).valid) return
  error.value = ''
  if (register.value && values.password !== values.repeat) {
    error.value = 'Пароли не совпадают'
    return
  }
  busy.value = true
  try {
    if (register.value && !registered.value) {
      await http.post('/auth/users/', {
        username: values.username, email: values.email, password: values.password,
      })
      registered.value = true
    }
    await login({ username: values.username, password: values.password })
    await router.push('/contracts')
  } catch (err) {
    error.value = errorText(err)
    if (registered.value) error.value = 'Аккаунт создан. Попробуй войти с указанными данными.\n' + error.value
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <v-card class="auth-card pa-7">
    <div class="d-flex align-center ga-3 mb-6">
      <v-icon icon="mdi-shield-check-outline" color="primary" size="36" />
      <span class="text-h6">
        Страховая фирма
      </span>
    </div>
    <h1 class="text-h5 mb-6">
      {{ register ? 'Регистрация' : 'Вход в систему' }}
    </h1>
    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>
    <v-form ref="form" :disabled="busy" @submit.prevent="submit">
      <v-text-field
        v-model="values.username"
        label="Логин"
        autocomplete="username"
        :rules="[required]"
      />
      <v-text-field
        v-if="register"
        v-model="values.email"
        label="Почта"
        type="email"
        autocomplete="email"
        :rules="[required]"
      />
      <v-text-field
        v-model="values.password"
        label="Пароль"
        type="password"
        :rules="[required]"
        :autocomplete="register ? 'new-password' : 'current-password'"
      />
      <v-text-field
        v-if="register"
        v-model="values.repeat"
        label="Повтори пароль"
        type="password"
        autocomplete="new-password"
        :rules="[required]"
      />
      <v-btn block color="primary" size="large" type="submit" :loading="busy">
        {{ register ? 'Создать аккаунт' : 'Войти' }}
      </v-btn>
      <v-btn block variant="text" class="mt-3" :to="register ? '/login' : '/register'">
        {{ register ? 'Уже есть аккаунт' : 'Зарегистрироваться' }}
      </v-btn>
    </v-form>
  </v-card>
</template>

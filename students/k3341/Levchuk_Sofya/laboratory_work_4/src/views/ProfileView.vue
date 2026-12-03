<script setup>
import { onMounted, reactive, ref } from 'vue'
import { auth, loadUser } from '../auth'
import { http, errorText } from '../api'

const values = reactive({ email: '', new_username: '', current_password: '', new_password: '', repeat: '' })
const error = ref('')
const success = ref('')
const busy = ref(false)

onMounted(async () => {
  try {
    await loadUser()
    values.email = auth.user.email
    values.new_username = auth.user.username
  } catch (err) {
    error.value = errorText(err)
  }
})

async function submit(action) {
  if (busy.value) return
  error.value = ''
  success.value = ''
  if (action !== 'email' && !values.current_password) {
    error.value = 'Введи текущий пароль'
    return
  }
  if (action === 'password' && (!values.new_password || values.new_password !== values.repeat)) {
    error.value = 'Введи новый пароль и проверь его повтор'
    return
  }
  busy.value = true
  try {
    if (action === 'email') {
      await http.patch('/auth/users/me/', { email: values.email })
    } else if (action === 'username') {
      await http.post('/auth/users/set_username/', {
        current_password: values.current_password, new_username: values.new_username,
      })
    } else {
      await http.post('/auth/users/set_password/', {
        current_password: values.current_password, new_password: values.new_password,
      })
    }
    values.current_password = ''
    values.new_password = ''
    values.repeat = ''
    await loadUser()
    success.value = 'Данные сохранены'
  } catch (err) {
    error.value = errorText(err)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="page-heading">
    <h1>
      Учетная запись
    </h1>
  </div>
  <v-alert v-if="error" type="error" class="mb-4">
    {{ error }}
  </v-alert>
  <v-alert v-if="success" type="success" class="mb-4">
    {{ success }}
  </v-alert>
  <v-row>
    <v-col cols="12" md="6">
      <v-card class="pa-6">
        <h2 class="section-title">
          Контактные данные
        </h2>
        <p class="mb-5">
          Логин: {{ auth.user?.username }}
        </p>
        <v-form :disabled="busy" @submit.prevent="submit('email')">
          <v-text-field v-model="values.email" label="Почта" type="email" required />
          <v-btn color="primary" type="submit" :loading="busy">
            Сохранить почту
          </v-btn>
        </v-form>
      </v-card>
    </v-col>
    <v-col cols="12" md="6">
      <v-card class="pa-6">
        <h2 class="section-title">
          Логин и пароль
        </h2>
        <v-text-field
          v-model="values.current_password"
          label="Текущий пароль"
          type="password"
          autocomplete="current-password"
          :disabled="busy"
        />
        <v-form :disabled="busy" @submit.prevent="submit('username')">
          <v-text-field v-model="values.new_username" label="Новый логин" required />
          <v-btn color="primary" type="submit" :loading="busy">
            Изменить логин
          </v-btn>
        </v-form>
        <v-divider class="my-6" />
        <v-form :disabled="busy" @submit.prevent="submit('password')">
          <v-text-field
            v-model="values.new_password"
            label="Новый пароль"
            type="password"
            autocomplete="new-password"
            required
          />
          <v-text-field
            v-model="values.repeat"
            label="Повтори новый пароль"
            type="password"
            autocomplete="new-password"
            required
          />
          <v-btn color="primary" type="submit" :loading="busy">
            Изменить пароль
          </v-btn>
        </v-form>
      </v-card>
    </v-col>
  </v-row>
</template>

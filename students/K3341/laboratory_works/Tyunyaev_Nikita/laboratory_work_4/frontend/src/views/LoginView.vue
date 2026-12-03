<template>
  <v-row justify="center" class="mt-8">
    <v-col cols="12" sm="8" md="5" lg="4">
      <v-card elevation="3" rounded="lg" class="pa-6">
        <div class="text-center mb-5">
          <v-avatar color="primary" size="56" class="mb-3">
            <v-icon icon="mdi-airplane" size="30" color="white" />
          </v-avatar>
          <h1 class="text-h5 font-weight-bold">Вход в АИС «Аэропорт»</h1>
          <p class="text-body-2 text-medium-emphasis mt-1">
            Авторизация по токену Djoser
          </p>
        </div>

        <v-alert v-if="errorMsg" type="error" variant="tonal" class="mb-4">
          {{ errorMsg }}
        </v-alert>

        <v-form @submit.prevent="submit">
          <v-text-field
            v-model="form.username"
            label="Логин"
            prepend-inner-icon="mdi-account"
            variant="outlined"
            required
            class="mb-2"
          />
          <v-text-field
            v-model="form.password"
            label="Пароль"
            type="password"
            prepend-inner-icon="mdi-lock"
            variant="outlined"
            required
            class="mb-4"
          />
          <v-btn
            type="submit"
            color="primary"
            block
            size="large"
            :loading="auth.loading"
          >
            Войти
          </v-btn>
        </v-form>

        <v-divider class="my-4" />

        <div class="text-caption text-medium-emphasis mb-3">
          <strong>Демо-аккаунты:</strong><br />
          Администратор: <code>admin</code> / <code>admin123</code><br />
          Диспетчер: <code>dispatcher</code> / <code>password123</code>
        </div>

        <div class="text-center text-body-2">
          Нет учётной записи?
          <router-link to="/register" class="text-primary font-weight-bold text-decoration-none">
            Зарегистрироваться
          </router-link>
        </div>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { inject, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()
const notify = inject('notify')

const form = reactive({
  username: '',
  password: ''
})
const errorMsg = ref('')

async function submit() {
  errorMsg.value = ''
  try {
    await auth.login(form)
    notify(`Добро пожаловать, ${auth.user?.username}!`)
    router.push(route.query.redirect || '/')
  } catch (err) {
    errorMsg.value = err.message
  }
}
</script>

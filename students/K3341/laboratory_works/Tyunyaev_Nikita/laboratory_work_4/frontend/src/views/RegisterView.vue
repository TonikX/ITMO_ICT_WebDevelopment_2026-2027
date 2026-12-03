<template>
  <v-row justify="center" class="mt-4">
    <v-col cols="12" sm="9" md="6" lg="5">
      <v-card elevation="3" rounded="lg" class="pa-6">
        <div class="text-center mb-5">
          <v-avatar color="secondary" size="56" class="mb-3">
            <v-icon icon="mdi-account-plus" size="30" color="white" />
          </v-avatar>
          <h1 class="text-h5 font-weight-bold">Регистрация сотрудника</h1>
          <p class="text-body-2 text-medium-emphasis mt-1">
            Создание учётной записи через Djoser API
          </p>
        </div>

        <v-alert v-if="errorMsg" type="error" variant="tonal" class="mb-4">
          {{ errorMsg }}
        </v-alert>

        <v-form @submit.prevent="submit">
          <v-row dense>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="form.username"
                label="Логин *"
                variant="outlined"
                required
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="form.email"
                label="Email"
                type="email"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="form.first_name"
                label="Имя"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="form.last_name"
                label="Фамилия"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-select
                v-model="form.role"
                :items="roles"
                item-title="title"
                item-value="value"
                label="Роль"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="form.phone"
                label="Телефон"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12">
              <v-text-field
                v-model="form.department"
                label="Отдел / подразделение"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12">
              <v-text-field
                v-model="form.password"
                label="Пароль (минимум 8 символов) *"
                type="password"
                variant="outlined"
                required
              />
            </v-col>
          </v-row>

          <v-btn
            type="submit"
            color="primary"
            block
            size="large"
            class="mt-2"
            :loading="auth.loading"
          >
            Зарегистрироваться и войти
          </v-btn>
        </v-form>

        <div class="text-center text-body-2 mt-4">
          Уже есть аккаунт?
          <router-link to="/login" class="text-primary font-weight-bold text-decoration-none">
            Войти
          </router-link>
        </div>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { inject, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const notify = inject('notify')

const roles = [
  { title: 'Диспетчер', value: 'dispatcher' },
  { title: 'Специалист по кадрам', value: 'hr' },
  { title: 'Администратор', value: 'admin' }
]

const form = reactive({
  username: '',
  email: '',
  first_name: '',
  last_name: '',
  role: 'dispatcher',
  phone: '',
  department: 'Диспетчерская служба',
  password: ''
})
const errorMsg = ref('')

async function submit() {
  errorMsg.value = ''
  try {
    await auth.register(form)
    notify('Регистрация успешна!')
    router.push('/')
  } catch (err) {
    errorMsg.value = err.message
  }
}
</script>

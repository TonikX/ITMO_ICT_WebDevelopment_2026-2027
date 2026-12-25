<template>
  <v-main class="auth-bg">
    <v-container class="fill-height d-flex align-center justify-center py-8">
      <v-row justify="center" class="w-100">
        <v-col cols="12" sm="10" md="7" lg="5">
          <v-card elevation="3" rounded="xl" class="pa-6 pa-sm-8">
            <div class="text-center mb-6">
              <v-avatar color="primary" size="52" rounded="xl" class="mb-3">
                <v-icon icon="mdi-account-plus-outline" size="28" color="white" />
              </v-avatar>
              <h1 class="text-h5 font-weight-bold text-primary">
                Регистрация читателя
              </h1>
              <p class="text-body-2 text-medium-emphasis mt-1">
                Создайте учётную запись в ИС «Библиотека»
              </p>
            </div>

            <v-alert
              v-if="errorText"
              type="error"
              variant="tonal"
              density="compact"
              class="mb-4"
              closable
              @click:close="errorText = ''"
            >
              {{ errorText }}
            </v-alert>

            <v-form ref="formRef" @submit.prevent="handleSubmit">
              <v-row dense>
                <v-col cols="12">
                  <v-text-field
                    v-model.trim="form.username"
                    label="Логин *"
                    prepend-inner-icon="mdi-account-outline"
                    autocomplete="username"
                    :rules="[rules.required, rules.minLength(3)]"
                  />
                </v-col>

                <v-col cols="12" sm="6">
                  <v-text-field
                    v-model="form.password"
                    label="Пароль *"
                    prepend-inner-icon="mdi-lock-outline"
                    :type="showPassword ? 'text' : 'password'"
                    :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
                    autocomplete="new-password"
                    :rules="[rules.required, rules.minLength(8)]"
                    @click:append-inner="showPassword = !showPassword"
                  />
                </v-col>

                <v-col cols="12" sm="6">
                  <v-text-field
                    v-model="passwordConfirm"
                    label="Повторите пароль *"
                    prepend-inner-icon="mdi-lock-check-outline"
                    :type="showConfirm ? 'text' : 'password'"
                    :append-inner-icon="showConfirm ? 'mdi-eye-off' : 'mdi-eye'"
                    autocomplete="new-password"
                    :rules="[rules.required, rules.passwordMatch]"
                    @click:append-inner="showConfirm = !showConfirm"
                  />
                </v-col>

                <v-col cols="12" sm="4">
                  <v-text-field
                    v-model.trim="form.last_name"
                    label="Фамилия *"
                    :rules="[rules.required]"
                  />
                </v-col>

                <v-col cols="12" sm="4">
                  <v-text-field
                    v-model.trim="form.first_name"
                    label="Имя *"
                    :rules="[rules.required]"
                  />
                </v-col>

                <v-col cols="12" sm="4">
                  <v-text-field
                    v-model.trim="form.middle_name"
                    label="Отчество"
                  />
                </v-col>

                <v-col cols="12" sm="6">
                  <v-text-field
                    v-model.trim="form.email"
                    label="Email"
                    type="email"
                    prepend-inner-icon="mdi-email-outline"
                    :rules="[rules.optionalEmail]"
                  />
                </v-col>

                <v-col cols="12" sm="6">
                  <v-text-field
                    v-model.trim="form.phone"
                    label="Телефон"
                    prepend-inner-icon="mdi-phone-outline"
                    placeholder="+7 (999) 123-45-67"
                  />
                </v-col>
              </v-row>

              <v-btn
                type="submit"
                color="primary"
                size="large"
                block
                class="mt-3"
                :loading="auth.loading"
                prepend-icon="mdi-account-check"
              >
                Зарегистрироваться
              </v-btn>
            </v-form>

            <div class="text-center mt-5">
              <span class="text-body-2 text-medium-emphasis">
                Уже есть учётная запись?
              </span>
              <router-link
                to="/login"
                class="text-body-2 font-weight-medium text-primary text-decoration-none ml-1"
              >
                Войти
              </router-link>
            </div>
          </v-card>
        </v-col>
      </v-row>
    </v-container>
  </v-main>
</template>

<script setup>
/**
 * Экран регистрации нового пользователя (POST /auth/users/).
 * После создания учётной записи автоматически выполняет вход и открывает личный кабинет.
 */
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { extractErrorMessage } from '../api/client'
import { useAuthStore } from '../stores/auth'
import { useNotifyStore } from '../stores/notify'

const router = useRouter()
const auth = useAuthStore()
const notify = useNotifyStore()

const formRef = ref(null)
const passwordConfirm = ref('')
const showPassword = ref(false)
const showConfirm = ref(false)
const errorText = ref('')

const form = reactive({
  username: '',
  password: '',
  first_name: '',
  last_name: '',
  middle_name: '',
  email: '',
  phone: '',
})

const rules = {
  required: (v) => Boolean(v && String(v).trim()) || 'Обязательное поле',
  minLength: (len) => (v) =>
    (v && String(v).length >= len) || `Минимум ${len} символов`,
  passwordMatch: (v) => v === form.password || 'Пароли не совпадают',
  optionalEmail: (v) =>
    !v || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) || 'Некорректный формат email',
}

async function handleSubmit() {
  const { valid } = await formRef.value.validate()
  if (!valid) return

  errorText.value = ''
  try {
    await auth.register({
      username: form.username,
      password: form.password,
      first_name: form.first_name,
      last_name: form.last_name,
      middle_name: form.middle_name,
      email: form.email,
      phone: form.phone,
    })
    notify.success('Регистрация успешно завершена!')
    router.push({ name: 'profile' })
  } catch (err) {
    errorText.value = extractErrorMessage(err)
    notify.error(err)
  }
}
</script>

<style scoped>
.auth-bg {
  min-height: 100vh;
  background: linear-gradient(135deg, #eef2f7 0%, #dce6f2 100%);
}
</style>

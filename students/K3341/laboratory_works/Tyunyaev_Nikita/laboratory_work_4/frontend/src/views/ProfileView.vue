<template>
  <v-row>
    <v-col cols="12" md="7">
      <v-card elevation="2" rounded="lg" class="pa-5">
        <v-card-title class="px-0">Учётные данные пользователя</v-card-title>
        <v-card-subtitle class="px-0 mb-4">
          Изменение профиля через <code>PATCH /auth/users/me/</code>
        </v-card-subtitle>

        <v-form @submit.prevent="saveProfile">
          <v-row dense>
            <v-col cols="12" sm="6">
              <v-text-field
                :model-value="auth.user?.username"
                label="Логин"
                variant="outlined"
                disabled
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="profile.email" label="Email" variant="outlined" />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="profile.first_name" label="Имя" variant="outlined" />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="profile.last_name" label="Фамилия" variant="outlined" />
            </v-col>
            <v-col cols="12" sm="6">
              <v-select
                v-model="profile.role"
                :items="roles"
                item-title="title"
                item-value="value"
                label="Роль в системе"
                variant="outlined"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="profile.phone" label="Телефон" variant="outlined" />
            </v-col>
            <v-col cols="12">
              <v-text-field v-model="profile.department" label="Отдел" variant="outlined" />
            </v-col>
          </v-row>
          <v-btn type="submit" color="primary" :loading="auth.loading" prepend-icon="mdi-content-save">
            Сохранить изменения
          </v-btn>
        </v-form>
      </v-card>
    </v-col>

    <v-col cols="12" md="5">
      <v-card elevation="2" rounded="lg" class="pa-5">
        <v-card-title class="px-0">Смена пароля</v-card-title>
        <v-card-subtitle class="px-0 mb-4">
          Через эндпоинт <code>POST /auth/users/set_password/</code>
        </v-card-subtitle>

        <v-form @submit.prevent="savePassword">
          <v-text-field
            v-model="pwd.current_password"
            label="Текущий пароль"
            type="password"
            variant="outlined"
            required
            class="mb-2"
          />
          <v-text-field
            v-model="pwd.new_password"
            label="Новый пароль"
            type="password"
            variant="outlined"
            required
            class="mb-3"
          />
          <v-btn type="submit" color="secondary" :loading="auth.loading" prepend-icon="mdi-key-change">
            Обновить пароль
          </v-btn>
        </v-form>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { inject, onMounted, reactive } from 'vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const notify = inject('notify')

const roles = [
  { title: 'Администратор', value: 'admin' },
  { title: 'Диспетчер', value: 'dispatcher' },
  { title: 'Специалист по кадрам', value: 'hr' }
]

const profile = reactive({
  email: '',
  first_name: '',
  last_name: '',
  role: 'dispatcher',
  phone: '',
  department: ''
})

const pwd = reactive({
  current_password: '',
  new_password: ''
})

onMounted(async () => {
  const me = auth.user || (await auth.fetchMe())
  if (me) {
    Object.assign(profile, {
      email: me.email || '',
      first_name: me.first_name || '',
      last_name: me.last_name || '',
      role: me.role || 'dispatcher',
      phone: me.phone || '',
      department: me.department || ''
    })
  }
})

async function saveProfile() {
  try {
    await auth.updateProfile(profile)
    notify('Профиль успешно обновлён')
  } catch (err) {
    notify(err.message, 'error')
  }
}

async function savePassword() {
  try {
    await auth.changePassword(pwd)
    pwd.current_password = ''
    pwd.new_password = ''
    notify('Пароль изменён')
  } catch (err) {
    notify(err.message, 'error')
  }
}
</script>

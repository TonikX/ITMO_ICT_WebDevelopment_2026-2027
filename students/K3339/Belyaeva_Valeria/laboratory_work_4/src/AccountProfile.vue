<script setup>
import { computed, ref, watch } from 'vue'
import { request } from './api'

const props = defineProps({
  profile: { type: Object, required: true },
  token: { type: String, required: true },
})
const emit = defineEmits(['updated'])
const section = ref('email')
const value = ref(props.profile.email || '')
const currentPassword = ref('')
const busy = ref(false)
const error = ref('')
const notice = ref('')

const fields = {
  email: { label: 'Электронная почта', type: 'email', autocomplete: 'email' },
  username: { label: 'Новое имя пользователя', type: 'text', autocomplete: 'username' },
  password: { label: 'Новый пароль', type: 'password', autocomplete: 'new-password' },
}
const field = computed(() => fields[section.value])

watch(section, () => {
  value.value = section.value === 'email' ? props.profile.email || '' : ''
  currentPassword.value = ''
  error.value = ''
  notice.value = ''
})

async function save() {
  const token = props.token
  const kind = section.value
  busy.value = true
  error.value = ''
  notice.value = ''
  try {
    if (kind === 'email') {
      const profile = await request('/auth/users/me/', {
        method: 'PATCH',
        body: { email: value.value },
        token,
      })
      emit('updated', profile)
      notice.value = 'Электронная почта сохранена.'
    } else {
      await request(`/auth/users/set_${kind}/`, {
        method: 'POST',
        body: { [`new_${kind}`]: value.value, current_password: currentPassword.value },
        token,
      })
      if (kind === 'username') emit('updated', { ...props.profile, username: value.value })
      notice.value = kind === 'username' ? 'Имя пользователя изменено.' : 'Пароль изменён.'
      value.value = ''
    }
  } catch (reason) {
    error.value = reason.message
  } finally {
    currentPassword.value = ''
    if (kind === 'password') value.value = ''
    busy.value = false
  }
}
</script>

<template>
  <section class="profile-layout" aria-labelledby="profile-heading">
    <div class="profile-heading">
      <h1 id="profile-heading">Профиль</h1>
      <p>{{ profile.username }}</p>
    </div>
    <v-card class="form-card" variant="outlined" rounded="xl">
      <v-card-title>Учётные данные</v-card-title>
      <v-tabs v-model="section" aria-label="Данные профиля" color="primary">
        <v-tab value="email" :disabled="busy">Почта</v-tab>
        <v-tab value="username" :disabled="busy">Имя</v-tab>
        <v-tab value="password" :disabled="busy">Пароль</v-tab>
      </v-tabs>
      <v-card-text>
        <v-alert v-if="error" class="mb-5" type="error" variant="tonal" role="alert">{{ error }}</v-alert>
        <v-alert v-if="notice" class="mb-5" type="success" variant="tonal" role="status">{{ notice }}</v-alert>
        <form @submit.prevent="save">
          <v-text-field
            v-model="value" :label="field.label" :type="field.type" :name="section"
            :autocomplete="field.autocomplete" :required="section !== 'email'"
          />
          <v-text-field
            v-if="section !== 'email'" v-model="currentPassword" label="Текущий пароль"
            type="password" name="current_password" autocomplete="current-password" required
          />
          <v-btn color="primary" type="submit" :loading="busy">Сохранить</v-btn>
        </form>
      </v-card-text>
    </v-card>
  </section>
</template>

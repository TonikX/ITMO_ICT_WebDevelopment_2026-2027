<script setup>
import { ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useAuthStore } from '../stores/auth.js'
import { useNotificationStore } from '../stores/notification.js'

const emit = defineEmits(['reload-needed'])
const auth = useAuthStore()
const notification = useNotificationStore()
const open = ref(false)
const username = ref('')
const currentPassword = ref('')
const errors = ref({})
const message = ref('')
const submitting = ref(false)

function resetForm() {
  username.value = ''
  currentPassword.value = ''
  errors.value = {}
  message.value = ''
}

async function submitUsername() {
  if (submitting.value) {
    return
  }

  errors.value = {}
  message.value = ''
  const login = username.value.trim()

  if (!login) {
    errors.value.new_username = 'Введите новый логин.'
  }
  if (!currentPassword.value) {
    errors.value.current_password = 'Введите текущий пароль.'
  }
  if (Object.keys(errors.value).length > 0) {
    return
  }

  submitting.value = true

  try {
    await apiClient.post('/auth/users/set_username/', {
      new_username: login,
      current_password: currentPassword.value,
    })
    currentPassword.value = ''
    notification.showSuccess('Логин изменён.')

    // Djoser возвращает 204, поэтому запрашиваем обновлённый профиль.
    try {
      await auth.loadCurrentUser()
    } catch (error) {
      emit('reload-needed', error.userMessage)
    }

    open.value = false
  } catch (error) {
    const formError = readFormErrors(error, {
      new_username: 'Проверьте новый логин. Если он занят, укажите другой.',
      current_password: 'Неправильно введён текущий пароль.',
    })
    errors.value = formError.fields
    message.value = formError.message
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <v-dialog
    v-model="open"
    :persistent="submitting"
    max-width="440"
    aria-labelledby="change-username-title"
    @after-leave="resetForm"
  >
    <template #activator="{ props }">
      <v-btn v-bind="props" color="primary" variant="text">Изменить логин</v-btn>
    </template>
    <v-card color="surface" class="pa-6">
      <h2 id="change-username-title" class="text-h6 mb-4">Изменить логин</h2>
      <v-form novalidate :disabled="submitting" @submit.prevent="submitUsername">
        <v-text-field
          v-model="username"
          name="new_username"
          label="Новый логин"
          autocomplete="username"
          required
          :error-messages="errors.new_username"
        />
        <v-text-field
          v-model="currentPassword"
          name="current_password"
          label="Текущий пароль"
          type="password"
          autocomplete="current-password"
          required
          :error-messages="errors.current_password"
        />
        <v-alert v-if="message" type="error" variant="tonal" density="comfortable" class="mb-4">
          {{ message }}
        </v-alert>
        <div class="d-flex justify-end flex-wrap ga-2">
          <v-btn variant="text" :disabled="submitting" @click="open = false">Отмена</v-btn>
          <v-btn type="submit" color="primary" :loading="submitting" :disabled="submitting">
            Сохранить изменения
          </v-btn>
        </div>
      </v-form>
    </v-card>
  </v-dialog>
</template>

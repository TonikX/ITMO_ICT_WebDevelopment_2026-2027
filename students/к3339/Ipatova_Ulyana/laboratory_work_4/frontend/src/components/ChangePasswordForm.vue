<script setup>
import { ref } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { useNotificationStore } from '../stores/notification.js'

const notification = useNotificationStore()
const currentPassword = ref('')
const newPassword = ref('')
const confirmation = ref('')
const errors = ref({})
const message = ref('')
const submitting = ref(false)

async function submitPassword() {
  if (submitting.value) {
    return
  }

  errors.value = {}
  message.value = ''

  if (!currentPassword.value) {
    errors.value.current_password = 'Введите текущий пароль.'
  }
  if (!newPassword.value) {
    errors.value.new_password = 'Введите новый пароль.'
  }
  if (!confirmation.value) {
    errors.value.confirmation = 'Подтвердите новый пароль.'
  } else if (confirmation.value !== newPassword.value) {
    errors.value.confirmation = 'Пароли не совпадают.'
  }
  if (Object.keys(errors.value).length > 0) {
    return
  }

  submitting.value = true

  try {
    await apiClient.post('/auth/users/set_password/', {
      current_password: currentPassword.value,
      new_password: newPassword.value,
    })
    currentPassword.value = ''
    newPassword.value = ''
    confirmation.value = ''
    notification.showSuccess('Пароль изменён.')
  } catch (error) {
    const formError = readFormErrors(error, {
      current_password: 'Неправильно введён текущий пароль.',
      new_password: 'Пароль не соответствует требованиям. Используйте более сложный пароль.',
    })
    errors.value = formError.fields
    message.value = formError.message
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <v-form novalidate :disabled="submitting" @submit.prevent="submitPassword">
    <v-text-field
      v-model="currentPassword"
      name="current_password"
      label="Текущий пароль"
      type="password"
      autocomplete="current-password"
      required
      :error-messages="errors.current_password"
    />
    <v-text-field
      v-model="newPassword"
      name="new_password"
      label="Новый пароль"
      type="password"
      autocomplete="new-password"
      required
      :error-messages="errors.new_password"
    />
    <v-text-field
      v-model="confirmation"
      name="password_confirmation"
      label="Подтверждение нового пароля"
      type="password"
      autocomplete="new-password"
      required
      :error-messages="errors.confirmation"
    />
    <v-alert v-if="message" type="error" variant="tonal" density="comfortable" class="mb-4">
      {{ message }}
    </v-alert>
    <v-btn type="submit" color="primary" :loading="submitting" :disabled="submitting">
      Изменить пароль
    </v-btn>
  </v-form>
</template>

<script setup>
import { ref } from 'vue'
import { currentUser, updateProfile } from '../session'

const username = ref('')
const email = ref('')
const editing = ref(false)
const saved = ref(false)
const pending = ref(false)
const error = ref('')

function startEditing() {
  username.value = currentUser.value.username
  email.value = currentUser.value.email
  saved.value = false
  error.value = ''
  editing.value = true
}

async function saveProfile() {
  pending.value = true
  error.value = ''
  try {
    await updateProfile({ username: username.value.trim(), email: email.value.trim() })
    editing.value = false
    saved.value = true
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <section class="profile-page">
    <h1>Профиль</h1>

    <VCard class="profile-card" color="surface" rounded="xl" elevation="0">
      <h2>Данные аккаунта</h2>

      <form v-if="editing" class="profile-fields" @submit.prevent="saveProfile">
        <VTextField
            v-model="username"
            label="Логин"
            autocomplete="username"
            variant="outlined"
            color="secondary"
            hide-details
            required
        />
        <VTextField
            v-model="email"
            label="Электронная почта"
            type="email"
            autocomplete="email"
            variant="outlined"
            color="secondary"
            hide-details
            required
        />

        <p v-if="error" role="alert">{{ error }}</p>

        <div class="profile-actions">
          <VBtn type="submit" color="primary" :loading="pending">
            Сохранить
          </VBtn>
          <VBtn type="button" variant="text" color="secondary" :disabled="pending" @click="editing = false">
            Отмена
          </VBtn>
        </div>
      </form>

      <div v-else class="profile-fields">
        <dl>
          <dt>Логин</dt>
          <dd>{{ currentUser.username }}</dd>
          <dt>Электронная почта</dt>
          <dd>{{ currentUser.email || 'Не указана' }}</dd>
        </dl>

        <div class="profile-actions">
          <VBtn color="primary" @click="startEditing">Редактировать</VBtn>
        </div>
        <p v-if="saved" class="saved" role="status">Данные обновлены.</p>
      </div>
    </VCard>
  </section>
</template>

<style scoped>
.profile-page {
  width: min(100%, 1080px);
  margin: 0 auto;
  padding: 32px 24px;
}

.profile-card {
  max-width: 560px;
  margin-top: 20px;
  padding: 24px;
  border: 1px solid #30303a;
}

.profile-fields {
  display: grid;
  gap: 16px;
  margin-top: 20px;
}

dt {
  color: #a6a6b3;
}

dd {
  margin: 4px 0 16px;
  overflow-wrap: anywhere;
}

dd:last-child {
  margin-bottom: 0;
}

.profile-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.saved {
  color: #86efac;
}
</style>
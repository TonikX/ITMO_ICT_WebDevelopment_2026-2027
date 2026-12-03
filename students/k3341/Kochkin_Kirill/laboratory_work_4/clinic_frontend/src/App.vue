<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { currentUser, signOut } from './session'

const router = useRouter()
const signingOut = ref(false)
const error = ref('')

async function logout() {
  signingOut.value = true
  error.value = ''
  try {
    await signOut()
    await router.replace('/login')
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    signingOut.value = false
  }
}
</script>

<template>
  <VApp>
    <header v-if="currentUser" class="clinic-header">
      <span class="clinic-role">{{ currentUser.is_staff ? 'Кабинет медработника' : 'Кабинет пациента' }}</span>
      <nav aria-label="Разделы клиники">
        <VBtn to="/appointments" variant="text">{{ currentUser.is_staff ? 'Приёмы' : 'Мои записи' }}</VBtn>
        <VBtn to="/doctors" variant="text">Расписание</VBtn>
        <VBtn v-if="currentUser.is_staff" to="/patients" variant="text">Пациенты</VBtn>
        <VBtn v-if="currentUser.is_staff" to="/reports" variant="text">Отчёты</VBtn>
        <VBtn to="/profile" variant="text">Профиль</VBtn>
        <VBtn variant="text" color="secondary" :loading="signingOut" @click="logout">Выйти</VBtn>
      </nav>
      <p v-if="error" role="alert">{{ error }}</p>
    </header>
    <RouterView />
  </VApp>
</template>

<style scoped>
.clinic-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 24px;
  padding: 12px clamp(16px, 4vw, 48px);
  border-bottom: 1px solid #30303a;
}

.clinic-role {
  font-weight: 600;
}

nav {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
</style>

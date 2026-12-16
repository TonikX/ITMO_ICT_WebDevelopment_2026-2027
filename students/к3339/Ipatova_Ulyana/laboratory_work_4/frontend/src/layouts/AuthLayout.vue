<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth.js'

const auth = useAuthStore()
const router = useRouter()
const checking = ref(false)

async function retrySession() {
  checking.value = true

  try {
    await auth.restoreSession()
    if (auth.isAuthenticated) {
      await router.replace('/drivers')
    }
  } finally {
    checking.value = false
  }
}
</script>

<template>
  <v-main class="auth-layout">
    <v-card class="auth-card pa-6" color="surface">
      <div class="brand-name text-primary mb-2">Автопарк</div>

      <v-alert v-if="auth.restoreError" type="error" variant="tonal" class="my-4">
        Не удалось проверить сохранённый сеанс. {{ auth.restoreError }}
        <div class="mt-2">
          <v-btn variant="text" :loading="checking" :disabled="checking" @click="retrySession">
            Повторить проверку
          </v-btn>
        </div>
      </v-alert>

      <router-view />
    </v-card>
  </v-main>
</template>

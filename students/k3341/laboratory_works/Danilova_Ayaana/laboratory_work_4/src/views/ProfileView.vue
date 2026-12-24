<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { asApiError } from '@/api/http'
import ContentState from '@/components/ContentState.vue'
import ErrorAlert from '@/components/ErrorAlert.vue'
import FormField from '@/components/FormField.vue'
import { useAuth } from '@/composables/useAuth'
import { useRequest } from '@/composables/useRequest'
import type { ApiError, ProfileFields, UserProfile } from '@/types/api'

const router = useRouter()
const { loadProfile, saveProfile, signOut } = useAuth()
const request = useRequest<UserProfile>()
const { data: profile, loading, error: loadError } = request
const form = reactive({ username: '', email: '', first_name: '', last_name: '' })
const error = ref<ApiError | null>(null)
const busy = ref<'save' | 'logout' | null>(null)
const saved = ref(false)
const hasNames = computed(
  () => profile.value?.first_name !== undefined && profile.value?.last_name !== undefined,
)

function fill(data: UserProfile): void {
  Object.assign(form, {
    username: data.username,
    email: data.email,
    first_name: data.first_name ?? '',
    last_name: data.last_name ?? '',
  })
}
async function load(): Promise<void> {
  await request.run(loadProfile)
  if (profile.value) fill(profile.value)
}
async function save(event: PromiseLike<{ valid: boolean }>): Promise<void> {
  if (busy.value) return
  busy.value = 'save'
  error.value = null
  saved.value = false
  try {
    if (!(await event).valid) return
    const changes: ProfileFields = { email: form.email }
    if (hasNames.value)
      Object.assign(changes, { first_name: form.first_name, last_name: form.last_name })
    fill(await saveProfile(changes))
    saved.value = true
  } catch (problem) {
    error.value = asApiError(problem)
  } finally {
    busy.value = null
  }
}
async function logout(): Promise<void> {
  if (busy.value) return
  busy.value = 'logout'
  error.value = null
  try {
    await signOut()
    await router.replace('/login')
  } catch (problem) {
    error.value = asApiError(problem)
  } finally {
    busy.value = null
  }
}
onMounted(load)
</script>

<template>
  <section class="page">
    <header class="page-header">
      <h1>Профиль</h1>
      <v-btn
        variant="outlined"
        color="primary"
        :disabled="busy !== null"
        :loading="busy === 'logout'"
        @click="logout"
        >Выйти</v-btn
      >
    </header>
    <v-sheet class="panel profile-panel" rounded="lg" border>
      <ErrorAlert :error="error" />
      <ContentState :loading="loading" :error="loadError">
        <v-form v-if="profile" novalidate @submit.prevent="save">
          <div class="form-grid">
            <FormField
              v-model="form.username"
              label="Логин"
              :errors="error?.fields.username"
              disabled
            />
            <FormField
              v-model="form.email"
              label="Электронная почта"
              type="email"
              autocomplete="email"
              :errors="error?.fields.email"
            />
            <FormField
              v-model="form.first_name"
              label="Имя"
              autocomplete="given-name"
              :errors="error?.fields.first_name"
              :disabled="!hasNames"
            />
            <FormField
              v-model="form.last_name"
              label="Фамилия"
              autocomplete="family-name"
              :errors="error?.fields.last_name"
              :disabled="!hasNames"
            />
          </div>
          <p v-if="!hasNames" class="field-note mb-4">
            На сервере ЛР3 в профиле можно изменить электронную почту.
          </p>
          <v-btn type="submit" color="primary" :disabled="busy !== null" :loading="busy === 'save'"
            >Сохранить изменения</v-btn
          >
        </v-form>
      </ContentState>
      <v-btn v-if="loadError && !loading" variant="text" color="primary" @click="load"
        >Повторить загрузку</v-btn
      >
    </v-sheet>
    <v-snackbar v-model="saved" color="success" role="status" :timeout="3500"
      >Изменения сохранены</v-snackbar
    >
  </section>
</template>

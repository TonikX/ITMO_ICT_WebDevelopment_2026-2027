<script setup>
import { computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { mdiLogout, mdiChevronDown, mdiAccountOutline } from '@mdi/js'
import { user, logout, message } from './api.js'

const router = useRouter()
const route = useRoute()
const links = computed(() => [
  ['/ascents', 'Восхождения'], ['/mountains', 'Вершины'], ['/stats', 'Статистика'],
  ...(user.value?.is_staff ? [
    ['/clubs', 'Клубы'], ['/sections', 'Отделения'], ['/climbers', 'Альпинисты']
  ] : [])
])
watch(user, value => {
  if (!value && !route.meta.guest) router.replace('/login')
})
</script>

<template>
  <v-app>
    <a class="skip" href="#content">Перейти к содержанию</a>
    <header v-if="user && !route.meta.guest" class="header">
      <div class="shell bar">
        <RouterLink class="brand" to="/ascents"><img src="/mark.svg" alt="">Восход</RouterLink>
        <nav aria-label="Разделы клуба">
          <RouterLink v-for="[path, label] in links" :key="path" :to="path"
            :class="{ current: route.path.startsWith(path) }">{{ label }}</RouterLink>
        </nav>
        <v-menu>
          <template #activator="{ props }">
            <button type="button" class="person" aria-label="Меню профиля" v-bind="props">
              <strong>{{ user.username.slice(0, 1).toUpperCase() }}</strong>
              <span>{{ user.username }}<small>{{ user.is_staff ? 'Администратор' : 'Пользователь' }}</small></span>
              <v-icon :icon="mdiChevronDown" size="18" />
            </button>
          </template>
          <v-list>
            <v-list-item title="Личный кабинет" to="/profile" :prepend-icon="mdiAccountOutline"/>
            <v-list-item title="Выйти" :prepend-icon="mdiLogout" @click="logout"/>
          </v-list>
        </v-menu>
      </div>
    </header>
    <main id="content" tabindex="-1" :class="route.meta.guest ? 'auth' : 'shell page'">
      <RouterView :key="route.path" />
    </main>
    <v-snackbar aria-live="polite" :model-value="Boolean(message)" @update:model-value="message = ''" :timeout="4500">
      {{ message }}
    </v-snackbar>
  </v-app>
</template>

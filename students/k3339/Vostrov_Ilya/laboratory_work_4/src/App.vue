<script setup>
import { computed, onErrorCaptured } from 'vue'
import { useRoute } from 'vue-router'
import {
  BookOpen,
  Library,
  Users,
  ArrowRightLeft,
  Landmark,
  ChartColumn,
  CalendarDays,
  LogOut,
  UserRound,
  Feather,
  BookMarked,
} from 'lucide-vue-next'
import { session, api, clear } from './api'
const route = useRoute()
const menu = [
  ['loans', 'Выдачи', BookMarked],
  ['readers', 'Читатели', Users],
  ['books', 'Каталог', Library],
  ['authors', 'Авторы', Feather],
  ['movements', 'Движение фонда', ArrowRightLeft],
  ['halls', 'Залы', Landmark],
  ['analytics', 'Аналитика', ChartColumn],
  ['reports', 'Отчёт за месяц', CalendarDays],
]
const auth = computed(() =>
  ['login', 'register'].includes(route.params.section),
)
async function logout() {
  try {
    await api.post('token/logout/')
  } finally {
    clear()
  }
}
onErrorCaptured((e) => {
  session.message = e.message
  return false
})
</script>
<template>
  <v-progress-linear
    v-if="session.busy"
    indeterminate
    color="#cc793e"
    style="position: fixed; top: 0; z-index: 3000"
  />
  <div :class="auth ? 'welcome' : 'shell'">
    <aside>
      <div class="brand"><BookOpen :size="32" /> Фолиант</div>
      <template v-if="!auth">
        <nav>
          <template v-for="[key, title, icon] in menu" :key="key"
            ><router-link
              v-if="session.user?.is_employee || key === 'books'"
              :to="'/' + key"
              ><component :is="icon" />{{ title }}</router-link
            ></template
          >
        </nav>
        <footer v-if="session.user">
          <router-link to="/profile"
            ><UserRound />{{ session.user.username }}</router-link
          ><button @click="logout"><LogOut /> Выйти</button>
        </footer>
        <router-link v-else to="/login"><UserRound /> Войти</router-link>
      </template>
      <template v-else
        ><div class="art"><img src="./shelf.svg" alt="" /></div>
        <div class="caption">
          Библиотечная система <span>ИТМО</span>
        </div></template
      >
    </aside>
    <main><router-view :key="route.params.section" /></main>
  </div>
  <v-snackbar
    :model-value="!!session.message"
    @update:model-value="session.message = ''"
    :timeout="4500"
    >{{ session.message }}</v-snackbar
  >
</template>

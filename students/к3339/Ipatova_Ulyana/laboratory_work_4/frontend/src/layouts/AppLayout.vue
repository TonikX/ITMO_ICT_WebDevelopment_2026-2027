<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useDisplay } from 'vuetify'

const route = useRoute()
const { mobile } = useDisplay()
const drawer = ref(null)
const openedGroups = ref([])

const mainLinks = [
  { path: '/drivers', label: 'Водители' },
  { path: '/buses', label: 'Автобусы' },
  { path: '/routes', label: 'Маршруты' },
]
const workLinks = [
  { path: '/work/shifts', label: 'Рабочие смены' },
  { path: '/work/assignments', label: 'Закрепления и история' },
  { path: '/work/not-on-line', label: 'Невыходы на линию' },
]
const lastLinks = [
  { path: '/reports', label: 'Отчётность и статистика' },
  { path: '/account', label: 'Личный кабинет' },
]

watch(() => route.path, function openCurrentGroup(path) {
  if (path.startsWith('/work/')) {
    openedGroups.value = ['work']
  }
}, { immediate: true })

function toggleDrawer() {
  drawer.value = !drawer.value
}
</script>

<template>
  <v-navigation-drawer
    id="main-navigation"
    v-model="drawer"
    width="272"
    color="surface"
    tag="nav"
    aria-label="Разделы автопарка"
  >
    <div class="brand">
      <div class="brand-name">Автопарк</div>
      <div class="text-muted">Панель диспетчера</div>
    </div>

    <v-list v-model:opened="openedGroups" class="navigation-list" density="comfortable">
      <v-list-item
        v-for="item in mainLinks"
        :key="item.path"
        :to="item.path"
        :title="item.label"
        exact
        active-class="navigation-active"
        rounded="lg"
      />

      <v-list-group value="work" fluid>
        <template #activator="{ props }">
          <v-list-item
            v-bind="props"
            :class="{ 'navigation-group-active': route.path.startsWith('/work/') }"
            :aria-expanded="openedGroups.includes('work')"
            title="График работы и назначения"
            rounded="lg"
          />
        </template>
        <v-list-item
          v-for="item in workLinks"
          :key="item.path"
          :to="item.path"
          :title="item.label"
          exact
          active-class="navigation-active"
          rounded="lg"
        />
      </v-list-group>

      <v-list-item
        v-for="item in lastLinks"
        :key="item.path"
        :to="item.path"
        :title="item.label"
        exact
        active-class="navigation-active"
        rounded="lg"
      />
    </v-list>
  </v-navigation-drawer>

  <v-app-bar color="surface" elevation="0" class="top-bar">
    <v-btn
      v-if="mobile"
      variant="text"
      aria-controls="main-navigation"
      :aria-expanded="Boolean(drawer)"
      @click="toggleDrawer"
    >
      Меню
    </v-btn>
    <v-app-bar-title>
      <span class="page-title">Автобусный парк</span>
    </v-app-bar-title>
    <v-btn v-if="!mobile" to="/account" variant="text" color="primary" class="mr-4">
      Личный кабинет
    </v-btn>
  </v-app-bar>

  <v-main>
    <div class="workspace">
      <h1 class="page-title mb-4">{{ route.meta.title }}</h1>
      <router-view />
    </div>
  </v-main>
</template>

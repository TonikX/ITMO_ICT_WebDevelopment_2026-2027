<template>
  <v-navigation-drawer :model-value="modelValue" :permanent="!mobile" :temporary="mobile" width="276" color="white" @update:model-value="emit('update:modelValue', $event)">
    <div class="brand d-flex align-center ga-3 px-5 py-6"><v-avatar color="primary" rounded="lg" size="42"><v-icon icon="mdi-paw" color="white" size="25"/></v-avatar><div><div class="text-subtitle-1 font-weight-bold">ZooCare</div><div class="text-caption text-medium-emphasis">Management system</div></div></div>
    <v-divider/>
    <div class="px-4 pt-4 pb-2 text-overline text-medium-emphasis">РАБОЧЕЕ ПРОСТРАНСТВО</div>
    <v-list nav density="comfortable" class="px-3">
      <v-list-item v-for="item in primary" :key="item.to" :to="item.to" :prepend-icon="item.icon" :title="item.title" color="primary" rounded="lg" @click="closeOnMobile"/>
      <v-divider class="my-2"/>
      <div class="px-3 py-2 text-overline text-medium-emphasis">УПРАВЛЕНИЕ</div>
      <v-list-item v-for="item in business" :key="item.to" :to="item.to" :prepend-icon="item.icon" :title="item.title" color="primary" rounded="lg" @click="closeOnMobile"/>
      <v-divider class="my-2"/>
      <template v-if="auth.user?.role === 'Admin'">
        <div class="px-3 py-2 text-overline text-medium-emphasis">АДМИНИСТРИРОВАНИЕ</div>
        <v-list-item to="/admin/users" prepend-icon="mdi-account-cog-outline" title="Управление пользователями" color="primary" rounded="lg" @click="closeOnMobile"/>
        <v-list-item to="/admin/settings" prepend-icon="mdi-cog-outline" title="Настройки системы" color="primary" rounded="lg" @click="closeOnMobile"/>
      </template>
      <v-divider class="my-2"/>
      <v-list-item to="/analytics" prepend-icon="mdi-chart-box-outline" title="Аналитика и отчёты" color="primary" rounded="lg" @click="closeOnMobile"/>
    </v-list>
    <template #append><div class="pa-4"><v-card color="blue-grey-lighten-5" rounded="lg" flat><v-card-text class="d-flex align-center ga-3"><v-avatar color="blue-grey-lighten-3" size="38"><v-icon icon="mdi-shield-account"/></v-avatar><div><div class="text-body-2 font-weight-medium">ZooCare</div><div class="text-caption text-medium-emphasis">Система управления зоопарком</div></div></v-card-text></v-card></div></template>
  </v-navigation-drawer>
</template>
<script setup lang="ts">
import { useDisplay } from 'vuetify'
import { useAuthStore } from '@/stores/auth'
const auth = useAuthStore()
withDefaults(defineProps<{ modelValue: boolean }>(), { modelValue: false })
const emit = defineEmits<{ 'update:modelValue': [value: boolean] }>()
const { mobile } = useDisplay()
const primary = [
  { title: 'Панель управления', icon: 'mdi-view-dashboard-outline', to: '/' },
  { title: 'Учётная запись', icon: 'mdi-account-circle-outline', to: '/account' },
  { title: 'Животные', icon: 'mdi-paw-outline', to: '/animals' },
]
const business = [
  { title: 'Справочники', icon: 'mdi-book-multiple-outline', to: '/directories' },
  { title: 'Структура зоопарка и размещение', icon: 'mdi-office-building-outline', to: '/zoo-structure' },
  { title: 'Сотрудники', icon: 'mdi-account-group-outline', to: '/staff' },
  { title: 'Приобретение и аренда', icon: 'mdi-handshake-outline', to: '/acquisitions-rentals' },
]
function closeOnMobile() { if (mobile.value) emit('update:modelValue', false) }
</script>

<template>
  <v-app>
    <router-view />

    <v-snackbar
      v-model="notify.visible"
      :color="notify.color"
      :timeout="notify.timeout"
      location="bottom right"
      multi-line
    >
      {{ notify.text }}
      <template #actions>
        <v-btn
          variant="text"
          icon="mdi-close"
          size="small"
          @click="notify.visible = false"
        />
      </template>
    </v-snackbar>
  </v-app>
</template>

<script setup>
/**
 * Корневой компонент приложения: монтирует активный маршрут и глобальный snackbar.
 */
import { useNotifyStore } from './stores/notify'

const notify = useNotifyStore()
</script>

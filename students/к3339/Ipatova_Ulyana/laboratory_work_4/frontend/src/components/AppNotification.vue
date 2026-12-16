<script setup>
import { useNotificationStore } from '../stores/notification.js'

const notification = useNotificationStore()
</script>

<template>
  <v-snackbar
    v-model="notification.visible"
    :color="notification.color"
    :timeout="4500"
  >
    {{ notification.message }}

    <template #actions>
      <v-btn variant="text" @click="notification.close">Закрыть</v-btn>
    </template>
  </v-snackbar>
</template>

<script setup>
import { ref } from 'vue'
import { Eye, EyeOff } from '@lucide/vue'

const value = defineModel({ type: String, required: true })
const visible = ref(false)
</script>

<template>
  <v-text-field v-model="value" :type="visible ? 'text' : 'password'">
    <template #append-inner>
      <button type="button" class="password-toggle" :aria-label="visible ? 'Скрыть пароль' : 'Показать пароль'"
        @mousedown.prevent @click="visible = !visible">
        <EyeOff v-if="visible" :size="19" aria-hidden="true" />
        <Eye v-else :size="19" aria-hidden="true" />
      </button>
    </template>
  </v-text-field>
</template>

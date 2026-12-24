<script setup lang="ts">
import type { ApiError } from '@/types/api'
import ErrorAlert from './ErrorAlert.vue'

const open = defineModel<boolean>({ required: true })
defineProps<{ name: string; loading: boolean; error: ApiError | null }>()
defineEmits<{ confirm: [] }>()
</script>

<template>
  <v-dialog v-model="open" :persistent="loading" max-width="460" aria-labelledby="delete-title">
    <v-card>
      <v-card-title id="delete-title">Удалить запись?</v-card-title>
      <v-card-text>
        <ErrorAlert :error="error" include-fields />
        Запись «{{ name }}» будет удалена.
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn :disabled="loading" @click="open = false">Отмена</v-btn>
        <v-btn
          color="error"
          variant="flat"
          :loading="loading"
          :disabled="loading"
          @click="$emit('confirm')"
          >Удалить запись</v-btn
        >
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

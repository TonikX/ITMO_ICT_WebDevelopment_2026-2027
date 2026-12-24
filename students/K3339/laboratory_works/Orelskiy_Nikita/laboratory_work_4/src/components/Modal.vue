<script setup>
import { mdiClose } from '@mdi/js'
defineProps({ title: String, submit: String, busy: Boolean, error: String, danger: Boolean })
defineEmits(['close', 'save'])
</script>

<template>
  <v-dialog :model-value="true" :persistent="busy" max-width="680" @update:model-value="$emit('close')">
    <form class="modal stack" @submit.prevent="$emit('save')">
      <div class="toolbar">
        <h2>{{ title }}</h2>
        <v-btn :icon="mdiClose" size="small" variant="text" aria-label="Закрыть" :disabled="busy" @click="$emit('close')"/>
      </div>
      <slot />
      <v-alert v-if="error" type="error">{{ error }}</v-alert>
      <div class="actions">
        <v-btn variant="text" :disabled="busy" @click="$emit('close')">Закрыть</v-btn>
        <v-btn :color="danger ? 'error' : 'primary'" type="submit" :loading="busy">{{ submit }}</v-btn>
      </div>
    </form>
  </v-dialog>
</template>

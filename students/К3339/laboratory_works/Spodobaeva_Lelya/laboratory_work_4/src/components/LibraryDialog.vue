<script>
import { VDialog, VSpacer } from 'vuetify/components'

export default {
  components: { VDialog, VSpacer },
  props: {
    title: { type: String, required: true },
    confirm: { type: String, default: '' },
    error: { type: String, default: '' },
    saving: Boolean,
    danger: Boolean,
    width: { type: Number, default: 600 },
  },
  emits: ['close', 'submit'],
  methods: {
    async submit(event) {
      const { valid } = await event
      if (valid && !this.saving) this.$emit('submit')
    },
  },
}
</script>

<template>
  <v-dialog :model-value="true" :max-width="width" :persistent="saving" :aria-label="title"
    @update:model-value="value => { if (!value) $emit('close') }">
    <v-card rounded="lg">
      <v-card-title class="catalog-dialog-title">{{ title }}</v-card-title>
      <v-form novalidate validate-on="submit lazy" @submit.prevent="submit">
        <v-card-text class="catalog-dialog-body">
          <v-alert v-if="error" type="error" variant="tonal" role="alert" class="mb-4">{{ error }}</v-alert>
          <slot />
        </v-card-text>
        <v-card-actions class="catalog-dialog-actions">
          <slot name="actions" />
          <v-spacer />
          <v-btn class="action" variant="text" :disabled="saving" @click="$emit('close')">
            {{ confirm ? 'Отмена' : 'Закрыть' }}
          </v-btn>
          <v-btn v-if="confirm" class="action" variant="flat" type="submit"
            :color="danger ? 'error' : 'primary'" :loading="saving" :disabled="saving">
            {{ confirm }}
          </v-btn>
        </v-card-actions>
      </v-form>
    </v-card>
  </v-dialog>
</template>

<template>
  <v-dialog :model-value="modelValue" max-width="560" @update:model-value="$emit('update:modelValue', $event)">
    <v-card :title="title">
      <v-card-text>
        <v-form ref="form" @submit.prevent="save">
          <slot />
          <v-alert v-if="error" type="error" variant="tonal" class="mt-2">{{ error }}</v-alert>
          <!-- Скрытая кнопка, чтобы Enter в поле отправлял форму -->
          <button type="submit" hidden />
        </v-form>
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="$emit('update:modelValue', false)">Отмена</v-btn>
        <v-btn :color="color" variant="flat" :loading="loading" @click="save">{{ saveText }}</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script>
// Диалог с формой: проверяет правила полей и отправляет событие save.
export default {
  name: 'FormDialog',
  props: {
    modelValue: { type: Boolean, default: false },
    title: { type: String, required: true },
    loading: { type: Boolean, default: false },
    error: { type: String, default: '' },
    saveText: { type: String, default: 'Сохранить' },
    color: { type: String, default: 'primary' },
  },
  emits: ['update:modelValue', 'save'],
  methods: {
    async save() {
      const { valid } = await this.$refs.form.validate()
      if (valid) this.$emit('save')
    },
  },
}
</script>

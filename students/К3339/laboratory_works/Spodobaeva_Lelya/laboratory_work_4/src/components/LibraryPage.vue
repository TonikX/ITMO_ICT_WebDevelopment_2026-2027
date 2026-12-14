<script>
export default {
  props: {
    title: { type: String, required: true },
    loading: Boolean,
    error: { type: String, default: '' },
    notice: { type: String, default: '' },
  },
  emits: ['retry', 'dismiss'],
}
</script>

<template>
  <section :aria-label="title">
    <div class="catalog-heading">
      <h1 class="page-title">{{ title }}</h1>
      <div v-if="!error && !loading" class="catalog-actions"><slot name="actions" /></div>
    </div>

    <v-alert v-if="notice" type="success" variant="tonal" role="status" closable class="mb-4" @click:close="$emit('dismiss')">
      {{ notice }}
    </v-alert>
    <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка данных" />
    <v-alert v-else-if="error" type="error" variant="tonal" role="alert">
      {{ error }}
      <template #append>
        <v-btn class="action" variant="text" @click="$emit('retry')">Повторить</v-btn>
      </template>
    </v-alert>
    <slot v-else />
  </section>
</template>

<template>
  <v-text-field v-model="d.title" label="Название" :rules="[required]" :error-messages="e.title" />
  <v-autocomplete
    v-model="d.authors"
    :items="library.authors"
    item-title="full_name"
    item-value="id"
    label="Авторы"
    multiple
    chips
    closable-chips
    :rules="[(v) => (v && v.length > 0) || 'Укажите хотя бы одного автора']"
    :error-messages="e.authors"
  />
  <v-row dense>
    <v-col cols="12" sm="6">
      <v-select v-model="d.publisher" :items="library.publishers" item-title="name" item-value="id" label="Издательство" :rules="[required]" :error-messages="e.publisher" />
    </v-col>
    <v-col cols="12" sm="6">
      <v-select v-model="d.section" :items="library.sections" item-title="name" item-value="id" label="Раздел" :rules="[required]" :error-messages="e.section" />
    </v-col>
    <v-col cols="12" sm="6">
      <v-text-field v-model.number="d.publication_year" label="Год издания" type="number" :rules="[required]" :error-messages="e.publication_year" />
    </v-col>
    <v-col cols="12" sm="6">
      <v-text-field v-model="d.cipher" label="Шифр" hint="Изменение шифра — переклассификация" :rules="[required]" :error-messages="e.cipher" />
    </v-col>
  </v-row>
</template>

<script setup>
import { computed } from 'vue'
import { required } from '@/composables/useForm'
import { useLibraryStore } from '@/stores/library'

const props = defineProps({ form: { type: Object, required: true } })
const library = useLibraryStore()
const d = computed(() => props.form.data.value)
const e = computed(() => props.form.errors.value)
</script>

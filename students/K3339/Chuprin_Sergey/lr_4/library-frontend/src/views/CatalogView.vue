<script setup>
import { ref, computed } from 'vue'
import CrudTable from '../components/CrudTable.vue'

const activeTab = ref('books')

// настройки разных таблиц, будем их передавать в CrudTable
const configs = {
  books: {
    title: 'Каталог книг',
    endpoint: 'api/books/',
    fields: [
      {
        key: 'name',
        label: 'Название',
      },
      {
        key: 'code',
        label: 'Код книги',
      },
      {
        key: 'year_of_publication',
        label: 'Год издания',
        type: 'number',
        min: 1400,
        max: 2026,
      },
      {
        key: 'publisher',
        label: 'Издательство',
        source: 'api/publishers/',
      },
      {
        key: 'authors',
        label: 'Авторы',
        source: 'api/authors/',
        multiple: true,
      },
      {
        key: 'category',
        label: 'Категории',
        source: 'api/categories/',
        multiple: true,
      },
    ],
  },

  authors: {
    title: 'Авторы',
    endpoint: 'api/authors/',
    fields: [
      {
        key: 'name',
        label: 'Имя автора',
      },
    ],
  },

  publishers: {
    title: 'Издательства',
    endpoint: 'api/publishers/',
    fields: [
      {
        key: 'name',
        label: 'Название',
      },
      {
        key: 'description',
        label: 'Описание',
        type: 'textarea',
      },
    ],
  },

  categories: {
    title: 'Категории',
    endpoint: 'api/categories/',
    fields: [
      {
        key: 'name',
        label: 'Название',
      },
    ],
  },
}

const currentConfig = computed(() => {
  return configs[activeTab.value]
})
</script>

<template>
  <v-container fluid>
    <h1 class="mb-4">Каталог библиотеки</h1>

    <v-tabs
      v-model="activeTab"
      color="primary"
      class="mb-4"
    >
      <v-tab value="books">Книги</v-tab>
      <v-tab value="authors">Авторы</v-tab>
      <v-tab value="publishers">Издательства</v-tab>
      <v-tab value="categories">Категории</v-tab>
    </v-tabs>

    <CrudTable
      :key="activeTab"
      :title="currentConfig.title"
      :endpoint="currentConfig.endpoint"
      :fields="currentConfig.fields"
    />
  </v-container>
</template>

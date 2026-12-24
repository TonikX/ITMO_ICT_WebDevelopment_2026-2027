<script setup lang="ts">
const sections = [
  {
    title: 'Издательство',
    links: [
      { to: '/authors', label: 'Авторы' },
      { to: '/employees', label: 'Сотрудники' },
      { to: '/contracts', label: 'Контракты' },
      { to: '/books', label: 'Книги' },
    ],
  },
  {
    title: 'Продажи',
    links: [
      { to: '/customers', label: 'Заказчики' },
      { to: '/orders', label: 'Заказы' },
      { to: '/financial-transactions', label: 'Финансовые транзакции' },
    ],
  },
  { title: 'Аналитика', links: [{ to: '/reports', label: 'Отчёты' }] },
]
</script>

<template>
  <nav class="navigation" aria-label="Разделы типографии">
    <div v-for="section in sections" :key="section.title" class="nav-group">
      <p class="nav-heading">{{ section.title }}</p>
      <RouterLink v-for="link in section.links" :key="link.to" :to="link.to" class="nav-link">{{
        link.label
      }}</RouterLink>
    </div>
  </nav>
</template>

<script setup>
defineProps({ animals: { type: Array, required: true }, loading: { type: Boolean, default: false } });
</script>

<template>
  <section class="card">
    <h2>Животные</h2>
    <p v-if="loading" class="muted" aria-live="polite">Обновляю список…</p>
    <p v-else-if="!animals.length" class="muted">Пока животных нет.</p>
    <ul v-else class="animal-list">
      <li v-for="animal in animals" :key="animal.id">
        <strong>{{ animal.name }}</strong><span>{{ animal.kind }} · {{ animal.birth_date }}</span>
      </li>
    </ul>
  </section>
</template>

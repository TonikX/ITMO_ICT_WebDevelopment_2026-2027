<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import TutorialSummary from '../components/TutorialSummary.vue'

const title = 'Задачи по Vue'
const muted = ref(false)
const draft = ref('')
const draftInput = ref(null)
const hideDone = ref(false)
const tasks = ref([{ id: 1, title: 'Создать компонент', done: false }])
let nextId = 2
const visibleTasks = computed(() => hideDone.value ? tasks.value.filter(task => !task.done) : tasks.value)
const remaining = computed(() => tasks.value.filter(task => !task.done).length)
const status = ref('Задачи готовы к редактированию.')

onMounted(() => draftInput.value.focus())
watch(remaining, count => {
  status.value = count ? 'Список обновлён.' : 'Все задачи выполнены.'
})

function add() {
  if (!draft.value) return
  tasks.value.push({ id: nextId++, title: draft.value, done: false })
  draft.value = ''
  draftInput.value.focus()
}

function remove(task) {
  tasks.value = tasks.value.filter(item => item.id !== task.id)
}
</script>

<template>
  <h1 :class="{ muted }">{{ title }}</h1>
  <button type="button" @click="muted = !muted">Изменить цвет заголовка</button>
  <form class="task-form" @submit.prevent="add">
    <label>Новая задача <input ref="draftInput" v-model.trim="draft" required></label>
    <button :disabled="!draft">Добавить</button>
  </form>
  <ul v-if="visibleTasks.length">
    <li v-for="task in visibleTasks" :key="task.id">
      <label class="check">
        <input v-model="task.done" type="checkbox">
        <span>{{ task.title }}</span>
      </label>
      <button type="button" @click="remove(task)">Удалить</button>
    </li>
  </ul>
  <p v-else>В этом списке нет задач.</p>
  <tutorial-summary :remaining="remaining" @toggle="hideDone = !hideDone">
    {{ status }}
  </tutorial-summary>
</template>

<style scoped>
.muted { color: #53607e; }
.task-form { margin-top: 16px; }
.check { display: inline-flex; gap: 6px; margin-right: 8px; }
</style>

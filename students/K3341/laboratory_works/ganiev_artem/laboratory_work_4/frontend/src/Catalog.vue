<script setup>
import { onMounted, onUnmounted, reactive, ref } from 'vue';
import { api, referenceList } from './api';

const emit = defineEmits(['book']);
const filters = reactive({ q: '', building: '', feature: '', seats: '' });
const applied = ref({ ...filters });
const buildings = ref([]);
const features = ref([]);
const rooms = ref([]);
const count = ref(0);
const page = ref(1);
const pageCount = ref(1);
const busy = ref(false);
const error = ref('');
const selected = ref(null);
let catalogRequest;

async function load(nextPage = 1) {
    catalogRequest?.abort();
    const controller = new AbortController();
    catalogRequest = controller;
    busy.value = true;
    error.value = '';
    selected.value = null;
    try {
        const result = await api('rooms/', {
            params: { ...applied.value, page: nextPage },
            signal: controller.signal,
        });
        if (controller.signal.aborted) return;
        rooms.value = result.results;
        count.value = result.count;
        page.value = nextPage;
        // A non-final DRF page contains a full page of results.
        pageCount.value = result.next ? Math.ceil(result.count / result.results.length) : nextPage;
    } catch (problem) {
        if (!controller.signal.aborted) {
            error.value = problem.message;
            rooms.value = [];
            count.value = 0;
            page.value = 1;
            pageCount.value = 1;
        }
    } finally {
        if (!controller.signal.aborted) busy.value = false;
    }
}

function search() {
    applied.value = { ...filters };
    load();
}

function reset() {
    Object.assign(filters, { q: '', building: '', feature: '', seats: '' });
    search();
}

onMounted(async () => {
    await load();
    try {
        [buildings.value, features.value] = await Promise.all([referenceList('buildings/'), referenceList('features/')]);
    } catch (problem) {
        if (!error.value) error.value = problem.message;
    }
});
onUnmounted(() => catalogRequest?.abort());
</script>

<template>
    <h1 class="catalog-title">Каталог аудиторий</h1>
    <div class="catalog-layout">
        <form class="catalog-filters" aria-label="Фильтры каталога" @submit.prevent="search">
            <label>Поиск<input v-model.trim="filters.q" type="search" maxlength="100"></label>
            <label>Корпус<select v-model="filters.building">
                <option value="">Все</option>
                <option v-for="building in buildings" :key="building.id" :value="building.id">{{ building.name }}</option>
            </select></label>
            <label>Оснащение<select v-model="filters.feature">
                <option value="">Любое</option>
                <option v-for="feature in features" :key="feature.id" :value="feature.id">{{ feature.name }}</option>
            </select></label>
            <label>Минимум мест<input v-model.number="filters.seats" type="number" min="1" max="500"></label>
            <div class="actions">
                <v-btn type="submit" color="primary" variant="flat" :disabled="busy">Найти</v-btn>
                <v-btn type="button" variant="text" @click="reset">Сбросить</v-btn>
            </div>
        </form>
        <section class="catalog-results" aria-label="Результаты поиска">
            <v-alert v-if="error" class="feedback" type="error" variant="tonal" :icon="false" role="alert">{{ error }}</v-alert>
            <p class="count" role="status">{{ busy ? 'Загружаем аудитории…' : 'Найдено аудиторий: ' + count }}</p>
            <div v-if="!busy" class="room-list">
                <div v-if="rooms.length" class="room-columns" aria-hidden="true">
                    <span>№</span><span>Аудитория</span><span>Оснащение</span><span>Места</span>
                </div>
                <article v-for="room in rooms" :key="room.id" class="room-row">
                    <p class="room-code">{{ room.code }}</p>
                    <div class="room-name">
                        <h2><button type="button" class="link" :aria-expanded="selected?.id === room.id" @click="selected = selected?.id === room.id ? null : room">{{ room.name }} <span class="room-arrow" aria-hidden="true">→</span></button></h2>
                        <p>{{ room.building.name }}</p>
                    </div>
                    <ul class="equipment" aria-label="Оснащение">
                        <li v-for="item in room.features" :key="item.id">{{ item.name }}</li>
                    </ul>
                    <p class="capacity">Мест: {{ room.capacity }}</p>
                    <div v-if="selected?.id === room.id" class="room-expanded">
                        <p>{{ room.building.address }}</p>
                        <p v-if="room.description">{{ room.description }}</p>
                        <v-btn color="primary" @click="emit('book', room)">Забронировать</v-btn>
                    </div>
                </article>
                <p v-if="!rooms.length && !error" class="catalog-empty">По этим фильтрам аудиторий нет. Попробуйте изменить условия поиска.</p>
            </div>
            <nav v-if="pageCount > 1" class="pagination" aria-label="Страницы каталога">
                <button v-if="page > 1" type="button" class="link" :disabled="busy" @click="load(page - 1)">Назад</button>
                <span aria-current="page">{{ page }} из {{ pageCount }}</span>
                <button v-if="page < pageCount" type="button" class="link" :disabled="busy" @click="load(page + 1)">Вперёд</button>
            </nav>
        </section>
    </div>
</template>

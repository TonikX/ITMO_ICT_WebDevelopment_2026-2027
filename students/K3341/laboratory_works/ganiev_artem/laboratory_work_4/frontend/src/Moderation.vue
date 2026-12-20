<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { api } from './api';
import { formatDay } from './booking-display';

const bookings = ref([]);
const page = ref(1);
const hasMore = ref(false);
const loading = ref(false);
const saving = ref(false);
const loadingReports = ref(false);
const error = ref('');
const message = ref('');
const reportError = ref('');
const period = reactive({ start: '', end: '' });
const reports = ref(null);
const labels = { pending: 'На рассмотрении', approved: 'Подтверждена', rejected: 'Отклонена' };

const tables = computed(() => {
    if (!reports.value) return [];
    const { rooms, days, buildings } = reports.value;
    return [
        { label: 'По аудиториям', rows: rooms.results.map((row) => ({
            ...row, key: row.room_id, label: row.room__building__name + ' · ' + row.room__code,
        })) },
        { label: 'По дням', rows: days.results.map((row) => ({ ...row, key: row.day, label: formatDay(row.day) })) },
        { label: 'По корпусам', rows: buildings.results.map((row) => ({
            ...row, key: row.room__building_id, label: row.room__building__name,
        })) },
    ];
});

async function load(next = 1) {
    loading.value = true;
    try {
        const payload = await api('staff/bookings/', { params: { page: next } });
        bookings.value = payload.results;
        hasMore.value = Boolean(payload.next);
        page.value = next;
    } catch (problem) {
        error.value = problem.message;
    } finally {
        loading.value = false;
    }
}

async function loadReports() {
    loadingReports.value = true;
    reportError.value = '';
    try {
        const params = { ...period };
        const [status, rooms, days, buildings] = await Promise.all(
            ['by-status', 'by-room', 'by-day', 'by-building'].map((name) => api('stats/' + name + '/', { params }))
        );
        reports.value = { status, rooms, days, buildings };
    } catch (problem) {
        reports.value = null;
        reportError.value = problem.message;
    } finally {
        loadingReports.value = false;
    }
}

async function decide(id, status) {
    if (saving.value) return;
    saving.value = true;
    error.value = '';
    message.value = '';
    try {
        const response = await api('staff/bookings/' + id + '/decide/', { method: 'POST', data: { status } });
        message.value = 'Решение сохранено · ' + response.status_label;
        await Promise.all([load(page.value), loadReports()]);
    } catch (problem) {
        error.value = problem.message;
        await load(page.value);
    } finally {
        saving.value = false;
    }
}

onMounted(() => Promise.all([load(), loadReports()]));
</script>

<template>
    <h1>Модерация бронирований</h1>
    <v-alert v-if="error" class="feedback" type="error" variant="tonal" :icon="false" role="alert">{{ error }}</v-alert>
    <v-alert v-if="message" class="feedback" type="success" variant="tonal" :icon="false" role="status">{{ message }}</v-alert>
    <p v-if="loading" role="status">Загружаем очередь…</p>
    <div v-else-if="bookings.length" class="table-scroll">
        <table aria-label="Очередь заявок">
            <thead><tr><th scope="col">Аудитория</th><th scope="col">Время</th><th scope="col">Заявитель</th><th scope="col">Цель</th><th scope="col">Статус</th><th scope="col">Действия</th></tr></thead>
            <tbody>
                <tr v-for="item in bookings" :key="item.id">
                    <td>{{ item.room.code }} {{ item.room.name }}</td>
                    <td>{{ formatDay(item.day) }}<br>{{ item.slot_label }}</td>
                    <td>{{ item.applicant }}</td>
                    <td>{{ item.purpose }}</td>
                    <td>{{ item.status_label }}</td>
                    <td>
                        <div v-if="item.status === 'pending'" class="actions">
                            <v-btn color="primary" size="small" :disabled="saving" @click="decide(item.id, 'approved')">Подтвердить</v-btn>
                            <v-btn variant="text" size="small" :disabled="saving" @click="decide(item.id, 'rejected')">Отклонить</v-btn>
                        </div>
                        <span v-else>—</span>
                    </td>
                </tr>
            </tbody>
        </table>
    </div>
    <p v-else-if="!error">Заявок пока нет.</p>
    <nav v-if="hasMore || page > 1" class="pagination" aria-label="Страницы очереди">
        <v-btn variant="text" :disabled="loading || page === 1" @click="load(page - 1)">Назад</v-btn>
        <span>Страница {{ page }}</span>
        <v-btn variant="text" :disabled="loading || !hasMore" @click="load(page + 1)">Вперёд</v-btn>
    </nav>
    <section class="reports">
        <h2>Статистика бронирований</h2>
        <form class="report-filter" @submit.prevent="loadReports">
            <label>Начало<input v-model="period.start" type="date"></label>
            <label>Конец<input v-model="period.end" type="date"></label>
            <v-btn type="submit" color="primary" :disabled="loadingReports || saving">Показать</v-btn>
        </form>
        <v-alert v-if="reportError" class="feedback" type="error" variant="tonal" :icon="false" role="alert">{{ reportError }}</v-alert>
        <p v-if="loadingReports" role="status">Готовим отчёты…</p>
        <div v-else-if="reports">
            <p class="count">{{ formatDay(reports.status.start) }} — {{ formatDay(reports.status.end) }}</p>
            <dl class="status-totals" aria-label="Заявки по статусам">
                <div v-for="(number, status) in reports.status.results" :key="status">
                    <dt>{{ labels[status] }}</dt><dd>{{ number }}</dd>
                </div>
            </dl>
            <div class="report-grid">
                <section v-for="item in tables" :key="item.label">
                    <h3>{{ item.label }}</h3>
                    <div v-if="item.rows.length" class="table-scroll">
                        <table :aria-label="item.label">
                            <thead><tr><th scope="col">Группа</th><th scope="col">Все</th><th scope="col">Подтв.</th></tr></thead>
                            <tbody>
                                <tr v-for="row in item.rows" :key="row.key">
                                    <td>{{ row.label }}</td><td>{{ row.applications }}</td><td>{{ row.approved }}</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                    <p v-else>За выбранный период заявок нет.</p>
                </section>
            </div>
        </div>
    </section>
</template>

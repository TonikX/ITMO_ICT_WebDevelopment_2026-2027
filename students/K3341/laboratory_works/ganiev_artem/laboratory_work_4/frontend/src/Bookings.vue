<script setup>
import { onMounted, reactive, ref } from 'vue';
import { api, referenceList } from './api';
import { campusDay, formatDay, formatSlot, slots } from './booking-display';

const props = defineProps({ selected: Object });
const bookings = ref([]);
const rooms = ref([]);
const page = ref(1);
const hasMore = ref(false);
const busy = ref(false);
const saving = ref(false);
const editor = ref(false);
const editing = ref(null);
const confirmation = ref(null);
const error = ref('');
const message = ref('');
const draft = reactive({ room_id: '', day: campusDay(), slot: '', purpose: '' });

function open(booking = null, room = null) {
    error.value = '';
    message.value = '';
    confirmation.value = null;
    editing.value = booking?.id ?? null;
    Object.assign(draft, {
        room_id: booking?.room.id ?? room?.id ?? '',
        day: booking?.day ?? campusDay(),
        slot: booking?.slot ?? '',
        purpose: booking?.purpose ?? '',
    });
    editor.value = true;
}

async function load(next = 1) {
    busy.value = true;
    try {
        const payload = await api('bookings/', { params: { page: next } });
        bookings.value = payload.results;
        hasMore.value = Boolean(payload.next);
        page.value = next;
    } catch (problem) {
        error.value = problem.message;
    } finally {
        busy.value = false;
    }
}

async function save() {
    if (saving.value) return;
    saving.value = true;
    error.value = '';
    message.value = '';
    try {
        const path = editing.value ? 'bookings/' + editing.value + '/' : 'bookings/';
        await api(path, { method: editing.value ? 'PATCH' : 'POST', data: { ...draft } });
        editor.value = false;
        message.value = 'Заявка отправлена на рассмотрение.';
        await load();
    } catch (problem) {
        error.value = problem.message;
    } finally {
        saving.value = false;
    }
}

async function remove(id) {
    if (saving.value) return;
    saving.value = true;
    error.value = '';
    message.value = '';
    try {
        await api('bookings/' + id + '/', { method: 'DELETE' });
        confirmation.value = null;
        message.value = 'Заявка удалена.';
        await load(bookings.value.length === 1 && page.value > 1 ? page.value - 1 : page.value);
    } catch (problem) {
        error.value = problem.message;
    } finally {
        saving.value = false;
    }
}

onMounted(async () => {
    if (props.selected) open(null, props.selected);
    await load();
    try {
        rooms.value = await referenceList('rooms/');
    } catch (problem) {
        error.value = problem.message;
    }
});
</script>

<template>
    <h1>Мои заявки</h1>
    <v-alert v-if="error" class="feedback" type="error" variant="tonal" :icon="false" role="alert">{{ error }}</v-alert>
    <v-alert v-if="message" class="feedback" type="success" variant="tonal" :icon="false" role="status">{{ message }}</v-alert>
    <v-btn v-if="!editor" color="primary" @click="open()">Создать заявку</v-btn>
    <form v-else class="edit-form" @submit.prevent="save">
        <h2>{{ editing ? 'Изменение бронирования' : 'Бронирование аудитории' }}</h2>
        <div>
            <label for="booking-room">Аудитория</label>
            <select id="booking-room" v-model.number="draft.room_id" required>
                <option disabled value="">Выберите аудиторию</option>
                <option v-for="room in rooms" :key="room.id" :value="room.id">{{ room.building.name }} · {{ room.code }} {{ room.name }}</option>
            </select>
        </div>
        <label>Дата<input v-model="draft.day" type="date" :min="campusDay()" required></label>
        <div>
            <label for="booking-slot">Время</label>
            <select id="booking-slot" v-model.number="draft.slot" required>
                <option disabled value="">Выберите время</option>
                <option v-for="hour in slots" :key="hour" :value="hour">{{ formatSlot(hour) }}</option>
            </select>
        </div>
        <label>Цель<input v-model.trim="draft.purpose" maxlength="200" required></label>
        <div class="actions">
            <v-btn type="submit" color="primary" :disabled="saving || rooms.length === 0">Сохранить заявку</v-btn>
            <v-btn type="button" variant="text" :disabled="saving" @click="editor = false">Закрыть форму</v-btn>
        </div>
    </form>
    <p v-if="busy" role="status">Загружаем заявки…</p>
    <div v-else-if="bookings.length" class="table-scroll">
        <table>
            <thead><tr><th scope="col">Аудитория</th><th scope="col">Время</th><th scope="col">Цель</th><th scope="col">Статус</th><th scope="col">Действия</th></tr></thead>
            <tbody>
                <tr v-for="booking in bookings" :key="booking.id">
                    <td>{{ booking.room.code }} {{ booking.room.name }}</td>
                    <td>{{ formatDay(booking.day) }}<br>{{ booking.slot_label }}</td>
                    <td>{{ booking.purpose }}</td>
                    <td>{{ booking.status_label }}</td>
                    <td>
                        <div v-if="confirmation === booking.id" class="actions">
                            <v-btn variant="outlined" color="error" size="small" :disabled="saving" @click="remove(booking.id)">Подтвердить удаление</v-btn>
                            <v-btn variant="text" size="small" :disabled="saving" @click="confirmation = null">Отмена</v-btn>
                        </div>
                        <div v-else class="actions">
                            <v-btn v-if="booking.day >= campusDay()" variant="text" size="small" :disabled="saving" @click="open(booking)">Изменить</v-btn>
                            <v-btn variant="text" size="small" :disabled="saving" @click="confirmation = booking.id">Удалить</v-btn>
                        </div>
                    </td>
                </tr>
            </tbody>
        </table>
    </div>
    <p v-else-if="!error" class="count">Заявок пока нет.</p>
    <nav v-if="hasMore || page > 1" class="pagination" aria-label="Страницы бронирований">
        <v-btn variant="text" :disabled="busy || page === 1" @click="load(page - 1)">Назад</v-btn>
        <span>Страница {{ page }}</span>
        <v-btn variant="text" :disabled="busy || !hasMore" @click="load(page + 1)">Вперёд</v-btn>
    </nav>
</template>

<script setup>
import { ref } from 'vue';
import { api, setToken } from './api';
import Catalog from './Catalog.vue';
import Bookings from './Bookings.vue';
import Account from './Account.vue';
import Moderation from './Moderation.vue';

const current = ref('catalog');
const profile = ref(null);
const chosenRoom = ref(null);
const nextRoom = ref(null);
const sessionVersion = ref(0);
const message = ref('');
const error = ref('');

function go(section) {
    current.value = section;
    message.value = '';
    error.value = '';
    if (section !== 'bookings') chosenRoom.value = null;
}

function book(room) {
    if (profile.value) {
        chosenRoom.value = room;
        go('bookings');
    } else {
        nextRoom.value = room;
        go('account');
        message.value = 'Войдите или зарегистрируйтесь, чтобы отправить заявку.';
    }
}

async function signedIn(authToken, isCurrent) {
    const activeProfile = await api('auth/users/me/', { token: authToken });
    if (!isCurrent()) return;
    sessionVersion.value += 1;
    setToken(authToken);
    profile.value = activeProfile;
    if (nextRoom.value) {
        book(nextRoom.value);
        nextRoom.value = null;
    } else {
        go('catalog');
    }
}

function signedOut(text) {
    sessionVersion.value += 1;
    setToken(null);
    profile.value = null;
    nextRoom.value = null;
    go('account');
    message.value = text;
}

function updateProfile(update, session) {
    if (session === sessionVersion.value && profile.value?.id === update.id) {
        profile.value = update;
    }
}

function passwordChanged(text, session) {
    if (session === sessionVersion.value) signedOut(text);
}

async function logout() {
    const session = sessionVersion.value;
    try {
        await api('auth/token/logout/', { method: 'POST' });
        if (session === sessionVersion.value) signedOut('Вы вышли из аккаунта.');
    } catch (problem) {
        if (session !== sessionVersion.value) return;
        if (problem.status === 401) signedOut('Войдите снова.');
        else error.value = problem.message;
    }
}
</script>

<template>
    <v-app>
        <header class="site-header">
            <div class="shell header-inner">
                <nav aria-label="Основная навигация">
                    <v-btn variant="text" :aria-current="current === 'catalog' ? 'page' : undefined" @click="go('catalog')">Каталог</v-btn>
                    <v-btn v-if="profile" variant="text" :aria-current="current === 'bookings' ? 'page' : undefined" @click="go('bookings')">Мои заявки</v-btn>
                    <v-btn v-if="profile?.is_staff" variant="text" :aria-current="current === 'moderation' ? 'page' : undefined" @click="go('moderation')">Модерация</v-btn>
                    <v-btn variant="text" :aria-current="current === 'account' ? 'page' : undefined" @click="go('account')">{{ profile ? 'Аккаунт' : 'Вход и регистрация' }}</v-btn>
                    <v-btn v-if="profile" variant="text" @click="logout">Выйти</v-btn>
                </nav>
                <button class="brand link" type="button" @click="go('catalog')">Кампус <span>Аудитории</span></button>
            </div>
        </header>
        <main class="shell">
            <v-alert v-if="message" class="feedback" type="info" variant="tonal" :icon="false" role="status">{{ message }}</v-alert>
            <v-alert v-if="error" class="feedback" type="error" variant="tonal" :icon="false" role="alert">{{ error }}</v-alert>
            <Catalog v-if="current === 'catalog'" @book="book" />
            <Bookings v-else-if="current === 'bookings' && profile" :selected="chosenRoom" />
            <Moderation v-else-if="current === 'moderation' && profile?.is_staff" />
            <Account
                v-else-if="current === 'account'"
                :key="profile ? 'account' : 'guest'"
                :profile="profile" :sign-in="signedIn" :session-version="sessionVersion"
                @profile="updateProfile" @signed-out="passwordChanged"
            />
        </main>
    </v-app>
</template>

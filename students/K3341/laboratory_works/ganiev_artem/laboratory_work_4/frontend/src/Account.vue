<script setup>
import { onBeforeUnmount, reactive, ref, watch } from 'vue';
import { api } from './api';

const props = defineProps({ profile: Object, signIn: Function, sessionVersion: Number });
const emit = defineEmits(['profile', 'signed-out']);
const register = ref(false);
const working = ref(false);
const message = ref('');
const error = ref('');
const credentials = reactive({ username: '', password: '', re_password: '' });
const personal = reactive({ first_name: '', last_name: '', email: '' });
const rename = reactive({ new_username: '', current_password: '' });
const password = reactive({ new_password: '', current_password: '' });
let disposed = false;
onBeforeUnmount(() => { disposed = true; });

watch(() => props.profile, (profile) => {
    for (const field of Object.keys(personal)) personal[field] = profile?.[field] ?? '';
}, { immediate: true });

async function perform(work) {
    if (working.value) return;
    const session = props.sessionVersion;
    const isCurrent = () => !disposed && session === props.sessionVersion;
    working.value = true;
    message.value = '';
    error.value = '';
    try {
        await work(isCurrent, session);
    } catch (problem) {
        if (isCurrent()) error.value = problem.message;
    } finally {
        if (isCurrent()) working.value = false;
    }
}

function toggleRegistration() {
    credentials.password = '';
    credentials.re_password = '';
    error.value = '';
    register.value = !register.value;
}

function authenticate() {
    return perform(async (isCurrent) => {
        if (register.value) {
            await api('auth/users/', { method: 'POST', data: { ...credentials } });
            if (!isCurrent()) return;
            register.value = false;
            credentials.re_password = '';
        }
        const { username, password } = credentials;
        const login = await api('auth/token/login/', { method: 'POST', data: { username, password } });
        if (!isCurrent()) return;
        credentials.password = '';
        await props.signIn(login.auth_token, isCurrent);
    });
}

function savePersonal() {
    return perform(async (isCurrent, session) => {
        const update = await api('auth/users/me/', { method: 'PATCH', data: { ...personal } });
        if (!isCurrent()) return;
        emit('profile', update, session);
        message.value = 'Контактные данные сохранены.';
    });
}

function saveUsername() {
    return perform(async (isCurrent, session) => {
        await api('auth/users/set_username/', { method: 'POST', data: { ...rename } });
        if (!isCurrent()) return;
        Object.assign(rename, { new_username: '', current_password: '' });
        const update = await api('auth/users/me/');
        if (!isCurrent()) return;
        emit('profile', update, session);
        message.value = 'Имя для входа изменено.';
    });
}

function savePassword() {
    return perform(async (isCurrent, session) => {
        await api('auth/users/set_password/', { method: 'POST', data: { ...password } });
        if (!isCurrent()) return;
        Object.assign(password, { new_password: '', current_password: '' });
        emit('signed-out', 'Пароль изменён. Войдите с новым паролем.', session);
    });
}
</script>

<template>
    <h1>{{ profile ? 'Аккаунт' : (register ? 'Регистрация' : 'Вход') }}</h1>
    <v-alert v-if="error" class="feedback" type="error" variant="tonal" :icon="false" role="alert">{{ error }}</v-alert>
    <v-alert v-if="message" class="feedback" type="success" variant="tonal" :icon="false" role="status">{{ message }}</v-alert>
    <form v-if="!profile" class="edit-form" @submit.prevent="authenticate">
        <label>Имя для входа<input v-model.trim="credentials.username" autocomplete="username" maxlength="150" required></label>
        <label>Пароль<input v-model="credentials.password" type="password" :autocomplete="register ? 'new-password' : 'current-password'" required></label>
        <label v-if="register">Повторите пароль<input v-model="credentials.re_password" type="password" autocomplete="new-password" required></label>
        <div class="actions">
            <v-btn type="submit" color="primary" :disabled="working">{{ register ? 'Создать аккаунт' : 'Войти' }}</v-btn>
            <v-btn type="button" variant="text" :disabled="working" @click="toggleRegistration">{{ register ? 'У меня есть аккаунт' : 'Зарегистрироваться' }}</v-btn>
        </div>
    </form>
    <div v-else class="account-grid">
        <form class="edit-form" @submit.prevent="savePersonal">
            <h2>Контактные данные</h2>
            <label>Имя<input v-model.trim="personal.first_name" autocomplete="given-name" maxlength="150"></label>
            <label>Фамилия<input v-model.trim="personal.last_name" autocomplete="family-name" maxlength="150"></label>
            <label>Электронная почта<input v-model.trim="personal.email" type="email" autocomplete="email" maxlength="254"></label>
            <v-btn type="submit" color="primary" :disabled="working">Сохранить данные</v-btn>
        </form>
        <form class="edit-form" @submit.prevent="saveUsername">
            <h2>Имя для входа</h2>
            <p>Сейчас: {{ profile.username }}</p>
            <label>Новое имя для входа<input v-model.trim="rename.new_username" autocomplete="username" maxlength="150" required></label>
            <label>Пароль для подтверждения<input v-model="rename.current_password" type="password" autocomplete="current-password" required></label>
            <v-btn type="submit" color="primary" :disabled="working">Изменить имя для входа</v-btn>
        </form>
        <form class="edit-form" @submit.prevent="savePassword">
            <h2>Пароль</h2>
            <label>Текущий пароль<input v-model="password.current_password" type="password" autocomplete="current-password" required></label>
            <label>Новый пароль<input v-model="password.new_password" type="password" autocomplete="new-password" required></label>
            <v-btn type="submit" color="primary" :disabled="working">Изменить пароль</v-btn>
        </form>
    </div>
</template>

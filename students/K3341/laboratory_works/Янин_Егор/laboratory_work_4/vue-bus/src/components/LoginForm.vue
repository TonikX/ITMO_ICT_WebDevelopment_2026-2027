<template>
    <form @submit.prevent="handleSubmit">
        <div>
            <label for="username">Имя пользователя:</label>
            <input type="text" id="username" v-model="username" required />
        </div>
        <div>
            <label for="password">Пароль:</label>
            <input type="password" id="password" v-model="password" required />
        </div>
        <button type="submit">Войти</button>
        <p v-if="error" class="error">{{ error }}</p>
    </form>
</template>

<script>
import api from '@/api'

async function login(username, password) {
    const { data } = await api.post('/auth/jwt/create/', {
        username,
        password,
    })

    localStorage.setItem('access', data.access)
    localStorage.setItem('refresh', data.refresh)

    const { data: user } = await api.get('/auth/users/me/')
    return user
}

export default {
    name: 'LoginForm',
    data() {
        return {
            username: '',
            password: '',
            error: null,
        }
    },
    methods: {
        async handleSubmit() {
            try {
                const user = await login(this.username, this.password)
                this.$emit('login-success', user)
            } catch (error) {
                this.error = 'Ошибка входа. Проверьте имя пользователя и пароль.'
            }
        },
    },
}
</script>
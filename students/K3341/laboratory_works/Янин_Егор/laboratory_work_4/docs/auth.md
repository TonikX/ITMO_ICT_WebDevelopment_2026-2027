# Авторизация

Для авторизации используется `AuthView.vue` и `LoginForm.vue`. Если пользователь не вошёл в систему, он будет перенаправлен на эту страницу, после авторизации пользователь перенаправляется на главную страницу.

В личном кабинете пользователь может изменить свои данные.

Пример скрипта формы авторизации:

```js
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

function getErrorMessage(error) {
    const data = error.response?.data
    if (data?.detail) return data.detail
    if (data && typeof data === 'object') {
        return Object.values(data).flat().join(' ')
    }
    return 'Не удалось выполнить запрос. Попробуйте ещё раз.'
}

export default {
    name: 'LoginForm',
    data() {
        return {
            username: '',
            password: '',
            passwordConfirm: '',
            error: null,
            isRegistering: false,
            isSubmitting: false,
        }
    },
    methods: {
        toggleMode() {
            this.isRegistering = !this.isRegistering
            this.error = null
        },
        async handleSubmit() {
            if (this.isSubmitting) return

            if (this.isRegistering && this.password !== this.passwordConfirm) {
                this.error = 'Пароли не совпадают.'
                return
            }

            this.isSubmitting = true
            this.error = null
            try {
                if (this.isRegistering) {
                    await api.post('/auth/users/', {
                        username: this.username,
                        password: this.password,
                    })
                }

                const user = await login(this.username, this.password)
                this.$emit('login-success', user)
            } catch (error) {
                localStorage.removeItem('access')
                localStorage.removeItem('refresh')
                this.error = getErrorMessage(error)
            } finally {
                this.isSubmitting = false
            }
        },
    },
}
```

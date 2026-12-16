<template>
    <div class="auth-view">
        <h1>Вход в систему</h1>
        <LoginForm @login-success="handleLoginSuccess" />
    </div>
</template>

<script>
import LoginForm from '@/components/LoginForm.vue'

export default {
  name: 'AuthView',
  components: { LoginForm },
  methods: {
    handleLoginSuccess(user) {
      console.log('Пользователь успешно вошел в систему:', user)
    },
  },
}
</script>
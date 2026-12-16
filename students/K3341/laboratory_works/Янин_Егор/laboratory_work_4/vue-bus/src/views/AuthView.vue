<template>
    <div class="auth-view">
        <LoginForm @login-success="handleLoginSuccess" />
    </div>
</template>

<script>
import LoginForm from '@/components/LoginForm.vue'

export default {
  name: 'AuthView',
  components: { LoginForm },
  methods: {
    handleLoginSuccess() {
      this.$router.replace({ name: 'DriverManagment' })
    },
  },
}
</script>
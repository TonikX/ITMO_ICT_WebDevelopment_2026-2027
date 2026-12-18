<template>
  <v-main>
    <v-container class="py-8">
      <div class="auth-view">
        <LoginForm @login-success="handleLoginSuccess" />
      </div>
    </v-container>
  </v-main>
</template>

<script>
import LoginForm from '@/components/LoginForm.vue'

export default {
  name: 'AuthView',
  components: { LoginForm },
  methods: {
    handleLoginSuccess() {
      this.$router.replace({ name: 'Home' })
    },
  },
}
</script>
<template>
  <section class="mx-auto" style="max-width: 480px">
    <h1 class="text-h5 mb-4">Профиль</h1>
    <v-alert v-if="!user.is_staff" type="info" class="mb-5">
      Для доступа к данным парка администратор должен выдать права сотрудника. После этого обновите страницу.
    </v-alert>
    <v-list-item :title="user.username" :subtitle="user.email || 'Почта не указана'" class="px-0" />
    <v-divider class="mt-2 mb-6" />
    <form @submit.prevent="save">
      <v-select v-model="field" label="Что изменить" class="mb-5" @update:model-value="reset"
                :items="[{ title: 'Электронная почта', value: 'email' },
                         { title: 'Логин', value: 'username' },
                         { title: 'Пароль', value: 'password' }]" />
      <v-text-field v-if="field === 'email'" v-model.trim="value" label="Новая почта" type="email" required />
      <v-text-field v-else-if="field === 'username'" v-model.trim="value" label="Новый логин" required />
      <v-text-field v-else v-model="value" label="Новый пароль" type="password" autocomplete="new-password" required />
      <v-text-field v-if="field !== 'email'" v-model="password" label="Действующий пароль" type="password"
                    autocomplete="current-password" class="mt-5" required />
      <v-alert v-if="error" type="error" class="mt-4">{{ error }}</v-alert>
      <v-alert v-if="saved" type="success" class="mt-4">Изменения сохранены.</v-alert>
      <v-btn class="mt-6" type="submit" color="primary" :disabled="saving">Сохранить</v-btn>
    </form>
  </section>
</template>

<script>
import { api, errorMessage } from '@/api'

export default {
  props: { user: Object },
  emits: ['updated'],
  data() {
    return { field: 'email', value: '', password: '', saving: false, saved: false, error: '' }
  },
  methods: {
    reset() {
      this.value = this.password = this.error = ''
      this.saved = false
    },
    async save() {
      this.saved = false
      this.error = ''
      this.saving = true
      try {
        if (this.field === 'email') {
          await api.patch('/auth/users/me/', { email: this.value })
        } else {
          await api.post('/auth/users/set_' + this.field + '/', {
            current_password: this.password, ['new_' + this.field]: this.value
          })
        }
        this.reset()
        this.saved = true
        this.$emit('updated')
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.saving = false
      }
    }
  }
}
</script>

<template>
  <v-row justify="center">
    <v-col cols="12" md="5">
      <v-card>
        <v-card-title>Личный кабинет</v-card-title>
        <v-card-text>
          <v-text-field v-model="me.username" label="Логин" readonly />
          <v-text-field v-model="me.first_name" label="Имя" />
          <v-text-field v-model="me.last_name" label="Фамилия" />
          <v-text-field v-model="me.email" label="Электронная почта" />
          <v-alert v-if="saved" type="success" density="compact">Данные сохранены</v-alert>
          <v-btn color="indigo-darken-3" block class="mt-2" @click="save">Сохранить</v-btn>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import api from '../api'

export default {
  data() {
    return { me: { username: '', first_name: '', last_name: '', email: '' }, saved: false }
  },
  async mounted() {
    const r = await api.get('users/me/')
    this.me = r.data
  },
  methods: {
    async save() {
      this.saved = false
      const r = await api.patch('users/me/', {
        first_name: this.me.first_name,
        last_name: this.me.last_name,
        email: this.me.email,
      })
      this.me = r.data
      this.saved = true
    },
  },
}
</script>

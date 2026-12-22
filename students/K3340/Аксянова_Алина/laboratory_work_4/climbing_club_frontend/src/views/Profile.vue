<template>
  <div>
    <h1 class="mb-6">Личный кабинет</h1>

    <v-alert v-if="loadError" type="error" class="mb-4">
      {{ loadError }}
    </v-alert>

    <v-row v-if="user">
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>
            Личные данные
          </v-card-title>

          <v-card-text>
            <v-alert v-if="success" type="success" class="mb-4">
              {{ success }}
            </v-alert>

            <v-alert v-if="error" type="error" class="mb-4">
              {{ error }}
            </v-alert>

            <v-form @submit.prevent="updateProfile">
              <v-text-field
                :model-value="user.username"
                label="Имя пользователя"
                readonly
              />

              <v-text-field
                :model-value="user.is_staff
                  ? 'Администратор'
                  : 'Пользователь'"
                label="Роль"
                readonly
              />

              <v-text-field
                v-model="profile.first_name"
                label="Имя"
              />

              <v-text-field
                v-model="profile.last_name"
                label="Фамилия"
              />

              <v-text-field
                v-model="profile.email"
                label="Электронная почта"
                type="email"
              />

              <v-btn type="submit" color="primary">
                Сохранить изменения
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>
            Изменение пароля
          </v-card-title>

          <v-card-text>
            <v-alert
              v-if="passwordError"
              type="error"
              class="mb-4"
            >
              {{ passwordError }}
            </v-alert>

            <v-form @submit.prevent="changePassword">
              <v-text-field
                v-model="currentPassword"
                label="Текущий пароль"
                type="password"
              />

              <v-text-field
                v-model="newPassword"
                label="Новый пароль"
                type="password"
              />

              <v-text-field
                v-model="repeatPassword"
                label="Повторите новый пароль"
                type="password"
              />

              <v-btn type="submit" color="primary">
                Изменить пароль
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>

<script>
import api, { user, loadUser, removeToken } from '../api'

export default {
  name: 'Profile',

  setup() {
    return { user }
  },

  data() {
    return {
      profile: {
        first_name: '',
        last_name: '',
        email: ''
      },
      currentPassword: '',
      newPassword: '',
      repeatPassword: '',
      error: '',
      success: '',
      passwordError: '',
      loadError: ''
    }
  },

  async mounted() {
    try {
      if (!user.value) {
        await loadUser()
      }

      this.profile = {
        first_name: this.user.first_name,
        last_name: this.user.last_name,
        email: this.user.email
      }
    } catch (error) {
      this.loadError = 'Не удалось загрузить данные пользователя'
    }
  },

  methods: {
    async updateProfile() {
      this.error = ''
      this.success = ''

      if (!this.profile.email.trim()) {
        this.error = 'Введите электронную почту'
        return
      }

      try {
        const response = await api.patch(
          'auth/users/me/',
          this.profile
        )

        user.value = response.data
        this.success = 'Данные успешно сохранены'
      } catch (error) {
        this.error = 'Не удалось сохранить данные'
      }
    },

    async changePassword() {
      this.passwordError = ''

      if (!this.currentPassword || !this.newPassword ||
          !this.repeatPassword) {
        this.passwordError = 'Заполните все поля'
        return
      }

      if (this.newPassword !== this.repeatPassword) {
        this.passwordError = 'Новые пароли не совпадают'
        return
      }

      try {
        await api.post('auth/users/set_password/', {
          current_password: this.currentPassword,
          new_password: this.newPassword
        })

        removeToken()
        this.$router.push('/login?changed=1')
      } catch (error) {
        if (error.response?.data?.current_password) {
          this.passwordError = 'Неверный текущий пароль'
        } else if (error.response?.data?.new_password) {
          this.passwordError =
            error.response.data.new_password.join(' ')
        } else {
          this.passwordError = 'Не удалось изменить пароль'
        }
      }
    }
  }
}
</script>
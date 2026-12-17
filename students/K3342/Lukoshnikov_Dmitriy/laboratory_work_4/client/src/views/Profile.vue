<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { api, user, forget, notice, errorText } from '../api'
const router = useRouter()
const profile = reactive({first_name:user.value.first_name,last_name:user.value.last_name,email:user.value.email})
const passwords = reactive({current_password:'',new_password:''})
const repeat = ref('')
const error = ref('')
const saving = ref(false)
async function save(password) {
  error.value = ''
  if (password && passwords.new_password !== repeat.value) {
    error.value = 'Пароли не совпадают'
    return
  }
  saving.value = true
  try {
    if (password) {
      await api.post('auth/users/set_password/',passwords)
      forget()
      router.replace('/login')
      notice.value = 'Пароль изменён. Войдите заново.'
    } else {
      user.value = (await api.patch('auth/users/me/',profile)).data
      notice.value = 'Профиль обновлён'
    }
  } catch(e) { error.value = errorText(e) }
  finally { saving.value = false }
}
</script>
<template>
  <div class="heading"><h1>Мой профиль</h1></div>
  <p v-if="!user.is_staff" class="hint">Вам доступно управление учётной записью. Работать с торгами могут сотрудники с правами администратора.</p>
  <p v-if="error" class="error" role="alert">{{ error }}</p>
  <div class="two">
    <form class="panel stack" @submit.prevent="save(false)">
      <h2>Учётные данные</h2>
      <label>Логин<input :value="user.username" disabled></label>
      <div class="two"><label>Имя<input v-model.trim="profile.first_name"></label><label>Фамилия<input v-model.trim="profile.last_name"></label></div>
      <label>Почта<input type="email" v-model.trim="profile.email" required></label>
      <v-btn type="submit" class="primary" :disabled="saving">Сохранить</v-btn>
    </form>
    <form class="panel stack" @submit.prevent="save(true)">
      <h2>Изменить пароль</h2>
      <label>Текущий пароль<input type="password" v-model="passwords.current_password" required></label>
      <label>Новый пароль<input type="password" v-model="passwords.new_password" minlength="8" required></label>
      <label>Повторите пароль<input type="password" v-model="repeat" required></label>
      <v-btn type="submit" class="secondary" :disabled="saving">Изменить пароль</v-btn>
    </form>
  </div>
</template>

<script setup>
import {ref,reactive,watch} from 'vue'
import {useRouter} from 'vue-router'
import {api,user,run,reload,busy,reset} from './store'
const router=useRouter()
const register=ref(false), login=ref(''), password=ref(''), repeat=ref(''), email=ref(''), next=ref('')
const profile=reactive({})
watch(user,u=>{
  if(u) for(const k of ['username','email','first_name','last_name']) profile[k]=u[k]
},{immediate:true})
async function enter(){
  const data={username:login.value.trim(),password:password.value}
  if(register.value){
    if(repeat.value!==password.value) throw Error('Пароли не совпадают')
    await api.post('/auth/users/',{...data,email:email.value})
    register.value=false
  }
  sessionStorage.removeItem('token')
  sessionStorage.token=(await api.post('/auth/token/login/',data)).data.auth_token
  await reload()
  router.replace(user.value.roles.length?'/lessons':'/account')
}
async function change(){
  if(next.value!==repeat.value) throw Error('Пароли не совпадают')
  await api.post('/auth/users/set_password/',{current_password:password.value,new_password:next.value})
  reset()
  router.replace('/')
}
async function save(){
  user.value=(await api.patch('/auth/users/me/',profile)).data
}
</script>
<template>
<section v-if="!user" class="panel login">
  <div class="kicker"><v-icon icon="mdi-school-outline"/> Колледж · Учебная часть</div>
  <h1>{{register?'Регистрация':'Вход в систему'}}</h1>
  <form @submit.prevent="run(enter)">
    <v-text-field v-model="login" label="Логин" autocomplete="username" required/>
    <v-text-field v-if="register" v-model="email" label="Электронная почта" type="email"/>
    <v-text-field v-model="password" label="Пароль" type="password" :autocomplete="register?'new-password':'current-password'" required/>
    <v-text-field v-if="register" v-model="repeat" label="Повторите пароль" type="password" required/>
    <v-btn color="primary" size="large" type="submit" :loading="busy">{{register?'Создать аккаунт':'Войти'}}</v-btn>
    <v-btn variant="text" :disabled="busy" @click="register=!register;password='';repeat=''">{{register?'Уже есть аккаунт':'Регистрация'}}</v-btn>
  </form>
</section>
<template v-else>
  <v-alert v-if="!user.roles.length" type="info" variant="tonal" class="mb-5">
    Профиль создан. Когда администратор назначит роль, нажмите «Обновить данные» вверху страницы.
  </v-alert>
  <div class="columns">
    <form class="panel" @submit.prevent="run(save,'Профиль сохранён')">
      <h2>Учётные данные</h2>
      <v-text-field v-model="profile.username" label="Логин" required/>
      <v-text-field v-model="profile.first_name" label="Имя"/>
      <v-text-field v-model="profile.last_name" label="Фамилия"/>
      <v-text-field v-model="profile.email" label="Электронная почта" type="email"/>
      <v-btn color="primary" type="submit" :disabled="busy">Сохранить</v-btn>
    </form>
    <form class="panel" @submit.prevent="run(change,'Пароль изменён. Войдите снова.')">
      <h2>Смена пароля</h2>
      <v-text-field v-model="password" label="Текущий пароль" type="password" required/>
      <v-text-field v-model="next" label="Новый пароль" type="password" required/>
      <v-text-field v-model="repeat" label="Повторите новый пароль" type="password" required/>
      <v-btn color="primary" type="submit" :disabled="busy">Изменить пароль</v-btn>
    </form>
  </div>
</template>
</template>


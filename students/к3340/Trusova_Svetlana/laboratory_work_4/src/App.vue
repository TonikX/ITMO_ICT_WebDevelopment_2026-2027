<script setup>
import {computed,ref,watch} from 'vue'
import {useDisplay} from 'vuetify'
import {useRoute,useRouter} from 'vue-router'
import {user,dean,dispatcher,api,run,reload,reset,busy,dirty,message,error} from './store'
import Account from './Account.vue'
const route=useRoute(), router=useRouter()
const {mobile}=useDisplay()
const drawer=ref(!mobile.value)
const pages=computed(()=>[
  ['lessons','Расписание','calendar-month'],
  ['groups','Учебные группы','account-group'],
  ['students','Студенты','school',true],
  ['teachers','Преподаватели','account-tie'],
  ['subjects','Дисциплины','book-open-outline'],
  ['assignments','Назначения','link-variant'],
  ['rooms','Кабинеты','door-open'],
  ['semesters','Семестры','calendar-range'],
  ['grades','Успеваемость','clipboard-check-outline',true],
  ['reports','Запросы и отчёты','chart-box-outline',true],
  ['account','Личный кабинет','account-circle-outline']
].filter(([key,,,restricted])=>key==='account'||dean.value||dispatcher.value&&!restricted))
const practice=computed(()=>['/hi','/warriors'].includes(route.path))
const page=computed(()=>pages.value.find(([k])=>route.path==='/'+k))
watch([page,user],()=>{
  if(!practice.value&&user.value&&!page.value) router.replace(user.value.roles.length?'/lessons':'/account')
},{immediate:true})
async function logout(){
  if(dirty.value&&!confirm('Выйти без сохранения оценок?')) return
  await api.post('/auth/token/logout/')
  reset()
  router.replace('/')
}
if(sessionStorage.token&&!['/hi','/warriors'].includes(location.pathname)) run(reload)
</script>
<template>
<v-app>
  <v-progress-linear v-if="busy" indeterminate color="primary" fixed style="z-index:3000"/>
  <v-main v-if="practice"><div class="wrap"><router-view/></div></v-main>
  <template v-else-if="user">
    <v-navigation-drawer v-model="drawer" color="#13284b" width="260">
      <div class="brand"><v-icon icon="mdi-school-outline" size="32"/> Учебная часть</div>
      <v-list nav density="comfortable">
        <v-list-item v-for="[key,title,icon] in pages" :key="key" :to="'/'+key" :title="title" :prepend-icon="'mdi-'+icon" rounded="lg"/>
      </v-list>
      <template #append>
        <v-list-item :title="user.username" :subtitle="dean&&dispatcher?'Администратор':dean?'Заместитель декана':dispatcher?'Диспетчер':'Без роли'"/>
        <v-btn variant="text" prepend-icon="mdi-logout" class="ma-3" :disabled="busy" @click="run(logout)">Выйти</v-btn>
      </template>
    </v-navigation-drawer>
    <v-app-bar flat border="b">
      <v-app-bar-nav-icon aria-label="Меню" @click="drawer=!drawer"/>
      <v-app-bar-title>{{page?.[1]}}</v-app-bar-title>
      <v-btn icon="mdi-refresh" title="Обновить данные" :disabled="busy||dirty" @click="run(reload,'Данные обновлены')"/>
      <v-btn icon="mdi-account-circle-outline" title="Профиль" to="/account"/>
    </v-app-bar>
    <v-main><div class="wrap"><router-view v-if="page" :key="route.path"/></div></v-main>
  </template>
  <v-main v-else class="welcome"><Account/></v-main>
  <v-snackbar :model-value="!!error||!!message" :color="error?'error':'secondary'" location="top" :timeout="error?8500:3200" @update:model-value="v=>{if(!v){error='';message=''}}">
    {{error||message}}
    <template #actions><v-btn icon="mdi-close" aria-label="Закрыть" @click="error='';message=''"/></template>
  </v-snackbar>
</v-app>
</template>



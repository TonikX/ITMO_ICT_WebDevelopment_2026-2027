import {reactive, computed, ref} from 'vue'
import axios from 'axios'

export const api = axios.create({baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000', timeout: 20000})
export const user = ref(null)
export const dean = computed(()=>user.value?.roles.includes('dean'))
export const dispatcher = computed(()=>user.value?.roles.includes('dispatcher'))
export const db = reactive({})
export const message = ref('')
export const error = ref('')
export const busy = ref(false)
export const dirty = ref(false)
export const days = ['Понедельник','Вторник','Среда','Четверг','Пятница','Суббота','Воскресенье']
export const fullName = x => x.last_name+' '+x.first_name
export const date = s => s.split('-').reverse().join('.')
export const period = x => date(x.starts_on)+' — '+date(x.ends_on)
export const current = computed(()=>{
  const today = new Date().toLocaleDateString('sv-SE',{timeZone:'Europe/Moscow'})
  return db.semesters?.find(x=>x.starts_on<=today && today<=x.ends_on)?.id
})
export function reset(){
  sessionStorage.removeItem('token')
  dirty.value=false
  user.value=null
  for(const key in db) delete db[key]
}
api.interceptors.request.use(config=>{
  if(sessionStorage.token) config.headers.Authorization='Token '+sessionStorage.token
  return config
})
api.interceptors.response.use(r=>r, e=>{
  if(e.response?.status===401 && sessionStorage.token===e.config?.headers?.Authorization?.slice(6)) reset()
  return Promise.reject(e)
})
const flatten = x => typeof x==='object' && x ? Object.values(x).map(flatten).join(' ') : String(x)
export async function run(action, success=''){
  if(busy.value) return
  busy.value=true
  error.value=''
  message.value=''
  try{
    await action()
    message.value=success
  }catch(e){
    const data=e.response?.data
    error.value=!e.response ? (e.isAxiosError?'Нет связи с сервером. Проверьте порт 8000 и CORS.':e.message)
      : e.response.status===401 ? 'Войдите заново. Проверьте логин и пароль.'
      : e.response.status===403 ? 'Нет прав на это действие. Обновите профиль.'
      : data instanceof Blob || typeof data==='string' ? 'Ошибка сервера '+e.response.status
      : flatten(data)
  }finally{busy.value=false}
}
export async function reload(){
  const profile=(await api.get('/auth/users/me/')).data
  const keys=profile.roles.length ? ['groups','subjects','teachers','rooms','semesters','assignments','lessons'] : []
  if(profile.roles.includes('dean')) keys.push('students','grades')
  const rows=await Promise.all(keys.map(async k=>[k,(await api.get('/api/'+k+'/')).data]))
  for(const k in db) if(!keys.includes(k)) delete db[k]
  Object.assign(db,Object.fromEntries(rows))
  user.value=profile
}


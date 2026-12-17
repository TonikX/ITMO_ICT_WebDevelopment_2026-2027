<script setup>
import { ref, computed, watch } from 'vue'
import { api, path, notice, find, refresh, errorText, value, money, today } from '../api'
import { fields, single, options } from '../schema'

const props = defineProps({ action:Object })
const emit = defineEmits(['close','saved'])
const form = ref({})
const saving = ref(false)
const error = ref('')
const name = computed(() => props.action?.name)
const title = computed(() => {
  if (props.action?.remove) return 'Удалить запись?'
  if (name.value === 'deals') return 'Заключить сделку'
  if (name.value === 'contributions') return 'Начислить взнос'
  return single[name.value]
})
watch(() => props.action, a => {
  if (!a) return
  notice.value = ''
  const data = {trading_on:today(),signed_on:today(),period_month:today().slice(0,7),prepayment:false,status:'open',...a.data}
  if (a.name === 'ship') data.shipped_on = [today(),a.row.signed_on].sort().pop()
  if (a.name === 'pay') data.paid_on = today().slice(0,7) === a.row.period_month.slice(0,7) ? today() : a.row.period_month
  form.value = {}
  for (const [k] of fields[a.name]) form.value[k] = a.row?.[k] ?? data[k] ?? ''
  error.value = ''
},{immediate:true})

async function save() {
  if (saving.value) return
  saving.value = true
  error.value = ''
  const {name,row,data,remove} = props.action
  const url = path + name + '/'
  const body = {...form.value}
  try {
    let result
    if (remove) result = await api.delete(url+row.id+'/')
    else if (name === 'ship') result = await api.post(path+'deals/'+row.id+'/ship/',body)
    else if (name === 'pay') result = await api.post(path+'contributions/'+row.id+'/pay/',body)
    else {
      if (name === 'lot-items') body.lot = data.lot
      if (name === 'contributions') body.period_month += '-01'
      result = row ? await api.patch(url+row.id+'/',body) : await api.post(url,body)
    }
    await refresh()
    notice.value = remove ? 'Запись удалена' : 'Данные сохранены'
    emit('saved',result.data)
  } catch(e) { error.value = errorText(e) }
  finally { saving.value = false }
}
</script>
<template>
  <v-dialog :model-value="!!action" :persistent="saving" max-width="510" @update:model-value="!$event && $emit('close')">
    <form class="dialog stack" v-if="action" @submit.prevent="save">
      <div class="row"><h2>{{ title }}</h2><button type="button" class="push" aria-label="Закрыть" :disabled="saving" @click="$emit('close')">Закрыть</button></div>
      <p v-if="action.remove">Будет удалена запись «{{ action.label }}»{{ name==='lots' ? ' вместе с её составом' : '' }}. Отменить удаление нельзя.</p>
      <template v-else>
        <label v-for="[key,label,type,step,min] in fields[name]" :key="key" :class="{check:type==='checkbox'}">
          {{ label }}
          <select v-if="type && !['date','month','number','checkbox'].includes(type)" v-model="form[key]" required>
            <option disabled value="">Выберите из списка</option>
            <option v-for="[id,text] in options(type)" :value="id" :key="id">{{ text }}</option>
          </select>
          <input v-else-if="type==='checkbox'" type="checkbox" v-model="form[key]">
          <input v-else v-model="form[key]" :type="type || 'text'" :step="step" :min="min" required>
        </label>
        <p v-if="name==='deals' && !options('lots').length" class="hint">Нет свободных партий с товарами. Добавьте партию и заполните её состав.</p>
        <p class="hint" v-if="name==='deals' && form.lot">Сумма {{ money(value(form.lot)) }} · Комиссия 10% — {{ money(Math.round(value(form.lot)*10)/100) }}. Расчёт {{ find('lots',form.lot).prepayment ? 'в день договора' : 'при отгрузке' }}.</p>
        <p class="hint" v-if="name==='contributions' && form.broker">Сумма взноса {{ money(find('brokers',form.broker).monthly_fee) }}</p>
      </template>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <div class="actions">
        <v-btn class="secondary" :disabled="saving" @click="$emit('close')">Отмена</v-btn>
        <v-btn type="submit" :class="action.remove ? 'danger' : 'primary'" :loading="saving">{{ action.remove ? 'Удалить' : name==='deals' ? 'Заключить сделку' : name==='ship' ? 'Оформить отгрузку' : name==='pay' ? 'Оплатить' : 'Сохранить' }}</v-btn>
      </div>
    </form>
  </v-dialog>
</template>

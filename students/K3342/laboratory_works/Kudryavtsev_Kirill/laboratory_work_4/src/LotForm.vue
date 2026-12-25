<script setup>
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { Plus, Trash2 } from '@lucide/vue'
import { data, sessionDate } from './api'
import EditDialog from './EditDialog.vue'
import ItemFields from './ItemFields.vue'

const props = defineProps({ lot: Object, session: Number })
const emit = defineEmits(['close'])
const router = useRouter()
const lot = props.lot
const form = reactive({
  id: lot?.id, lot_number: lot?.lot_number || '',
  trade_session: lot?.trade_session || props.session, broker: lot?.broker || '',
  offered_on: lot?.offered_on || '', contract_signed_on: lot?.contract_signed_on || null,
  shipped_on: lot?.shipped_on || null, is_prepaid: lot?.is_prepaid || false,
})
if (!lot) form.items = [{ product: '' }]
</script>

<template>
  <EditDialog :title="lot ? 'Изменить партию' : 'Новая партия'" resource="lots" :record="form" wide
    @close="emit('close')" @saved="router.push('/lots/' + $event.id)">
    <div class="columns">
      <label>Номер партии<input required maxlength="50" v-model.trim="form.lot_number"></label>
      <label>Торги (МСК)
        <select required v-model="form.trade_session">
          <option v-for="session in data['trade-sessions']" :key="session.id" :value="session.id">
            {{ sessionDate(session.started_at) }}
          </option>
        </select>
      </label>
      <label>Брокер
        <select required v-model="form.broker">
          <option value="" disabled>Выберите брокера</option>
          <option v-for="broker in data.brokers" :key="broker.id" :value="broker.id">{{ broker.full_name }}</option>
        </select>
      </label>
      <label>Дата выставления<input required type="date" v-model="form.offered_on"></label>
      <label>Дата договора
        <input type="date" :value="form.contract_signed_on" :min="form.offered_on"
          @input="form.contract_signed_on = $event.target.value || null">
      </label>
      <label>Дата отгрузки
        <input type="date" :value="form.shipped_on" :min="form.contract_signed_on"
          @input="form.shipped_on = $event.target.value || null">
      </label>
    </div>
    <label class="check"><input type="checkbox" v-model="form.is_prepaid">Предоплата</label>
    <template v-if="!lot">
      <div class="row">
        <h3>Состав партии</h3>
        <button v-if="form.items.length < data.products.length" class="link inline" type="button"
          @click="form.items.push({ product: '' })"><Plus :size="16" />Добавить товар</button>
      </div>
      <div v-for="(item, i) in form.items" :key="i" class="item-row">
        <ItemFields :item="item" :used="form.items.map(row => row.product)" />
        <button v-if="form.items.length > 1" class="icon danger" type="button" aria-label="Убрать товар"
          @click="form.items.splice(i, 1)"><Trash2 /></button>
      </div>
    </template>
  </EditDialog>
</template>

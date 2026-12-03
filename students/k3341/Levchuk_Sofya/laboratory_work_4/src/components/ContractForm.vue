<script setup>
import { computed } from 'vue'
import EditDialog from './EditDialog.vue'
import { contractTypes } from '../fields'
import { fullName } from '../api'

const props = defineProps({ modelValue: Boolean, record: Object, agents: Array, organizations: Array, individuals: Array })
const emit = defineEmits(['update:modelValue', 'saved'])
const fields = computed(() => [
  { key: 'contract_type', label: 'Тип договора', items: contractTypes, required: true, default: 'collective' },
  { key: 'agent', label: 'Агент', items: props.agents.map((item) => ({ title: fullName(item), value: item.id })), required: true },
  { key: 'organization', label: 'Организация (коллективный договор)', nullable: true,
    items: props.organizations.map((item) => ({ title: item.full_name, value: item.id })) },
  { key: 'individual', label: 'Физическое лицо (индивидуальный договор)', nullable: true,
    items: props.individuals.map((item) => ({ title: fullName(item), value: item.id })) },
  { key: 'conclusion_date', label: 'Дата заключения', type: 'date', required: true },
  { key: 'start_date', label: 'Начало действия', type: 'date', required: true },
  { key: 'end_date', label: 'Окончание действия', type: 'date', required: true },
])

function validate(values) {
  if (values.end_date < values.start_date) return 'Окончание договора должно быть не раньше начала'
  if (values.contract_type === 'collective' && !values.organization) return 'Выбери организацию'
  if (values.contract_type === 'individual' && !values.individual) return 'Выбери физическое лицо'
  return ''
}

function prepare(values) {
  if (values.contract_type === 'collective') values.individual = null
  else values.organization = null
  return values
}
</script>

<template>
  <EditDialog
    :model-value="modelValue"
    resource="contracts"
    :fields="fields"
    :record="record"
    :title="record.id ? 'Изменить договор' : 'Новый договор'"
    :validate="validate"
    :prepare="prepare"
    @update:model-value="emit('update:modelValue', $event)"
    @saved="emit('saved', $event)"
  />
</template>

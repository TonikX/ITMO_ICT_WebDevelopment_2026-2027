<template>
  <div>
    <div class="d-flex align-center mb-2">
      <h2 class="text-subtitle-1">{{ title }}</h2>
      <v-spacer />
      <v-btn size="small" color="primary" @click="openCreate">Добавить</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-2">{{ error }}</v-alert>

    <v-table density="compact">
      <thead>
        <tr>
          <th v-for="column in columns" :key="column.key">{{ column.label }}</th>
          <th />
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td v-for="column in columns" :key="column.key">
            {{ item[column.key] }}
          </td>
          <td class="text-right">
            <v-btn size="small" variant="text" @click="openEdit(item)">Изменить</v-btn>
            <v-btn size="small" variant="text" color="error" @click="remove(item)">Удалить</v-btn>
          </td>
        </tr>
        <tr v-if="!items.length">
          <td :colspan="columns.length + 1" class="text-center text-medium-emphasis py-3">
            Записей нет
          </td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="480">
      <v-card>
        <v-card-title>{{ editing ? 'Изменение' : 'Добавление' }} — {{ title }}</v-card-title>
        <v-card-text>
          <v-text-field
            v-for="field in fields"
            :key="field.key"
            v-model="form[field.key]"
            :label="field.label"
            :type="field.type || 'text'"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api, { getAll } from '@/api'
import { errorText } from '@/format'

export default {
  name: 'DirectoryCrud',
  props: {
    title: { type: String, required: true },
    endpoint: { type: String, required: true },
    fields: { type: Array, required: true },
    columns: { type: Array, required: true },
  },
  emits: ['changed'],
  data() {
    return { items: [], dialog: false, editing: null, form: {}, saving: false, error: '' }
  },
  async mounted() {
    await this.load()
  },
  methods: {
    async load() {
      try {
        this.items = await getAll(this.endpoint)
      } catch (error) {
        this.error = errorText(error)
      }
    },
    blank() {
      return Object.fromEntries(this.fields.map((field) => [field.key, '']))
    },
    openCreate() {
      this.editing = null
      this.form = this.blank()
      this.dialog = true
    },
    openEdit(item) {
      this.editing = item
      this.form = Object.fromEntries(this.fields.map((field) => [field.key, item[field.key]]))
      this.dialog = true
    },
    async save() {
      this.saving = true
      this.error = ''
      try {
        if (this.editing) {
          await api.patch(`${this.endpoint}${this.editing.id}/`, this.form)
        } else {
          await api.post(this.endpoint, this.form)
        }
        this.dialog = false
        await this.load()
        this.$emit('changed')
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.saving = false
      }
    },
    async remove(item) {
      if (!window.confirm(`Удалить запись «${item[this.columns[0].key]}»?`)) return
      this.error = ''
      try {
        await api.delete(`${this.endpoint}${item.id}/`)
        await this.load()
        this.$emit('changed')
      } catch (error) {
        this.error = errorText(error)
      }
    },
  },
}
</script>

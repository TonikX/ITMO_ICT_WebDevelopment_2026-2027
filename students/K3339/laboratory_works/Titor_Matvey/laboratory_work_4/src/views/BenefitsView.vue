<template>
  <h1 class="text-h4 mb-3">Пособия</h1>

  <v-row class="mb-2" align="center">
    <v-col cols="12" md="4">
      <v-switch v-model="onlyActive" label="Только выплачиваемые сейчас" color="indigo" hide-details />
    </v-col>
    <v-col cols="12" md="4">
      <v-btn color="indigo-darken-3" block @click="openForm()">Добавить пособие</v-btn>
    </v-col>
  </v-row>

  <v-table>
    <thead><tr><th>Соискатель</th><th>Размер</th><th>С</th><th>По</th><th></th></tr></thead>
    <tbody>
      <tr v-for="b in shown" :key="b.id">
        <td>{{ b.applicant_name }}</td>
        <td>{{ b.amount }}</td>
        <td>{{ b.started_at }}</td>
        <td>{{ b.ended_at ?? 'бессрочно' }}</td>
        <td>
          <v-btn size="small" icon="mdi-pencil" variant="text" @click="openForm(b)" />
          <v-btn size="small" icon="mdi-delete" variant="text" color="red" @click="remove(b)" />
        </td>
      </tr>
    </tbody>
  </v-table>

  <v-dialog v-model="dialog" width="520">
    <v-card>
      <v-card-title>Пособие</v-card-title>
      <v-card-text>
        <v-select v-model="form.applicant" :items="applicants" item-title="full_name" item-value="id" label="Соискатель" />
        <v-text-field v-model.number="form.amount" label="Размер" type="number" />
        <v-text-field v-model="form.started_at" label="Дата начала" type="date" />
        <v-text-field v-model="form.ended_at" label="Дата окончания" type="date" />
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn @click="dialog = false">Отмена</v-btn>
        <v-btn color="indigo-darken-3" @click="save">Сохранить</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script>
import api from '../api'

export default {
  data() {
    return {
      benefits: [], applicants: [], onlyActive: false, dialog: false, form: {},
    }
  },
  computed: {
    shown() {
      return this.onlyActive ? this.benefits.filter((b) => b.active_now) : this.benefits
    },
  },
  async mounted() {
    await this.reload()
    const a = await api.get('applicants/')
    this.applicants = a.data.results
  },
  methods: {
    async reload() {
      const [all, active] = await Promise.all([
        api.get('benefits/'),
        api.get('benefits/active/'),
      ])
      const activeIds = new Set(active.data.map((b) => b.id))
      this.benefits = all.data.results.map((b) => ({ ...b, active_now: activeIds.has(b.id) }))
    },
    openForm(b = null) {
      this.form = b
        ? { ...b }
        : { applicant: null, amount: null,
            started_at: new Date().toISOString().slice(0, 10), ended_at: null }
      this.dialog = true
    },
    async save() {
      if (this.form.id) {
        await api.patch(`benefits/${this.form.id}/`, this.form)
      } else {
        await api.post('benefits/', this.form)
      }
      this.dialog = false
      await this.reload()
    },
    async remove(b) {
      await api.delete(`benefits/${b.id}/`)
      await this.reload()
    },
  },
}
</script>

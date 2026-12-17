<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="mr-4">Пособия по безработице</h1>
      <v-chip color="primary">Действующих: {{ activeCount === null ? '...' : activeCount }}</v-chip>
      <v-spacer />
      <v-btn color="primary" @click="openCreate">Назначить пособие</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <allowance-list :items="items" :applicants="applicants" @stop="openStop" @edit="openEdit" @remove="remove" />

    <v-dialog v-model="dialog" max-width="560">
      <allowance-form :item="editing" :applicants="applicants" @saved="onSaved" @cancel="dialog = false" />
    </v-dialog>

    <v-dialog v-model="stopDialog" max-width="420">
      <v-card>
        <v-card-title>Приостановка выплаты</v-card-title>
        <v-card-text>
          <v-text-field v-model="stopDate" label="Дата окончания выплаты" required type="date" />
          <v-alert v-if="stopError" type="error">{{ stopError }}</v-alert>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="stopDialog = false">Отмена</v-btn>
          <v-btn color="warning" :loading="stopping" @click="stop">Остановить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script>
import AllowanceForm from '@/components/AllowanceForm.vue'
import AllowanceList from '@/components/AllowanceList.vue'
import allowancesApi from '@/api/allowances'
import applicantsApi from '@/api/applicants'
import analyticsApi from '@/api/analytics'
import { errorMessages } from '@/utils/errors'

export default {
  components: { AllowanceForm, AllowanceList },
  data() {
    return {
      items: [],
      applicants: [],
      activeCount: null,
      error: '',
      dialog: false,
      editing: null,
      stopDialog: false,
      stopping: false,
      stopError: '',
      stopDate: new Date().toISOString().slice(0, 10),
      stopTarget: null
    }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.error = ''
      try {
        const [allowances, applicants, analytics] = await Promise.all([
          allowancesApi.list(),
          applicantsApi.list(),
          analyticsApi.activeAllowances()
        ])
        this.items = allowances.data
        this.applicants = applicants.data
        this.activeCount = analytics.data.active_allowances
      } catch (e) {
        this.error = 'Не удалось загрузить пособия. Проверьте backend и CORS.'
      }
    },
    openCreate() {
      this.editing = null
      this.dialog = true
    },
    openEdit(item) {
      this.editing = item
      this.dialog = true
    },
    openStop(item) {
      this.stopTarget = item
      this.stopDate = new Date().toISOString().slice(0, 10)
      this.stopError = ''
      this.stopDialog = true
    },
    async stop() {
      if (this.stopping || !this.stopTarget) return
      if (!this.stopDate) {
        this.stopError = 'Укажите дату окончания'
        return
      }
      this.stopping = true
      this.stopError = ''
      try {
        await allowancesApi.patch(this.stopTarget.id, {
          status: 'stopped',
          end_date: this.stopDate
        })
        this.stopDialog = false
        await this.load()
      } catch (e) {
        this.stopError = errorMessages(e)[0]
      } finally {
        this.stopping = false
      }
    },
    async remove(item) {
      this.error = ''
      try {
        await allowancesApi.remove(item.id)
        await this.load()
      } catch (e) {
        this.error = 'Не удалось удалить пособие.'
      }
    },
    onSaved() {
      this.dialog = false
      this.load()
    }
  }
}
</script>

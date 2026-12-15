<template>
  <v-container max-width="1200">
    <v-btn variant="text" prepend-icon="mdi-arrow-left" class="mb-2" :to="{ name: 'employees' }">К списку работников</v-btn>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-card v-if="employee" class="mb-6">
      <v-card-item prepend-icon="mdi-account">
        <v-card-title>{{ employee.full_name }}</v-card-title>
        <v-card-subtitle>
          <v-chip v-if="activeContract(employee)" size="small" color="success">Работает</v-chip>
          <v-chip v-else size="small" color="grey">Уволен</v-chip>
        </v-card-subtitle>
      </v-card-item>
      <v-card-text>
        <v-row>
          <v-col cols="12" md="4">
            <div class="text-caption">Учётная запись</div>
            {{ employee.user ? `${employee.user.username} (${employee.user.email})` : 'не привязана' }}
          </v-col>
          <v-col cols="12" md="4">
            <div class="text-caption">Паспорт выдан</div>
            {{ employee.passport_issued_by || '—' }}, {{ formatDate(employee.passport_issued_at) }}
          </v-col>
          <v-col cols="12" md="4">
            <div class="text-caption">Клеток закреплено сейчас</div>{{ currentAssignments(employee).length }}
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <v-row v-if="employee">
      <v-col cols="12" lg="6">
        <v-card>
          <v-card-item title="Трудовые договоры">
            <template #append>
              <v-btn v-if="isDirector" size="small" color="primary" prepend-icon="mdi-plus" @click="openDialog(contractDialog)">
                Договор
              </v-btn>
            </template>
          </v-card-item>
          <v-table density="compact">
            <thead>
              <tr><th>Номер</th><th>Подписан</th><th>Период</th><th class="text-right">Зарплата</th></tr>
            </thead>
            <tbody>
              <tr v-for="contract in employee.contracts" :key="contract.id">
                <td>{{ contract.contract_number }}</td>
                <td>{{ formatDate(contract.signed_at) }}</td>
                <td>
                  {{ formatDate(contract.started_at) }} — {{ contract.ended_at ? formatDate(contract.ended_at) : 'н. в.' }}
                  <div v-if="contract.dismissal_reason" class="text-caption text-medium-emphasis">
                    Причина: {{ contract.dismissal_reason }}
                  </div>
                </td>
                <td class="text-right">{{ formatNumber(contract.salary, 2) }} ₽</td>
              </tr>
              <tr v-if="!employee.contracts.length"><td colspan="4" class="text-medium-emphasis">Договоров нет.</td></tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>
      <v-col cols="12" lg="6">
        <v-card>
          <v-card-item title="Закрепления за клетками">
            <template #append>
              <v-btn
                v-if="isDirector && activeContract(employee)"
                size="small"
                color="primary"
                prepend-icon="mdi-plus"
                @click="openDialog(assignmentDialog)"
              >
                Закрепить
              </v-btn>
            </template>
          </v-card-item>
          <v-table density="compact">
            <thead>
              <tr><th>Клетка</th><th>Период</th><th></th></tr>
            </thead>
            <tbody>
              <tr v-for="row in sortedAssignments" :key="row.id">
                <td>{{ cageLabel(row.cage) }}</td>
                <td>{{ formatDate(row.assigned_from) }} — {{ row.assigned_to ? formatDate(row.assigned_to) : 'н. в.' }}</td>
                <td class="text-right">
                  <v-btn
                    v-if="isDirector && !row.assigned_to"
                    size="small"
                    variant="text"
                    color="error"
                    @click="openDialog(endDialog, { assignment: row })"
                  >
                    Снять
                  </v-btn>
                </td>
              </tr>
              <tr v-if="!sortedAssignments.length"><td colspan="3" class="text-medium-emphasis">Закреплений нет.</td></tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>
    </v-row>

    <form-dialog
      v-model="contractDialog.open"
      title="Новый договор"
      :loading="contractDialog.loading"
      :error="contractDialog.error"
      @save="saveContract"
    >
      <v-text-field v-model="contractDialog.form.contract_number" label="Номер договора" :rules="[rules.required]" />
      <v-text-field v-model="contractDialog.form.signed_at" label="Подписан" type="date" :rules="[rules.required]" />
      <v-text-field v-model="contractDialog.form.started_at" label="Начало работы" type="date" :rules="[rules.required]" />
      <v-text-field
        v-model="contractDialog.form.salary"
        label="Зарплата, ₽"
        type="number"
        :rules="[rules.required, rules.nonNegative]"
      />
    </form-dialog>

    <form-dialog
      v-model="assignmentDialog.open"
      title="Закрепление за клеткой"
      :loading="assignmentDialog.loading"
      :error="assignmentDialog.error"
      @save="saveAssignment"
    >
      <v-autocomplete v-model="assignmentDialog.form.cage" :items="cageItems" label="Клетка" :rules="[rules.required]" />
      <v-text-field v-model="assignmentDialog.form.assigned_from" label="С" type="date" :rules="[rules.required]" />
      <v-text-field v-model="assignmentDialog.form.assigned_to" label="По (необязательно)" type="date" clearable />
    </form-dialog>

    <form-dialog
      v-model="endDialog.open"
      title="Снять закрепление"
      :loading="endDialog.loading"
      :error="endDialog.error"
      save-text="Снять"
      color="error"
      @save="endAssignment"
    >
      <p class="mb-4">{{ cageLabel(endDialog.form.assignment?.cage) }}</p>
      <v-text-field v-model="endDialog.form.assigned_to" label="Последний день" type="date" :rules="[rules.required]" />
    </form-dialog>
  </v-container>
</template>

<script>
import { errorText, fetchAll, http } from '@/api/http'
import FormDialog from '@/components/FormDialog.vue'
import { auth } from '@/stores/auth'
import { activeContract, currentAssignments } from '@/utils/employees'
import { cageLabel, formatDate, formatNumber, today } from '@/utils/format'
import { clean, dialogState, openDialog, rules, submitDialog } from '@/utils/forms'

export default {
  name: 'EmployeeDetailView',
  components: { FormDialog },
  props: { id: { type: String, required: true } },
  data() {
    return {
      employee: null,
      cages: [],
      error: '',
      rules,
      contractDialog: dialogState({ contract_number: '', signed_at: today(), started_at: today(), salary: '' }),
      assignmentDialog: dialogState({ cage: null, assigned_from: today(), assigned_to: '' }),
      endDialog: dialogState({ assignment: null, assigned_to: today() }),
    }
  },
  computed: {
    isDirector() {
      return auth.isDirector.value
    },
    cageItems() {
      return this.cages.map((cage) => ({ value: cage.id, title: cageLabel(cage) }))
    },
    sortedAssignments() {
      return [...this.employee.cage_assignments].sort((a, b) => b.assigned_from.localeCompare(a.assigned_from))
    },
  },
  watch: {
    id: 'load',
  },
  mounted() {
    this.load()
  },
  methods: {
    activeContract,
    currentAssignments,
    cageLabel,
    formatDate,
    formatNumber,
    openDialog,
    async load() {
      this.error = ''
      try {
        const [employee, cages] = await Promise.all([
          http.get(`/api/employees/${this.id}/`).then((r) => r.data),
          fetchAll('/api/cages/'),
        ])
        this.employee = employee
        this.cages = cages
      } catch (error) {
        this.error = errorText(error)
      }
    },
    async saveContract() {
      const ok = await submitDialog(
        this.contractDialog,
        (form) => http.post('/api/contracts/', { ...form, employee: this.employee.id }),
        'Договор добавлен.',
      )
      if (ok) this.load()
    },
    async saveAssignment() {
      const ok = await submitDialog(
        this.assignmentDialog,
        (form) => http.post('/api/employee-cage-assignments/', { ...clean(form), employee: this.employee.id }),
        'Работник закреплён за клеткой.',
      )
      if (ok) this.load()
    },
    async endAssignment() {
      const ok = await submitDialog(
        this.endDialog,
        ({ assignment, assigned_to }) =>
          http.patch(`/api/employee-cage-assignments/${assignment.id}/`, { assigned_to }),
        'Закрепление снято.',
      )
      if (ok) this.load()
    },
  },
}
</script>

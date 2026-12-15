<template>
  <v-container fluid>
    <div class="d-flex align-center mb-2 ga-4 flex-wrap">
      <v-btn-toggle v-model="status" mandatory color="primary" variant="outlined" divided>
        <v-btn value="active">Работают</v-btn>
        <v-btn value="dismissed">Уволены</v-btn>
        <v-btn value="all">Все</v-btn>
      </v-btn-toggle>
      <v-text-field
        v-model="search"
        label="Поиск по ФИО"
        prepend-inner-icon="mdi-magnify"
        density="compact"
        hide-details
        style="max-width: 320px"
      />
      <v-spacer />
      <v-btn v-if="isDirector" color="primary" prepend-icon="mdi-account-plus" @click="openCreate">
        Принять работника
      </v-btn>
    </div>
    <v-alert v-if="!isDirector" type="info" variant="tonal" density="compact" class="mb-4">
      Приём, изменение и увольнение работников доступны директору.
    </v-alert>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-card>
      <v-data-table
        :headers="headers"
        :items="filtered"
        :search="search"
        :loading="loading"
        items-per-page="25"
        hover
        @click:row="(_, { item }) => $router.push({ name: 'employee', params: { id: item.id } })"
      >
        <template #item.user="{ item }">{{ item.user?.username ?? '—' }}</template>
        <template #item.contract="{ item }">
          <template v-if="activeContract(item)">
            № {{ activeContract(item).contract_number }}, с {{ formatDate(activeContract(item).started_at) }}
          </template>
          <v-chip v-else size="small" color="grey">Уволен</v-chip>
        </template>
        <template #item.cages="{ item }">
          <v-chip v-for="row in currentAssignments(item)" :key="row.id" size="small" class="mr-1">
            {{ cageLabel(row.cage) }}
          </v-chip>
          <span v-if="!currentAssignments(item).length" class="text-medium-emphasis">нет</span>
        </template>
        <template #item.actions="{ item }">
          <div v-if="isDirector" class="d-flex justify-end" @click.stop>
            <v-btn icon="mdi-pencil" size="small" variant="text" title="Изменить" @click="openEdit(item)" />
            <v-btn
              v-if="activeContract(item)"
              icon="mdi-account-off-outline"
              size="small"
              variant="text"
              color="error"
              title="Уволить"
              @click="openDismiss(item)"
            />
          </div>
        </template>
      </v-data-table>
    </v-card>

    <form-dialog
      v-model="employeeDialog.open"
      :title="employeeDialog.form.id ? 'Изменить данные работника' : 'Приём работника'"
      :loading="employeeDialog.loading"
      :error="employeeDialog.error"
      @save="saveEmployee"
    >
      <v-text-field v-model="employeeDialog.form.full_name" label="ФИО" :rules="[rules.required]" />
      <v-row dense>
        <v-col cols="5">
          <v-text-field
            v-model="employeeDialog.form.passport_series"
            label="Серия паспорта"
            :rules="employeeDialog.form.id ? [] : [rules.required]"
            :hint="employeeDialog.form.id ? 'Оставьте пустым, чтобы не менять' : ''"
            persistent-hint
          />
        </v-col>
        <v-col cols="7">
          <v-text-field
            v-model="employeeDialog.form.passport_number"
            label="Номер паспорта"
            :rules="employeeDialog.form.id ? [] : [rules.required]"
          />
        </v-col>
      </v-row>
      <v-text-field v-model="employeeDialog.form.passport_issued_by" label="Кем выдан" />
      <v-text-field v-model="employeeDialog.form.passport_issued_at" label="Дата выдачи" type="date" />
      <v-text-field
        v-model.number="employeeDialog.form.user"
        label="ID учётной записи (необязательно)"
        type="number"
        hint="Работник видит свой ID на странице «Профиль»"
        persistent-hint
        clearable
      />
      <template v-if="!employeeDialog.form.id">
        <div class="text-subtitle-2 mt-4 mb-2">Трудовой договор</div>
        <v-text-field v-model="employeeDialog.form.contract_number" label="Номер договора" :rules="[rules.required]" />
        <v-row dense>
          <v-col cols="6">
            <v-text-field v-model="employeeDialog.form.signed_at" label="Подписан" type="date" :rules="[rules.required]" />
          </v-col>
          <v-col cols="6">
            <v-text-field v-model="employeeDialog.form.started_at" label="Начало работы" type="date" :rules="[rules.required]" />
          </v-col>
        </v-row>
        <v-text-field
          v-model="employeeDialog.form.salary"
          label="Зарплата, ₽"
          type="number"
          :rules="[rules.required, rules.nonNegative]"
        />
      </template>
    </form-dialog>

    <form-dialog
      v-model="dismissDialog.open"
      :title="`Увольнение: ${dismissDialog.form.employee?.full_name}`"
      :loading="dismissDialog.loading"
      :error="dismissDialog.error"
      save-text="Уволить"
      color="error"
      @save="dismiss"
    >
      <p class="mb-4 text-medium-emphasis">
        Договор и закрепления за клетками закроются этой датой. Если клетка с курами останется без работника,
        сервер откажет — сначала закрепите за ней другого работника.
      </p>
      <v-text-field v-model="dismissDialog.form.ended_at" label="Дата увольнения" type="date" :rules="[rules.required]" />
      <v-textarea v-model="dismissDialog.form.dismissal_reason" label="Причина" rows="2" :rules="[rules.required]" />
    </form-dialog>
  </v-container>
</template>

<script>
import { errorText, fetchAll, http } from '@/api/http'
import FormDialog from '@/components/FormDialog.vue'
import { auth } from '@/stores/auth'
import { activeContract, currentAssignments } from '@/utils/employees'
import { cageLabel, formatDate, today } from '@/utils/format'
import { clean, dialogState, openDialog, rules, submitDialog } from '@/utils/forms'

export default {
  name: 'EmployeesView',
  components: { FormDialog },
  data() {
    return {
      employees: [],
      status: 'active',
      search: '',
      loading: false,
      error: '',
      rules,
      headers: [
        { title: 'ФИО', key: 'full_name' },
        { title: 'Учётная запись', key: 'user', sortable: false },
        { title: 'Договор', key: 'contract', sortable: false },
        { title: 'Клетки сейчас', key: 'cages', sortable: false },
        { title: '', key: 'actions', sortable: false, align: 'end' },
      ],
      employeeDialog: dialogState({
        full_name: '',
        passport_series: '',
        passport_number: '',
        passport_issued_by: '',
        passport_issued_at: '',
        user: null,
        contract_number: '',
        signed_at: today(),
        started_at: today(),
        salary: '',
      }),
      dismissDialog: dialogState({ employee: null, ended_at: today(), dismissal_reason: '' }),
    }
  },
  computed: {
    isDirector() {
      return auth.isDirector.value
    },
    filtered() {
      if (this.status === 'all') return this.employees
      return this.employees.filter((e) => Boolean(activeContract(e)) === (this.status === 'active'))
    },
  },
  mounted() {
    this.load()
  },
  methods: {
    activeContract,
    currentAssignments,
    cageLabel,
    formatDate,
    async load() {
      this.loading = true
      this.error = ''
      try {
        this.employees = await fetchAll('/api/employees/')
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
    openCreate() {
      openDialog(this.employeeDialog)
    },
    openEdit(employee) {
      openDialog(this.employeeDialog, {
        id: employee.id,
        full_name: employee.full_name,
        passport_issued_by: employee.passport_issued_by,
        passport_issued_at: employee.passport_issued_at ?? '',
        user: employee.user?.id ?? null,
      })
    },
    openDismiss(employee) {
      openDialog(this.dismissDialog, { employee })
    },
    // Приём: создаём работника, затем его первый договор.
    async saveEmployee() {
      const ok = await submitDialog(
        this.employeeDialog,
        async (form) => {
          const { contract_number, signed_at, started_at, salary, id, createdId, ...employee } = clean(form)
          if (id) {
            // Паспорт отправляем, только если его ввели заново: сервер его не показывает.
            if (!employee.passport_series) delete employee.passport_series
            if (!employee.passport_number) delete employee.passport_number
            await http.patch(`/api/employees/${id}/`, employee)
            return
          }
          // Если работник уже создан, а договор не сохранился, повтор создаёт только договор.
          let employeeId = createdId
          if (!employeeId) {
            employeeId = (await http.post('/api/employees/', employee)).data.id
            this.employeeDialog.form.createdId = employeeId
            this.load()
          }
          await http.post('/api/contracts/', { employee: employeeId, contract_number, signed_at, started_at, salary })
        },
        'Данные работника сохранены.',
      )
      if (ok) this.load()
    },
    async dismiss() {
      const ok = await submitDialog(
        this.dismissDialog,
        ({ employee, ended_at, dismissal_reason }) =>
          http.post(`/api/employees/${employee.id}/dismiss/`, { ended_at, dismissal_reason }),
        'Работник уволен.',
      )
      if (ok) this.load()
    },
  },
}
</script>

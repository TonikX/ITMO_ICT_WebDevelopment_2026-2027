<template>
  <v-container fluid>
    <v-card class="mb-4">
      <v-card-text>
        <v-row dense align="center">
          <v-col cols="12" sm="6" md="3">
            <v-select v-model="filters.breed" :items="breedItems" label="Порода" clearable hide-details />
          </v-col>
          <v-col cols="12" sm="6" md="3">
            <v-select v-model="filters.workshop" :items="workshopItems" label="Цех" clearable hide-details />
          </v-col>
          <v-col cols="12" sm="6" md="3">
            <v-select v-model="filters.cage" :items="cageItems" label="Клетка" clearable hide-details />
          </v-col>
          <v-col cols="12" sm="6" md="3">
            <v-btn-toggle v-model="filters.status" mandatory color="primary" variant="outlined" divided>
              <v-btn value="active">В учёте</v-btn>
              <v-btn value="removed">Выбыли</v-btn>
              <v-btn value="">Все</v-btn>
            </v-btn-toggle>
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <div class="d-flex align-center mb-2">
      <div class="text-medium-emphasis">Найдено: {{ chickens.length }}</div>
      <v-spacer />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreate">Добавить курицу</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-card>
      <v-data-table
        :headers="headers"
        :items="chickens"
        :loading="loading"
        items-per-page="25"
        hover
        @click:row="(_, { item }) => $router.push({ name: 'chicken', params: { id: item.id } })"
      >
        <template #item.id="{ item }">#{{ item.id }}</template>
        <template #item.breed="{ item }">{{ item.breed.name }}</template>
        <template #item.birth_date="{ item }">{{ formatDate(item.birth_date) }}</template>
        <template #item.cage="{ item }">{{ cageLabel(item.current_assignment?.cage) }}</template>
        <template #item.latest_weight_grams="{ item }">
          {{ item.latest_weight_grams ? `${formatNumber(item.latest_weight_grams)} г` : '—' }}
        </template>
        <template #item.status="{ item }">
          <v-chip v-if="item.removed_at" size="small" color="grey">
            {{ label(REMOVAL_REASONS, item.removal_reason) }} {{ formatDate(item.removed_at) }}
          </v-chip>
          <v-chip v-else size="small" color="success">В учёте</v-chip>
        </template>
        <template #item.actions="{ item }">
          <div v-if="!item.removed_at" class="d-flex justify-end" @click.stop>
            <v-btn icon="mdi-swap-horizontal" size="small" variant="text" title="Пересадить" @click="openMove(item)" />
            <v-btn
              icon="mdi-account-remove-outline"
              size="small"
              variant="text"
              color="error"
              title="Вывести из учёта"
              @click="openRemove(item)"
            />
          </div>
        </template>
      </v-data-table>
    </v-card>

    <form-dialog
      v-model="createDialog.open"
      title="Новая курица"
      :loading="createDialog.loading"
      :error="createDialog.error"
      @save="create"
    >
      <v-select v-model="createDialog.form.breed" :items="breedItems" label="Порода" :rules="[rules.required]" />
      <v-text-field v-model="createDialog.form.birth_date" label="Дата рождения" type="date" :rules="[rules.required]" />
      <v-text-field v-model="createDialog.form.arrived_at" label="Дата прибытия" type="date" :rules="[rules.required]" />
      <v-select
        v-model="createDialog.form.cage"
        :items="freeCageItems"
        label="Клетка (необязательно)"
        hint="Курица будет посажена в клетку с даты прибытия"
        persistent-hint
        clearable
      />
    </form-dialog>

    <form-dialog
      v-model="moveDialog.open"
      :title="`Пересадка курицы #${moveDialog.form.chicken?.id}`"
      :loading="moveDialog.loading"
      :error="moveDialog.error"
      @save="move"
    >
      <p class="mb-4">Сейчас: {{ cageLabel(moveDialog.form.chicken?.current_assignment?.cage) }}</p>
      <v-select
        v-model="moveDialog.form.cage"
        :items="freeCageItems.filter((item) => item.value !== moveDialog.form.chicken?.current_assignment?.cage.id)"
        label="Новая клетка"
        :rules="[rules.required]"
      />
      <v-text-field v-model="moveDialog.form.date" label="Дата пересадки" type="date" :rules="[rules.required]" />
    </form-dialog>

    <form-dialog
      v-model="removeDialog.open"
      :title="`Вывод курицы #${removeDialog.form.chicken?.id} из учёта`"
      :loading="removeDialog.loading"
      :error="removeDialog.error"
      save-text="Вывести"
      color="error"
      @save="remove"
    >
      <v-text-field v-model="removeDialog.form.removed_at" label="Дата выбытия" type="date" :rules="[rules.required]" />
      <v-select
        v-model="removeDialog.form.removal_reason"
        :items="REMOVAL_REASONS"
        label="Причина"
        :rules="[rules.required]"
      />
    </form-dialog>
  </v-container>
</template>

<script>
import { errorText, fetchAll, http } from '@/api/http'
import FormDialog from '@/components/FormDialog.vue'
import { cageLabel, formatDate, formatNumber, label, REMOVAL_REASONS, today } from '@/utils/format'
import { dayBefore, dialogState, openDialog, rules, submitDialog } from '@/utils/forms'

export default {
  name: 'ChickensView',
  components: { FormDialog },
  data() {
    const query = this.$route.query
    return {
      chickens: [],
      breeds: [],
      workshops: [],
      cages: [],
      loading: false,
      error: '',
      rules,
      REMOVAL_REASONS,
      filters: {
        breed: query.breed ? Number(query.breed) : null,
        workshop: query.workshop ? Number(query.workshop) : null,
        cage: query.cage ? Number(query.cage) : null,
        status: query.status ?? 'active',
      },
      headers: [
        { title: 'ID', key: 'id' },
        { title: 'Порода', key: 'breed', sortable: false },
        { title: 'Дата рождения', key: 'birth_date' },
        { title: 'Клетка', key: 'cage', sortable: false },
        { title: 'Последний вес', key: 'latest_weight_grams' },
        { title: 'Статус', key: 'status', sortable: false },
        { title: '', key: 'actions', sortable: false, align: 'end' },
      ],
      createDialog: dialogState({ breed: null, birth_date: '', arrived_at: today(), cage: null }),
      moveDialog: dialogState({ chicken: null, cage: null, date: today() }),
      removeDialog: dialogState({ chicken: null, removed_at: today(), removal_reason: null }),
    }
  },
  computed: {
    breedItems() {
      return this.breeds.map((b) => ({ value: b.id, title: b.name }))
    },
    workshopItems() {
      return this.workshops.map((w) => ({ value: w.id, title: `Цех ${w.workshop_number} ${w.name}` }))
    },
    cageItems() {
      return this.cages
        .filter((c) => !this.filters.workshop || c.workshop === this.filters.workshop)
        .map((c) => ({ value: c.id, title: cageLabel(c) }))
    },
    // Для посадки показываем только клетки со свободными местами.
    freeCageItems() {
      return this.cages
        .filter((c) => c.current_chickens.length < c.capacity_chickens)
        .map((c) => ({
          value: c.id,
          title: `${cageLabel(c)} (${c.current_chickens.length}/${c.capacity_chickens})`,
        }))
    },
  },
  watch: {
    filters: {
      deep: true,
      handler() {
        const query = Object.fromEntries(
          Object.entries(this.filters).filter(([, value]) => value !== null && value !== undefined),
        )
        this.$router.replace({ query })
        this.loadChickens()
      },
    },
  },
  async mounted() {
    try {
      ;[this.breeds, this.workshops, this.cages] = await Promise.all([
        fetchAll('/api/breeds/'),
        fetchAll('/api/workshops/'),
        fetchAll('/api/cages/'),
      ])
    } catch (error) {
      this.error = errorText(error)
    }
    this.loadChickens()
  },
  methods: {
    cageLabel,
    formatDate,
    formatNumber,
    label,
    async loadChickens() {
      this.loading = true
      this.error = ''
      try {
        const params = Object.fromEntries(Object.entries(this.filters).filter(([, value]) => value))
        this.chickens = await fetchAll('/api/chickens/', params)
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
    async refresh() {
      this.cages = await fetchAll('/api/cages/')
      await this.loadChickens()
    },
    openCreate() {
      openDialog(this.createDialog)
    },
    openMove(chicken) {
      openDialog(this.moveDialog, { chicken })
    },
    openRemove(chicken) {
      openDialog(this.removeDialog, { chicken })
    },
    async create() {
      const ok = await submitDialog(
        this.createDialog,
        async ({ breed, birth_date, arrived_at, cage, createdId }) => {
          // Если курица уже создана, а посадка не удалась, повтор только сажает её в клетку.
          let chickenId = createdId
          if (!chickenId) {
            chickenId = (await http.post('/api/chickens/', { breed, birth_date, arrived_at })).data.id
            this.createDialog.form.createdId = chickenId
            this.loadChickens()
          }
          if (cage) {
            await http.post('/api/chicken-cage-assignments/', { chicken: chickenId, cage, valid_from: arrived_at })
          }
        },
        'Курица добавлена.',
      )
      if (ok) this.refresh()
    },
    // Пересадка: закрываем текущее назначение днём раньше и открываем новое с выбранной даты.
    async move() {
      const ok = await submitDialog(
        this.moveDialog,
        async ({ chicken, cage, date }) => {
          const current = chicken.current_assignment
          if (current) {
            await http.patch(`/api/chicken-cage-assignments/${current.id}/`, { valid_to: dayBefore(date) })
          }
          try {
            await http.post('/api/chicken-cage-assignments/', { chicken: chicken.id, cage, valid_from: date })
          } catch (error) {
            if (current) {
              await http.patch(`/api/chicken-cage-assignments/${current.id}/`, { valid_to: current.valid_to })
            }
            throw error
          }
        },
        'Курица пересажена.',
      )
      if (ok) this.refresh()
    },
    async remove() {
      const ok = await submitDialog(
        this.removeDialog,
        ({ chicken, removed_at, removal_reason }) =>
          http.post(`/api/chickens/${chicken.id}/remove/`, { removed_at, removal_reason }),
        'Курица выведена из учёта.',
      )
      if (ok) this.refresh()
    },
  },
}
</script>

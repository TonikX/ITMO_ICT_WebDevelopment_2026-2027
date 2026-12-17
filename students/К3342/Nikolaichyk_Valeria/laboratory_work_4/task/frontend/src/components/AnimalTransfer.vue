<template>
  <v-btn
      color="secondary"
      class="mb-5 ml-3"
      @click="openDialog"
  >
    <v-icon start>mdi-swap-horizontal</v-icon>
    Переселить животное
  </v-btn>

  <v-dialog v-model="dialog" max-width="600" :persistent="saving">

    <v-card class="pa-6">

      <h2 class="mb-5">Переселение животного</h2>

      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-form @submit.prevent="transferAnimal">

        <v-select
            v-model="form.animal"
            :items="animals"
            item-title="name"
            item-value="id"
            label="Животное"
            variant="outlined"
            required
        />

        <v-text-field
            v-model="form.transfer_date"
            label="Дата переселения"
            type="date"
            variant="outlined"
            required
        />

        <v-text-field
            :model-value="currentEnclosureName"
            label="Текущий вольер"
            variant="outlined"
            readonly
        />

        <v-text-field
            :model-value="departmentName"
            label="Отдел животного"
            variant="outlined"
            readonly
        />

        <v-select
            v-model="form.enclosure"
            :items="availableEnclosures"
            item-title="displayName"
            item-value="id"
            label="Новый вольер"
            variant="outlined"
            :disabled="!validDate"
            no-data-text="Подходящие вольеры отсутствуют"
            required
        />

        <v-alert
            v-if="form.animal && !currentPlacement"
            type="warning"
            class="mb-4"
        >
          На выбранную дату у животного нет действующего размещения.
        </v-alert>

        <v-alert
            v-if="currentPlacement && !validDate"
            type="warning"
            class="mb-4"
        >
          Дата переселения должна быть позже даты заселения.
        </v-alert>

        <v-alert type="info" variant="tonal" class="mb-5">
          Предыдущее размещение будет автоматически завершено.
          История перемещений сохранится.
        </v-alert>

        <v-btn
            color="primary"
            type="submit"
            class="mr-3"
            :loading="saving"
            :disabled="!validDate || !form.enclosure || saving"
        >
          Подтвердить переселение
        </v-btn>

        <v-btn
            variant="outlined"
            :disabled="saving"
            @click="dialog = false"
        >
          Отмена
        </v-btn>

      </v-form>

    </v-card>

  </v-dialog>
</template>

<script>
import api from '../api'

export default {
  props: {
    animals: Array,
    enclosures: Array,
    buildings: Array,
    departments: Array,
    placements: Array
  },

  emits: ['transferred'],

  data() {
    return {
      dialog: false,
      saving: false,
      error: '',

      form: {
        animal: null,
        enclosure: null,
        transfer_date: ''
      }
    }
  },

  computed: {
    selectedAnimal() {
      return this.animals.find(
          item => item.id === this.form.animal
      )
    },

    currentPlacement() {
      const date = this.form.transfer_date

      if (!date || !this.form.animal) {
        return null
      }

      return this.placements.find(item =>
          item.animal === this.form.animal &&
          item.start_date <= date &&
          (!item.end_date || item.end_date > date)
      ) || null
    },

    validDate() {
      return Boolean(
          this.currentPlacement &&
          this.form.transfer_date > this.currentPlacement.start_date
      )
    },

    currentEnclosureName() {
      return this.enclosures.find(
          item => item.id === this.currentPlacement?.enclosure
      )?.name || 'Не определён'
    },

    departmentName() {
      return this.departments.find(
          item => item.id === this.selectedAnimal?.department
      )?.name || '—'
    },

    availableEnclosures() {
      if (!this.selectedAnimal || !this.validDate) {
        return []
      }

      const date = this.form.transfer_date
      const endDate = this.currentPlacement.end_date

      return this.enclosures.filter(enclosure => {

        const building = this.buildings.find(
            item => item.id === enclosure.building
        )

        if (
            building?.department !==
            this.selectedAnimal.department
        ) {
          return false
        }

        if (enclosure.id === this.currentPlacement.enclosure) {
          return false
        }

        if (enclosure.is_communal) {
          return true
        }

        const occupied = this.placements.some(item =>
            item.enclosure === enclosure.id &&
            (!item.end_date || item.end_date > date) &&
            (!endDate || item.start_date < endDate)
        )

        return !occupied

      }).map(enclosure => {

        const building = this.buildings.find(
            item => item.id === enclosure.building
        )

        return {
          ...enclosure,
          displayName: `${enclosure.name} — ${building?.name || ''}`
        }
      })
    }
  },

  watch: {
    'form.animal'() {
      this.form.enclosure = null
      this.error = ''
    },

    'form.transfer_date'() {
      this.form.enclosure = null
      this.error = ''
    }
  },

  methods: {
    openDialog() {
      this.error = ''

      this.form = {
        animal: null,
        enclosure: null,
        transfer_date: new Date().toLocaleDateString('sv-SE')
      }

      this.dialog = true
    },

    async transferAnimal() {
      this.error = ''

      if (!this.validDate || !this.form.enclosure) {
        this.error = 'Проверьте заполнение полей'
        return
      }

      this.saving = true

      try {
        await api.post(
            '/api/animal-enclosures/transfer/',
            this.form
        )

        this.dialog = false
        this.$emit('transferred')

      } catch (e) {
        const data = e.response?.data

        this.error = data?.detail
            ? String(data.detail)
            : data
                ? JSON.stringify(data)
                : 'Не удалось выполнить переселение'

      } finally {
        this.saving = false
      }
    }
  }
}
</script>
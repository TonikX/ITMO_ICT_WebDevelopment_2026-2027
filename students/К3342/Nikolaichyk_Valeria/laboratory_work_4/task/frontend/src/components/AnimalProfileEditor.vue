<template>
  <v-card class="pa-5 mb-5">

    <h2 class="mb-4">Дополнительные характеристики</h2>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="success" type="success" class="mb-4">
      {{ success }}
    </v-alert>

    <v-btn
        v-if="isBird"
        color="primary"
        @click="openForm('bird')"
    >
      <v-icon start>mdi-bird</v-icon>
      Редактировать сведения о зимовке
    </v-btn>

    <v-btn
        v-if="isReptile"
        color="primary"
        @click="openForm('reptile')"
    >
      <v-icon start>mdi-thermometer</v-icon>
      Редактировать сведения о рептилии
    </v-btn>

    <p v-if="!isBird && !isReptile">
      Для данной категории дополнительные характеристики не предусмотрены.
    </p>

    <v-dialog v-model="dialog" max-width="600">

      <v-card class="pa-6">

        <h2 class="mb-5">
          {{ type === 'bird'
              ? 'Сведения о зимовке'
              : 'Сведения о рептилии' }}
        </h2>

        <v-alert v-if="formError" type="error" class="mb-4">
          {{ formError }}
        </v-alert>

        <v-form @submit.prevent="saveProfile">

          <template v-if="type === 'bird'">

            <v-text-field
                v-model="form.wintering_code"
                label="Код места зимовки"
                variant="outlined"
            />

            <v-text-field
                v-model="form.wintering_country"
                label="Страна зимовки"
                variant="outlined"
            />

            <v-text-field
                v-model="form.departure_date"
                label="Дата улёта"
                type="date"
                variant="outlined"
                clearable
            />

            <v-text-field
                v-model="form.arrival_date"
                label="Дата прилёта"
                type="date"
                variant="outlined"
                clearable
            />

          </template>

          <template v-if="type === 'reptile'">

            <v-text-field
                v-model="form.normal_temperature"
                label="Нормальная температура, °C"
                type="number"
                step="0.01"
                variant="outlined"
                required
            />

            <v-text-field
                v-model="form.hibernation_start"
                label="Начало спячки"
                type="date"
                variant="outlined"
                clearable
            />

            <v-text-field
                v-model="form.hibernation_end"
                label="Окончание спячки"
                type="date"
                variant="outlined"
                clearable
            />

          </template>

          <v-btn
              color="primary"
              type="submit"
              class="mr-3"
              :loading="saving"
          >
            Сохранить
          </v-btn>

          <v-btn variant="outlined" @click="dialog = false">
            Отмена
          </v-btn>

          <v-btn
              v-if="exists"
              color="error"
              variant="text"
              class="mt-3"
              :disabled="saving"
              @click="deleteProfile"
          >
            Удалить характеристики
          </v-btn>

        </v-form>

      </v-card>

    </v-dialog>

  </v-card>
</template>

<script>
import api from '../api'

export default {
  props: {
    animalId: {
      type: Number,
      required: true
    },

    category: {
      type: String,
      default: ''
    },

    bird: {
      type: Object,
      default: null
    },

    reptile: {
      type: Object,
      default: null
    }
  },

  emits: ['updated'],

  data() {
    return {
      type: '',
      form: {},
      exists: false,
      dialog: false,
      saving: false,

      error: '',
      success: '',
      formError: ''
    }
  },

  computed: {
    isBird() {
      return ['птицы', 'birds', 'bird']
          .includes(this.category.trim().toLowerCase())
    },
    isReptile() {
      return ['рептилии', 'пресмыкающиеся', 'reptiles', 'reptile']
          .includes(this.category.trim().toLowerCase())
    },
    endpoint() {
      return this.type === 'bird'
          ? '/api/birds/'
          : '/api/reptiles/'
    }
  },

  methods: {
    openForm(type) {
      this.type = type
      this.formError = ''

      const current = type === 'bird'
          ? this.bird
          : this.reptile

      this.exists = Boolean(current)

      if (current) {
        this.form = { ...current }

      } else if (type === 'bird') {
        this.form = {
          animal: this.animalId,
          wintering_code: '',
          wintering_country: '',
          departure_date: null,
          arrival_date: null
        }

      } else {
        this.form = {
          animal: this.animalId,
          normal_temperature: '',
          hibernation_start: null,
          hibernation_end: null
        }
      }

      this.dialog = true
    },

    async saveProfile() {
      this.formError = ''
      this.success = ''
      this.error = ''

      const data = {
        ...this.form,
        animal: this.animalId
      }

      if (this.type === 'bird') {
        data.departure_date = data.departure_date || null
        data.arrival_date = data.arrival_date || null

        if (
            data.departure_date &&
            data.arrival_date &&
            data.arrival_date <= data.departure_date
        ) {
          this.formError = 'Дата прилёта должна быть позже даты улёта'
          return
        }

      } else {
        data.hibernation_start = data.hibernation_start || null
        data.hibernation_end = data.hibernation_end || null

        if (
            data.hibernation_start &&
            data.hibernation_end &&
            data.hibernation_end <= data.hibernation_start
        ) {
          this.formError = 'Окончание спячки должно быть позже её начала'
          return
        }
      }

      this.saving = true

      try {
        if (this.exists) {
          delete data.animal

          await api.patch(
              `${this.endpoint}${this.animalId}/`,
              data
          )
        } else {
          await api.post(this.endpoint, data)
        }

        this.dialog = false
        this.success = 'Характеристики успешно сохранены'
        this.$emit('updated')

      } catch (e) {
        this.formError = e.response?.data
            ? JSON.stringify(e.response.data)
            : 'Ошибка сохранения'
      } finally {
        this.saving = false
      }
    },

    async deleteProfile() {
      if (!confirm('Удалить дополнительные характеристики?')) {
        return
      }

      this.saving = true

      try {
        await api.delete(
            `${this.endpoint}${this.animalId}/`
        )

        this.dialog = false
        this.success = 'Характеристики удалены'
        this.$emit('updated')

      } catch (e) {
        this.formError = 'Ошибка удаления'
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
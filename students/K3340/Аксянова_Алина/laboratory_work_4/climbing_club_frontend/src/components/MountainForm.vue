<template>
  <v-card>
    <v-card-title>
      {{ selectedMountain ? 'Редактирование горы' : 'Добавление горы' }}
    </v-card-title>

    <v-card-text>
      <v-alert v-if="error" type="error" class="mb-4">
        {{ error }}
      </v-alert>

      <v-form @submit.prevent="saveMountain">
        <v-text-field
          v-model="mountain.name"
          label="Название"
          required
        />

        <v-text-field
          v-model="mountain.country"
          label="Страна"
          required
        />

        <v-text-field
          v-model="mountain.region"
          label="Регион"
          required
        />

        <v-text-field
          v-model.number="mountain.height_m"
          label="Высота, м"
          type="number"
          min="1"
          required
        />

        <v-btn
          type="submit"
          color="primary"
          :loading="saving"
        >
          {{ selectedMountain ? 'Сохранить изменения' : 'Добавить' }}
        </v-btn>

        <v-btn
          v-if="selectedMountain"
          class="ml-3"
          variant="outlined"
          :disabled="saving"
          @click="$emit('cancel')"
        >
          Отмена
        </v-btn>
      </v-form>
    </v-card-text>
  </v-card>
</template>

<script>
import api from '../api'

export default {
  name: 'MountainForm',

  props: {
    selectedMountain: Object
  },

  emits: ['saved', 'cancel'],

  data() {
    return {
      mountain: {
        name: '',
        country: '',
        region: '',
        height_m: null
      },
      error: '',
      saving: false
    }
  },

  watch: {
    selectedMountain: {
      immediate: true,

      handler(value) {
        this.error = ''

        if (value) {
          this.mountain = { ...value }
        } else {
          this.clearForm()
        }
      }
    }
  },

  methods: {
    clearForm() {
      this.mountain = {
        name: '',
        country: '',
        region: '',
        height_m: null
      }
    },

    async saveMountain() {
      if (this.saving) return

      this.error = ''

      const height = Number(this.mountain.height_m)

      if (
        !this.mountain.name.trim() ||
        !this.mountain.country.trim() ||
        !this.mountain.region.trim() ||
        !Number.isInteger(height) ||
        height < 1
      ) {
        this.error = 'Заполните все поля корректно'
        return
      }

      this.saving = true

      const data = {
        name: this.mountain.name.trim(),
        country: this.mountain.country.trim(),
        region: this.mountain.region.trim(),
        height_m: height
      }

      try {
        if (this.selectedMountain) {
          await api.put(
            `api/mountains/${this.selectedMountain.id}/`,
            data
          )
        } else {
          await api.post('api/mountains/', data)
        }

        this.clearForm()
        this.$emit('saved')
      } catch (error) {
        this.error = 'Не удалось сохранить данные горы'
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
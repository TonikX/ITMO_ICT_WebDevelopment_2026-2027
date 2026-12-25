<template>
  <div>
    <h1 class="mb-4">Горы</h1>

    <v-alert
      v-if="error"
      type="error"
      class="mb-4"
    >
      {{ error }}
    </v-alert>

    <v-btn
      color="primary"
      class="mb-4"
      @click="loadMountains"
    >
      Обновить список
    </v-btn>

    <MountainList
      :mountains="mountains"
      @edit="editMountain"
      @delete="confirmDelete"
    />

    <MountainForm
      :selected-mountain="selectedMountain"
      @saved="onSaved"
      @cancel="selectedMountain = null"
    />

    <v-dialog v-model="dialog" max-width="450">
      <v-card>
        <v-card-title>Удаление горы</v-card-title>

        <v-card-text>
          Вы действительно хотите удалить гору
          «{{ mountainToDelete?.name }}»?
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn @click="dialog = false">
            Отмена
          </v-btn>

          <v-btn color="error" @click="deleteMountain">
            Удалить
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api from '../api'
import MountainList from '../components/MountainList.vue'
import MountainForm from '../components/MountainForm.vue'

export default {
  name: 'Mountains',

  components: {
    MountainList,
    MountainForm
  },

  data() {
    return {
      mountains: [],
      selectedMountain: null,
      mountainToDelete: null,
      dialog: false,
      error: ''
    }
  },

  mounted() {
    this.loadMountains()
  },

  methods: {
    async loadMountains() {
      this.error = ''

      try {
        const response = await api.get('api/mountains/')
        this.mountains = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить список гор'
      }
    },

    editMountain(mountain) {
      this.error = ''
      this.selectedMountain = mountain
    },

    async onSaved() {
      this.selectedMountain = null
      await this.loadMountains()
    },

    confirmDelete(mountain) {
      this.mountainToDelete = mountain
      this.dialog = true
    },

    async deleteMountain() {
      this.error = ''

      try {
        await api.delete(
          `api/mountains/${this.mountainToDelete.id}/`
        )

        if (this.selectedMountain?.id === this.mountainToDelete.id) {
          this.selectedMountain = null
        }

        await this.loadMountains()
      } catch (error) {
        this.error = error.response?.data?.detail ||
          'Не удалось удалить гору'
      } finally {
        this.dialog = false
        this.mountainToDelete = null
      }
    }
  }
}
</script>
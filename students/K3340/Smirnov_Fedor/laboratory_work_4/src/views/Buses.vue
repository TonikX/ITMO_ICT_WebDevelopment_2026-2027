<template>
  <section>
    <div class="page-title">
      <h1 class="text-h5">Автобусы</h1>
      <v-btn v-if="!form && !loading && !error" color="primary" @click="form = {}">
        {{ showTypes ? 'Добавить тип' : 'Добавить автобус' }}
      </v-btn>
    </div>
    <v-tabs v-model="showTypes" color="primary" class="mb-5">
      <v-tab :value="false" @click="form = null">Автобусы</v-tab>
      <v-tab :value="true" @click="form = null">Типы автобусов</v-tab>
    </v-tabs>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <v-progress-linear v-else-if="loading" indeterminate color="primary" aria-label="Загрузка" />
    <template v-else-if="showTypes">
      <EditForm v-if="form" title="Тип автобуса" url="/api/bus-types/" :id="form.bus_type_id"
                :fields="{ name: form.name, capacity: form.capacity }" @saved="load" @cancel="form = null">
        <v-col cols="12" sm="6">
          <v-text-field v-model.trim="form.name" label="Название" required maxlength="50" />
        </v-col>
        <v-col cols="12" sm="6">
          <v-text-field v-model.number="form.capacity" label="Вместимость, пасс." type="number" min="1" required />
        </v-col>
      </EditForm>
      <v-table v-else-if="types.length">
        <thead><tr><th>Тип</th><th>Вместимость, пасс.</th><th></th></tr></thead>
        <tbody>
          <tr v-for="type in types" :key="type.bus_type_id">
            <td>{{ type.name }}</td><td>{{ type.capacity }}</td>
            <td><v-btn color="primary" variant="text" @click="form = { ...type }">Изменить</v-btn></td>
          </tr>
        </tbody>
      </v-table>
      <p v-else class="empty">Типов автобусов пока нет.</p>
    </template>
    <template v-else>
      <EditForm v-if="form" title="Карточка автобуса" url="/api/buses/" :id="form.bus_id"
                :fields="{ ...form, retired_on: form.retired_on || null }" @saved="load" @cancel="form = null">
        <v-col cols="12" md="4">
          <v-text-field v-model.trim="form.plate" label="Госномер" required maxlength="9" placeholder="А123ВС78" />
        </v-col>
        <v-col cols="12" md="4">
          <v-select v-model="form.bus_type" label="Тип автобуса" :items="types" item-title="name" item-value="bus_type_id" required />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.retired_on" label="Дата списания" type="date" />
        </v-col>
      </EditForm>
      <v-table v-else-if="buses.length">
        <thead><tr><th>Госномер</th><th>Тип</th><th>Вместимость, пасс.</th><th>Дата списания</th><th></th></tr></thead>
        <tbody>
          <tr v-for="bus in buses" :key="bus.bus_id">
            <td><strong>{{ bus.plate }}</strong></td>
            <td>{{ types.find(type => type.bus_type_id === bus.bus_type)?.name }}</td>
            <td>{{ bus.capacity }}</td><td>{{ bus.retired_on || '—' }}</td>
            <td><v-btn color="primary" variant="text" @click="form = { ...bus }">Изменить</v-btn></td>
          </tr>
        </tbody>
      </v-table>
      <p v-else class="empty">Автобусов пока нет. Сначала добавьте тип автобуса.</p>
    </template>
  </section>
</template>

<script>
import EditForm from '@/components/EditForm.vue'
import { api, errorMessage } from '@/api'

export default {
  components: { EditForm },
  data() {
    return { buses: [], types: [], showTypes: false, form: null, loading: false, error: '' }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.form = null
      this.loading = true
      this.error = ''
      try {
        this.types = (await api.get('/api/bus-types/')).data
        this.buses = (await api.get('/api/buses/')).data
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

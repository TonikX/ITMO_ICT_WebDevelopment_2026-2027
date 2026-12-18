<template>
  <div>
    <h1 class="text-h5 mb-4">Справочники</h1>

    <v-tabs v-model="tab" class="mb-4">
      <v-tab value="types">Виды услуг</v-tab>
      <v-tab value="units">Единицы измерения</v-tab>
      <v-tab value="materials">Материалы</v-tab>
      <v-tab value="services">Услуги прайс-листа</v-tab>
    </v-tabs>

    <v-window v-model="tab">
      <v-window-item value="types">
        <DirectoryCrud
          title="Виды услуг"
          endpoint="/api/service-types/"
          :fields="[{ key: 'name', label: 'Название' }]"
          :columns="[{ key: 'name', label: 'Название' }]"
          @changed="loadLookups"
        />
      </v-window-item>

      <v-window-item value="units">
        <DirectoryCrud
          title="Единицы измерения"
          endpoint="/api/units/"
          :fields="[
            { key: 'name', label: 'Полное название' },
            { key: 'short_name', label: 'Сокращение' },
          ]"
          :columns="[
            { key: 'name', label: 'Название' },
            { key: 'short_name', label: 'Сокращение' },
          ]"
          @changed="loadLookups"
        />
      </v-window-item>

      <v-window-item value="materials">
        <DirectoryCrud
          title="Материалы"
          endpoint="/api/materials/"
          :fields="[{ key: 'name', label: 'Название' }]"
          :columns="[{ key: 'name', label: 'Название' }]"
          @changed="loadLookups"
        />
      </v-window-item>

      <v-window-item value="services">
        <div class="d-flex align-center mb-2">
          <v-btn color="primary" size="small" @click="openServiceCreate">Добавить услугу</v-btn>
        </div>
        <v-alert v-if="error" type="error" variant="tonal" class="mb-2">{{ error }}</v-alert>

        <v-table density="compact">
          <thead>
            <tr>
              <th>Код</th>
              <th>Название</th>
              <th>Вид услуги</th>
              <th>Ед. изм.</th>
              <th class="text-right">Цена, ₽</th>
              <th>Материалы</th>
              <th>Активна</th>
              <th />
            </tr>
          </thead>
          <tbody>
            <tr v-for="service in services" :key="service.id">
              <td>{{ service.code }}</td>
              <td>{{ service.name }}</td>
              <td>{{ service.service_type_name }}</td>
              <td>{{ service.unit_short_name }}</td>
              <td class="text-right">{{ money(service.price) }}</td>
              <td>{{ service.materials?.length || 0 }}</td>
              <td>{{ service.is_active ? 'Да' : 'Нет' }}</td>
              <td class="text-right">
                <v-btn size="small" variant="text" @click="openServiceEdit(service)">
                  Изменить
                </v-btn>
                <v-btn size="small" variant="text" @click="openComposition(service)">
                  Состав
                </v-btn>
              </td>
            </tr>
            <tr v-if="!services.length">
              <td colspan="8" class="text-center text-medium-emphasis py-3">Услуг нет</td>
            </tr>
          </tbody>
        </v-table>
      </v-window-item>
    </v-window>

    <v-dialog v-model="serviceDialog" max-width="520">
      <v-card>
        <v-card-title>{{ editingService ? 'Изменение услуги' : 'Новая услуга' }}</v-card-title>
        <v-card-text>
          <v-text-field v-model="serviceForm.code" label="Код" />
          <v-text-field v-model="serviceForm.name" label="Название" />
          <v-select
            v-model="serviceForm.service_type"
            :items="serviceTypes"
            item-title="name"
            item-value="id"
            label="Вид услуги"
          />
          <v-select
            v-model="serviceForm.unit"
            :items="units"
            item-title="name"
            item-value="id"
            label="Единица измерения"
          />
          <v-text-field v-model="serviceForm.price" label="Цена" type="number" step="0.01" />
          <v-checkbox v-model="serviceForm.is_active" label="Активна" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="serviceDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="savingService" @click="saveService">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="compositionDialog" max-width="620">
      <v-card v-if="compositionService">
        <v-card-title>Состав услуги {{ compositionService.code }}</v-card-title>
        <v-card-text>
          <v-alert v-if="compositionError" type="error" variant="tonal" class="mb-2">
            {{ compositionError }}
          </v-alert>
          <v-list density="compact">
            <v-list-item
              v-for="item in compositionItems"
              :key="item.id"
              :title="item.material_name"
            >
              <template #append>
                <v-btn
                  size="small"
                  variant="text"
                  color="error"
                  @click="removeMaterial(item)"
                >
                  Убрать
                </v-btn>
              </template>
            </v-list-item>
            <v-list-item v-if="!compositionItems.length" title="Материалы не заданы" />
          </v-list>
          <div class="d-flex align-center mt-3">
            <v-select
              v-model="addMaterialId"
              :items="availableMaterials"
              item-title="name"
              item-value="id"
              label="Добавить материал"
              density="compact"
              hide-details
            />
            <v-btn
              class="ml-2"
              color="primary"
              :disabled="!addMaterialId"
              :loading="savingComposition"
              @click="addMaterial"
            >
              Добавить
            </v-btn>
          </div>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="compositionDialog = false">Закрыть</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api, { getAll } from '@/api'
import DirectoryCrud from '@/components/DirectoryCrud.vue'
import { errorText, money } from '@/format'

export default {
  name: 'DirectoriesView',
  components: { DirectoryCrud },
  data() {
    return {
      tab: 'types',
      serviceTypes: [],
      units: [],
      materials: [],
      services: [],
      error: '',
      serviceDialog: false,
      editingService: null,
      serviceForm: {},
      savingService: false,
      compositionDialog: false,
      compositionService: null,
      compositionItems: [],
      savingComposition: false,
      compositionError: '',
      addMaterialId: null,
    }
  },
  computed: {
    availableMaterials() {
      const used = new Set(this.compositionItems.map((item) => item.material))
      return this.materials.filter((material) => !used.has(material.id))
    },
  },
  async mounted() {
    await this.loadLookups()
  },
  methods: {
    money,
    async loadLookups() {
      try {
        const [serviceTypes, units, materials, services] = await Promise.all([
          getAll('/api/service-types/'),
          getAll('/api/units/'),
          getAll('/api/materials/'),
          getAll('/api/services/'),
        ])
        this.serviceTypes = serviceTypes
        this.units = units
        this.materials = materials
        this.services = services
      } catch (error) {
        this.error = errorText(error)
      }
    },
    openServiceCreate() {
      this.editingService = null
      this.serviceForm = {
        code: '',
        name: '',
        service_type: null,
        unit: null,
        price: 0,
        is_active: true,
      }
      this.serviceDialog = true
    },
    openServiceEdit(service) {
      this.editingService = service
      this.serviceForm = {
        code: service.code,
        name: service.name,
        service_type: service.service_type,
        unit: service.unit,
        price: Number(service.price),
        is_active: service.is_active,
      }
      this.serviceDialog = true
    },
    async saveService() {
      this.savingService = true
      this.error = ''
      try {
        if (this.editingService) {
          await api.patch(`/api/services/${this.editingService.id}/`, this.serviceForm)
        } else {
          await api.post('/api/services/', this.serviceForm)
        }
        this.serviceDialog = false
        await this.loadLookups()
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.savingService = false
      }
    },
    async openComposition(service) {
      this.compositionService = service
      this.compositionError = ''
      this.addMaterialId = null
      await this.loadComposition()
      this.compositionDialog = true
    },
    async loadComposition() {
      const all = await getAll('/api/service-materials/')
      this.compositionItems = all.filter(
        (item) => item.service === this.compositionService.id,
      )
    },
    async addMaterial() {
      this.savingComposition = true
      this.compositionError = ''
      try {
        await api.post('/api/service-materials/', {
          service: this.compositionService.id,
          material: this.addMaterialId,
        })
        this.addMaterialId = null
        await this.loadComposition()
        await this.loadLookups()
      } catch (error) {
        this.compositionError = errorText(error)
      } finally {
        this.savingComposition = false
      }
    },
    async removeMaterial(item) {
      this.compositionError = ''
      try {
        await api.delete(`/api/service-materials/${item.id}/`)
        await this.loadComposition()
        await this.loadLookups()
      } catch (error) {
        this.compositionError = errorText(error)
      }
    },
  },
}
</script>

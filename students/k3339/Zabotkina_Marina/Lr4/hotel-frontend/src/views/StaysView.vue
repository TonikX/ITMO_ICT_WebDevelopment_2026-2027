<template>
  <div>
    <div class="d-flex flex-wrap justify-space-between align-end mb-2 ga-3">
      <div>
        <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
        <h1 class="kasumori-page-title">Проживания и заселение</h1>
      </div>
      <v-btn height="42" class="kasumori-btn" prepend-icon="mdi-key-variant" @click="openCheckInDialog">
        Поселить клиента
      </v-btn>
    </div>
    <hr class="kasumori-divider" />

    <v-alert v-if="errorMsg" variant="flat" class="kasumori-alert-error mb-4" closable @click:close="errorMsg = ''">
      {{ errorMsg }}
    </v-alert>

    <v-table class="kasumori-table">
      <thead>
        <tr>
          <th>Клиент</th>
          <th>Номер</th>
          <th>Дата поселения</th>
          <th>Дата выселения</th>
          <th>Дней</th>
          <th>Итого стоимость</th>
          <th>Статус</th>
          <th class="text-right">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="s in stays" :key="s.stay_id">
          <td>
            <strong>{{ s.client_info?.last_name }} {{ s.client_info?.first_name }}</strong>
            <div style="font-size: 11px; color: #75716B;">{{ s.client_info?.city_name }}</div>
          </td>
          <td style="white-space: nowrap;">
            <strong>№ {{ s.room_info?.room_number }}</strong>
            <div style="font-size: 11px; color: #75716B;">{{ s.room_info?.type_info?.type_name }}</div>
          </td>
          <td style="white-space: nowrap;">{{ s.check_in_date }}</td>
          <td style="white-space: nowrap;">{{ s.check_out_date || '—' }}</td>
          <td>{{ s.total_days }}</td>
          <td style="color: #3A4D39; font-weight: 900; white-space: nowrap;">
            {{ Number(s.total_cost || 0).toLocaleString('ru-RU') }} ₽
          </td>
          <td>
            <span :class="s.check_out_date ? 'ks-badge ks-badge-muted' : 'ks-badge ks-badge-success'">
              {{ s.check_out_date ? 'Выселен' : 'Проживает' }}
            </span>
          </td>
          <td class="text-right">
            <div class="d-inline-flex align-center justify-end ga-2" style="white-space: nowrap;">
              <v-btn
                v-if="!s.check_out_date"
                size="small"
                class="kasumori-btn"
                height="32"
                @click="openCheckOutDialog(s)"
              >
                Выселить
              </v-btn>
              <v-btn size="small" variant="text" color="#C25E3E" @click="deleteStay(s)">
                Удалить
              </v-btn>
            </div>
          </td>
        </tr>
        <tr v-if="!stays.length">
          <td colspan="8" class="text-center py-6" style="color: #99948D;">Записей о проживании нет</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="checkInDialog" max-width="480">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-4">Заселение клиента</div>
        <v-form @submit.prevent="submitCheckIn">
          <div class="mb-3">
            <label class="kasumori-label">Клиент</label>
            <v-select
              v-model="checkInForm.client"
              :items="clients"
              :item-title="(c) => `${c.last_name} ${c.first_name} (${c.doc_number})`"
              item-value="client_id"
              placeholder="Выберите клиента"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
            />
          </div>
          <div class="mb-3">
            <label class="kasumori-label">Свободный номер</label>
            <v-select
              v-model="checkInForm.room"
              :items="freeRooms"
              :item-title="(r) => `№${r.room_number} — ${r.type_info?.type_name} (${r.type_info?.price_per_day} ₽/сут.)`"
              item-value="room_id"
              placeholder="Выберите свободный номер"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
            />
          </div>
          <div class="mb-5">
            <label class="kasumori-label">Дата заезда</label>
            <v-text-field
              v-model="checkInForm.check_in_date"
              type="date"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
              required
            />
          </div>
          <div class="d-flex justify-end ga-2">
            <v-btn class="kasumori-btn-outline" height="40" @click="checkInDialog = false">Отмена</v-btn>
            <v-btn
              type="submit"
              class="kasumori-btn"
              height="40"
              :loading="saving"
              :disabled="!checkInForm.client || !checkInForm.room"
            >
              Заселить
            </v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>

    <v-dialog v-model="checkOutDialog" max-width="420">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-3">
          Выселение: №{{ selectedStay?.room_info?.room_number }}
        </div>
        <p class="mb-4" style="font-size: 13px; color: #4B4843;">
          Клиент: <strong>{{ selectedStay?.client_info?.last_name }} {{ selectedStay?.client_info?.first_name }}</strong>
        </p>
        <v-form @submit.prevent="submitCheckOut">
          <div class="mb-5">
            <label class="kasumori-label">Дата выезда</label>
            <v-text-field
              v-model="checkOutDate"
              type="date"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
              required
            />
          </div>
          <div class="d-flex justify-end ga-2">
            <v-btn class="kasumori-btn-outline" height="40" @click="checkOutDialog = false">Отмена</v-btn>
            <v-btn type="submit" class="kasumori-btn" height="40" :loading="saving">Подтвердить выезд</v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { formatApiError } from '@/services/api'

const stays = ref([])
const clients = ref([])
const freeRooms = ref([])
const errorMsg = ref('')
const saving = ref(false)

const todayStr = () => new Date().toISOString().slice(0, 10)

const checkInDialog = ref(false)
const checkInForm = ref({ client: null, room: null, check_in_date: todayStr() })

const checkOutDialog = ref(false)
const selectedStay = ref(null)
const checkOutDate = ref(todayStr())

async function loadData() {
  try {
    const [sRes, cRes, frRes] = await Promise.all([
      api.get('/api/stays/'),
      api.get('/api/clients/'),
      api.get('/api/queries/free-rooms/'),
    ])
    stays.value = sRes.data
    clients.value = cRes.data
    freeRooms.value = frRes.data.free_rooms || []
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

function openCheckInDialog() {
  checkInForm.value = { client: null, room: null, check_in_date: todayStr() }
  checkInDialog.value = true
}

async function submitCheckIn() {
  errorMsg.value = ''
  saving.value = true
  try {
    await api.post('/api/stays/check-in/', checkInForm.value)
    checkInDialog.value = false
    await loadData()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  } finally {
    saving.value = false
  }
}

function openCheckOutDialog(stay) {
  selectedStay.value = stay
  checkOutDate.value = todayStr()
  checkOutDialog.value = true
}

async function submitCheckOut() {
  if (!selectedStay.value) return
  errorMsg.value = ''
  saving.value = true
  try {
    await api.post(`/api/stays/${selectedStay.value.stay_id}/check-out/`, {
      check_out_date: checkOutDate.value,
    })
    checkOutDialog.value = false
    await loadData()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  } finally {
    saving.value = false
  }
}

async function deleteStay(stay) {
  if (!confirm('Удалить запись о проживании?')) return
  errorMsg.value = ''
  try {
    await api.delete(`/api/stays/${stay.stay_id}/`)
    await loadData()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

onMounted(loadData)
</script>
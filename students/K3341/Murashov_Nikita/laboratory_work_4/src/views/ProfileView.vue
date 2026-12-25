<template>
  <div>
    <div class="d-flex align-center justify-space-between flex-wrap ga-3 mb-5">
      <div>
        <h1 class="text-h4 font-weight-bold text-primary">Личный кабинет</h1>
        <div class="text-body-2 text-medium-emphasis mt-1">
          Управление профилем, безопасностью и читательским билетом
        </div>
      </div>

      <div class="d-flex align-center ga-2">
        <v-chip color="primary" variant="tonal" prepend-icon="mdi-at">
          {{ auth.user?.username }}
        </v-chip>
        <v-chip
          :color="auth.isLibrarian ? 'accent' : 'secondary'"
          variant="flat"
        >
          {{ auth.isLibrarian ? 'Библиотекарь' : 'Читатель' }}
        </v-chip>
      </div>
    </div>

    <v-row>
      <v-col cols="12" lg="7">
        <v-card>
          <v-tabs v-model="activeTab" color="primary" bg-color="surface">
            <v-tab value="profile" prepend-icon="mdi-account-edit-outline">
              Личные данные
            </v-tab>
            <v-tab value="password" prepend-icon="mdi-key-variant">
              Смена пароля
            </v-tab>
          </v-tabs>

          <v-divider />

          <v-card-text class="pa-6">
            <v-tabs-window v-model="activeTab">
              <v-tabs-window-item value="profile">
                <v-form ref="profileFormRef" @submit.prevent="handleSaveProfile">
                  <v-row dense>
                    <v-col cols="12" sm="4">
                      <v-text-field
                        v-model.trim="profileForm.last_name"
                        label="Фамилия"
                      />
                    </v-col>
                    <v-col cols="12" sm="4">
                      <v-text-field
                        v-model.trim="profileForm.first_name"
                        label="Имя"
                      />
                    </v-col>
                    <v-col cols="12" sm="4">
                      <v-text-field
                        v-model.trim="profileForm.middle_name"
                        label="Отчество"
                      />
                    </v-col>
                    <v-col cols="12" sm="6">
                      <v-text-field
                        v-model.trim="profileForm.email"
                        label="Email"
                        type="email"
                        prepend-inner-icon="mdi-email-outline"
                        :rules="[rules.optionalEmail]"
                      />
                    </v-col>
                    <v-col cols="12" sm="6">
                      <v-text-field
                        v-model.trim="profileForm.phone"
                        label="Телефон"
                        prepend-inner-icon="mdi-phone-outline"
                      />
                    </v-col>
                  </v-row>

                  <div class="d-flex justify-end ga-2 mt-4">
                    <v-btn
                      variant="text"
                      :disabled="savingProfile"
                      @click="syncProfileForm"
                    >
                      Сбросить
                    </v-btn>
                    <v-btn
                      type="submit"
                      color="primary"
                      :loading="savingProfile"
                      prepend-icon="mdi-content-save"
                    >
                      Сохранить изменения
                    </v-btn>
                  </div>
                </v-form>
              </v-tabs-window-item>

              <v-tabs-window-item value="password">
                <v-form ref="passwordFormRef" @submit.prevent="handleChangePassword">
                  <v-row dense>
                    <v-col cols="12">
                      <v-text-field
                        v-model="passwordForm.current_password"
                        label="Текущий пароль *"
                        prepend-inner-icon="mdi-lock-outline"
                        :type="showCurrentPass ? 'text' : 'password'"
                        :append-inner-icon="showCurrentPass ? 'mdi-eye-off' : 'mdi-eye'"
                        autocomplete="current-password"
                        :rules="[rules.required]"
                        @click:append-inner="showCurrentPass = !showCurrentPass"
                      />
                    </v-col>
                    <v-col cols="12" sm="6">
                      <v-text-field
                        v-model="passwordForm.new_password"
                        label="Новый пароль *"
                        prepend-inner-icon="mdi-lock-plus-outline"
                        :type="showNewPass ? 'text' : 'password'"
                        :append-inner-icon="showNewPass ? 'mdi-eye-off' : 'mdi-eye'"
                        autocomplete="new-password"
                        :rules="[rules.required, rules.minLength(8)]"
                        @click:append-inner="showNewPass = !showNewPass"
                      />
                    </v-col>
                    <v-col cols="12" sm="6">
                      <v-text-field
                        v-model="passwordForm.re_new_password"
                        label="Подтверждение нового пароля *"
                        prepend-inner-icon="mdi-lock-check-outline"
                        :type="showConfirmPass ? 'text' : 'password'"
                        :append-inner-icon="showConfirmPass ? 'mdi-eye-off' : 'mdi-eye'"
                        autocomplete="new-password"
                        :rules="[rules.required, rules.passwordMatch]"
                        @click:append-inner="showConfirmPass = !showConfirmPass"
                      />
                    </v-col>
                  </v-row>

                  <div class="d-flex justify-end mt-4">
                    <v-btn
                      type="submit"
                      color="primary"
                      :loading="changingPassword"
                      prepend-icon="mdi-shield-key-outline"
                    >
                      Обновить пароль
                    </v-btn>
                  </div>
                </v-form>
              </v-tabs-window-item>
            </v-tabs-window>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" lg="5">
        <v-card v-if="readerCard">
          <v-card-title class="d-flex align-center justify-space-between pa-4">
            <div class="d-flex align-center ga-2">
              <v-icon icon="mdi-card-account-details-outline" color="primary" />
              <span>Читательский билет</span>
            </div>
            <v-chip
              :color="readerCard.is_active ? 'success' : 'grey'"
              size="small"
              variant="flat"
            >
              {{ readerCard.is_active ? 'Активен' : 'Исключён' }}
            </v-chip>
          </v-card-title>

          <v-divider />

          <v-list density="comfortable" class="py-2">
            <v-list-item>
              <template #prepend>
                <v-icon icon="mdi-barcode" color="primary" />
              </template>
              <v-list-item-subtitle>Номер билета</v-list-item-subtitle>
              <v-list-item-title class="font-weight-bold">
                {{ readerCard.ticket_number }}
              </v-list-item-title>
            </v-list-item>

            <v-list-item>
              <template #prepend>
                <v-icon icon="mdi-domain" color="primary" />
              </template>
              <v-list-item-subtitle>Текущий читальный зал</v-list-item-subtitle>
              <v-list-item-title>
                <router-link
                  v-if="readerCard.current_hall"
                  :to="`/halls/${readerCard.current_hall.id}`"
                  class="text-primary font-weight-medium text-decoration-none"
                >
                  Зал №{{ readerCard.current_hall.number }} — {{ readerCard.current_hall.name }}
                </router-link>
                <span v-else class="text-medium-emphasis">Не закреплён</span>
              </v-list-item-title>
            </v-list-item>

            <v-list-item>
              <template #prepend>
                <v-icon icon="mdi-school-outline" color="primary" />
              </template>
              <v-list-item-subtitle>Образование</v-list-item-subtitle>
              <v-list-item-title>
                {{ educationLabel(readerCard.education) }}
              </v-list-item-title>
            </v-list-item>

            <v-list-item>
              <template #prepend>
                <v-icon icon="mdi-certificate-outline" color="primary" />
              </template>
              <v-list-item-subtitle>Учёная степень</v-list-item-subtitle>
              <v-list-item-title>
                {{ readerCard.has_academic_degree ? 'Имеется' : 'Нет' }}
              </v-list-item-title>
            </v-list-item>
          </v-list>
        </v-card>

        <v-card v-else variant="tonal" color="secondary" class="pa-5">
          <div class="d-flex align-start ga-3">
            <v-icon
              :icon="auth.isLibrarian ? 'mdi-shield-account' : 'mdi-card-account-details-outline'"
              size="28"
              class="mt-1"
            />
            <div>
              <div class="text-subtitle-1 font-weight-bold">
                {{ auth.isLibrarian ? 'Учётная запись сотрудника' : 'Читательский билет не оформлен' }}
              </div>
              <p class="text-body-2 mt-1 mb-0">
                {{
                  auth.isLibrarian
                    ? 'Вы вошли с правами библиотекаря. Вам доступны управление книжным фондом, читателями, выдачами и аналитическими отчётами.'
                    : 'Для получения книг на руки обратитесь к библиотекарю для оформления читательского билета и закрепления за читальным залом.'
                }}
              </p>
            </div>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <v-card v-if="readerCard" class="mt-6">
      <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2 pa-4">
        <div class="d-flex align-center ga-2">
          <v-icon icon="mdi-book-clock-outline" color="primary" />
          <span>Книги на руках</span>
          <v-chip size="small" color="primary" variant="tonal">
            {{ readerBooks.length }}
          </v-chip>
        </div>

        <v-btn
          variant="text"
          color="primary"
          size="small"
          prepend-icon="mdi-refresh"
          :loading="loadingBooks"
          @click="loadReaderBooks"
        >
          Обновить
        </v-btn>
      </v-card-title>

      <v-divider />

      <v-data-table
        :headers="loanHeaders"
        :items="readerBooks"
        :loading="loadingBooks"
        no-data-text="Сейчас за вами не закреплено ни одной книги."
        items-per-page-text="Записей на странице:"
      >
        <template #item.book_title="{ item }">
          <router-link
            :to="`/books/${item.book_id}`"
            class="text-primary font-weight-medium text-decoration-none"
          >
            {{ item.book_title }}
          </router-link>
        </template>

        <template #item.hall_number="{ item }">
          Зал №{{ item.hall_number }}
        </template>

        <template #item.issued_at="{ item }">
          {{ formatDate(item.issued_at) }}
        </template>
      </v-data-table>
    </v-card>
  </div>
</template>

<script setup>
/**
 * Личный кабинет пользователя: редактирование профиля (PATCH /auth/users/me/),
 * смена пароля (POST /auth/users/set_password/), данные читательского билета
 * и список книг на руках (GET /api/reports/reader-books/).
 */
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { getReaderBooksReport } from '../api/library'
import { useAuthStore } from '../stores/auth'
import { useNotifyStore } from '../stores/notify'

const auth = useAuthStore()
const notify = useNotifyStore()

const activeTab = ref('profile')
const profileFormRef = ref(null)
const passwordFormRef = ref(null)
const savingProfile = ref(false)
const changingPassword = ref(false)
const loadingBooks = ref(false)
const readerBooks = ref([])

const showCurrentPass = ref(false)
const showNewPass = ref(false)
const showConfirmPass = ref(false)

const profileForm = reactive({
  first_name: '',
  last_name: '',
  middle_name: '',
  email: '',
  phone: '',
})

const passwordForm = reactive({
  current_password: '',
  new_password: '',
  re_new_password: '',
})

const readerCard = computed(() => auth.user?.reader_card || null)

const loanHeaders = [
  { title: 'Инв. номер', key: 'inventory_number' },
  { title: 'Книга', key: 'book_title' },
  { title: 'Шифр', key: 'book_cipher' },
  { title: 'Зал выдачи', key: 'hall_number' },
  { title: 'Дата выдачи', key: 'issued_at' },
]

const EDUCATION_LABELS = {
  primary: 'Начальное',
  secondary: 'Среднее',
  higher: 'Высшее',
}

function educationLabel(value) {
  return EDUCATION_LABELS[value] || value || '—'
}

function formatDate(value) {
  if (!value) return '—'
  return new Date(value).toLocaleString('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const rules = {
  required: (v) => Boolean(v && String(v).trim()) || 'Обязательное поле',
  minLength: (len) => (v) =>
    (v && String(v).length >= len) || `Минимум ${len} символов`,
  passwordMatch: (v) =>
    v === passwordForm.new_password || 'Пароли не совпадают',
  optionalEmail: (v) =>
    !v || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) || 'Некорректный формат email',
}

function syncProfileForm() {
  const u = auth.user || {}
  profileForm.first_name = u.first_name || ''
  profileForm.last_name = u.last_name || ''
  profileForm.middle_name = u.middle_name || ''
  profileForm.email = u.email || ''
  profileForm.phone = u.phone || ''
}

async function handleSaveProfile() {
  const { valid } = await profileFormRef.value.validate()
  if (!valid) return

  savingProfile.value = true
  try {
    await auth.updateProfile({
      first_name: profileForm.first_name,
      last_name: profileForm.last_name,
      middle_name: profileForm.middle_name,
      email: profileForm.email,
      phone: profileForm.phone,
    })
    notify.success('Данные профиля сохранены.')
  } catch (err) {
    notify.error(err)
  } finally {
    savingProfile.value = false
  }
}

async function handleChangePassword() {
  const { valid } = await passwordFormRef.value.validate()
  if (!valid) return

  changingPassword.value = true
  try {
    await auth.changePassword(
      passwordForm.current_password,
      passwordForm.new_password,
    )
    notify.success('Пароль успешно изменён.')
    passwordForm.current_password = ''
    passwordForm.new_password = ''
    passwordForm.re_new_password = ''
    passwordFormRef.value.resetValidation()
  } catch (err) {
    notify.error(err)
  } finally {
    changingPassword.value = false
  }
}

/** Загружает список книг, закреплённых за текущим читателем. */
async function loadReaderBooks() {
  if (!readerCard.value) return
  loadingBooks.value = true
  try {
    const { data } = await getReaderBooksReport()
    readerBooks.value = data.loans || []
  } catch (err) {
    notify.error(err)
  } finally {
    loadingBooks.value = false
  }
}

watch(
  () => auth.user,
  () => {
    syncProfileForm()
  },
  { immediate: true },
)

onMounted(async () => {
  try {
    await auth.fetchMe()
    syncProfileForm()
  } catch {
    // Уже обработано или данные в store актуальны
  }
  if (readerCard.value) {
    await loadReaderBooks()
  }
})
</script>

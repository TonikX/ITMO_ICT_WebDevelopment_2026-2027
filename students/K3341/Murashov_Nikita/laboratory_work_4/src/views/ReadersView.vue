<!-- Экран управления читателями (доступен только библиотекарю):
     работает с /api/readers/ (enroll, renew, transfer-hall, exclude, exclude-overdue) и /api/halls/. -->
<template>
  <div>
    <!-- Заголовок и основные действия -->
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
      <div>
        <h1 class="text-h5 font-weight-bold">Читатели библиотеки</h1>
        <div class="text-body-2 text-medium-emphasis">
          Всего: {{ readers.length }} · Активных: {{ activeCount }} · Исключённых: {{ inactiveCount }}
        </div>
      </div>

      <div class="d-flex flex-wrap ga-2">
        <v-btn
          color="warning"
          variant="tonal"
          prepend-icon="mdi-account-clock-outline"
          @click="openExcludeOverdueDialog"
        >
          Исключить не перерегистрированных &gt; 1 года
        </v-btn>
        <v-btn
          color="primary"
          prepend-icon="mdi-account-plus"
          @click="openEnrollDialog"
        >
          Записать читателя
        </v-btn>
      </div>
    </div>

    <!-- Панель фильтров -->
    <v-card class="mb-4" variant="outlined">
      <v-card-text>
        <v-row dense align="center">
          <v-col cols="12" md="4">
            <v-text-field
              v-model="filters.search"
              label="Поиск по билету, паспорту или ФИО"
              prepend-inner-icon="mdi-magnify"
              variant="outlined"
              density="compact"
              clearable
              hide-details
              @keyup.enter="loadReaders"
              @click:clear="onClearSearch"
            />
          </v-col>

          <v-col cols="12" sm="4" md="2">
            <v-select
              v-model="filters.education"
              :items="educationFilterOptions"
              item-title="title"
              item-value="value"
              label="Образование"
              variant="outlined"
              density="compact"
              hide-details
              @update:model-value="loadReaders"
            />
          </v-col>

          <v-col cols="12" sm="4" md="2">
            <v-select
              v-model="filters.has_academic_degree"
              :items="degreeFilterOptions"
              item-title="title"
              item-value="value"
              label="Учёная степень"
              variant="outlined"
              density="compact"
              hide-details
              @update:model-value="loadReaders"
            />
          </v-col>

          <v-col cols="12" sm="4" md="2">
            <v-select
              v-model="filters.status"
              :items="statusFilterOptions"
              item-title="title"
              item-value="value"
              label="Статус"
              variant="outlined"
              density="compact"
              hide-details
            />
          </v-col>

          <v-col cols="12" md="2" class="d-flex ga-2 justify-end">
            <v-btn
              color="primary"
              variant="tonal"
              :loading="loading"
              @click="loadReaders"
            >
              Найти
            </v-btn>
            <v-btn
              v-if="hasActiveFilters"
              variant="text"
              @click="resetFilters"
            >
              Сбросить
            </v-btn>
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <!-- Таблица читателей -->
    <v-card variant="outlined">
      <v-data-table
        :headers="headers"
        :items="filteredReaders"
        :loading="loading"
        :items-per-page="15"
        no-data-text="Читатели не найдены"
        loading-text="Загрузка списка читателей..."
        hover
      >
        <template #item.ticket_number="{ item }">
          <span class="font-weight-medium text-primary">{{ item.ticket_number }}</span>
        </template>

        <template #item.user_full_name="{ item }">
          <div class="font-weight-medium">{{ item.user_full_name || item.username }}</div>
          <div class="text-caption text-medium-emphasis">@{{ item.username }}</div>
        </template>

        <template #item.current_hall="{ item }">
          <span v-if="item.current_hall">
            Зал №{{ item.current_hall.number }} — {{ item.current_hall.name }}
          </span>
          <span v-else class="text-medium-emphasis">—</span>
        </template>

        <template #item.education="{ item }">
          {{ formatEducation(item.education) }}
        </template>

        <template #item.has_academic_degree="{ item }">
          <v-chip
            size="small"
            :color="item.has_academic_degree ? 'indigo' : 'default'"
            variant="tonal"
          >
            {{ item.has_academic_degree ? 'Есть' : 'Нет' }}
          </v-chip>
        </template>

        <template #item.is_active="{ item }">
          <v-chip
            size="small"
            :color="item.is_active ? 'success' : 'grey'"
            variant="flat"
          >
            {{ item.is_active ? 'Активен' : 'Исключён' }}
          </v-chip>
        </template>

        <template #item.actions="{ item }">
          <div class="d-flex flex-nowrap justify-end ga-1">
            <v-tooltip text="История и карточка читателя" location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  icon="mdi-history"
                  size="small"
                  variant="text"
                  color="primary"
                  aria-label="История и карточка читателя"
                  title="История и карточка читателя"
                  @click="openHistoryDialog(item)"
                />
              </template>
            </v-tooltip>

            <v-tooltip text="Редактировать анкету" location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  icon="mdi-pencil-outline"
                  size="small"
                  variant="text"
                  color="secondary"
                  aria-label="Редактировать анкету"
                  title="Редактировать анкету"
                  @click="openEditDialog(item)"
                />
              </template>
            </v-tooltip>

            <v-tooltip v-if="item.is_active" text="Перерегистрировать" location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  icon="mdi-card-account-details-star-outline"
                  size="small"
                  variant="text"
                  color="teal"
                  aria-label="Перерегистрировать"
                  title="Перерегистрировать"
                  @click="openRenewDialog(item)"
                />
              </template>
            </v-tooltip>

            <v-tooltip v-if="item.is_active" text="Перевести в другой зал" location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  icon="mdi-swap-horizontal"
                  size="small"
                  variant="text"
                  color="indigo"
                  aria-label="Перевести в другой зал"
                  title="Перевести в другой зал"
                  @click="openTransferDialog(item)"
                />
              </template>
            </v-tooltip>

            <v-tooltip v-if="item.is_active" text="Исключить читателя" location="top">
              <template #activator="{ props }">
                <v-btn
                  v-bind="props"
                  icon="mdi-account-remove-outline"
                  size="small"
                  variant="text"
                  color="error"
                  aria-label="Исключить читателя"
                  title="Исключить читателя"
                  @click="openExcludeDialog(item)"
                />
              </template>
            </v-tooltip>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <!-- Диалог: История и подробности читателя -->
    <v-dialog v-model="historyDialog" max-width="760" scrollable>
      <v-card v-if="selectedReader">
        <v-card-title class="d-flex align-center justify-space-between">
          <div>
            <span>Карточка читателя</span>
            <v-chip
              size="small"
              class="ml-2"
              :color="selectedReader.is_active ? 'success' : 'grey'"
              variant="flat"
            >
              {{ selectedReader.is_active ? 'Активен' : 'Исключён' }}
            </v-chip>
          </div>
          <v-btn icon="mdi-close" variant="text" @click="historyDialog = false" />
        </v-card-title>
        <v-divider />

        <v-card-text>
          <v-row dense class="mb-4">
            <v-col cols="12" sm="6">
              <div class="text-caption text-medium-emphasis">ФИО</div>
              <div class="text-body-1 font-weight-medium">
                {{ selectedReader.user_full_name || selectedReader.username }}
              </div>
            </v-col>
            <v-col cols="12" sm="6">
              <div class="text-caption text-medium-emphasis">Читательский билет / логин</div>
              <div class="text-body-1">
                <strong>{{ selectedReader.ticket_number }}</strong>
                <span class="text-medium-emphasis ml-2">(@{{ selectedReader.username }})</span>
              </div>
            </v-col>
            <v-col cols="12" sm="4">
              <div class="text-caption text-medium-emphasis">Паспорт</div>
              <div class="text-body-2">{{ selectedReader.passport_number || '—' }}</div>
            </v-col>
            <v-col cols="12" sm="4">
              <div class="text-caption text-medium-emphasis">Дата рождения</div>
              <div class="text-body-2">{{ formatDate(selectedReader.birth_date) }}</div>
            </v-col>
            <v-col cols="12" sm="4">
              <div class="text-caption text-medium-emphasis">Телефон</div>
              <div class="text-body-2">{{ selectedReader.phone || '—' }}</div>
            </v-col>
            <v-col cols="12" sm="6">
              <div class="text-caption text-medium-emphasis">Адрес</div>
              <div class="text-body-2">{{ selectedReader.address || '—' }}</div>
            </v-col>
            <v-col cols="12" sm="3">
              <div class="text-caption text-medium-emphasis">Образование</div>
              <div class="text-body-2">{{ formatEducation(selectedReader.education) }}</div>
            </v-col>
            <v-col cols="12" sm="3">
              <div class="text-caption text-medium-emphasis">Учёная степень</div>
              <div class="text-body-2">{{ selectedReader.has_academic_degree ? 'Есть' : 'Нет' }}</div>
            </v-col>
            <v-col cols="12">
              <div class="text-caption text-medium-emphasis">Текущий читальный зал</div>
              <div class="text-body-2 font-weight-medium">
                <template v-if="selectedReader.current_hall">
                  Зал №{{ selectedReader.current_hall.number }} — {{ selectedReader.current_hall.name }}
                </template>
                <template v-else>Не закреплён</template>
              </div>
            </v-col>
          </v-row>

          <v-divider class="mb-4" />
          <div class="text-subtitle-1 font-weight-bold mb-2">
            История регистраций и закреплений за залами
          </div>

          <v-alert
            v-if="!sortedMemberships.length"
            type="info"
            variant="tonal"
            density="compact"
          >
            Записи о регистрациях отсутствуют.
          </v-alert>

          <v-timeline v-else side="end" density="compact" align="start">
            <v-timeline-item
              v-for="m in sortedMemberships"
              :key="m.id"
              :dot-color="m.is_active ? 'success' : 'grey'"
              size="small"
            >
              <v-card variant="outlined" class="mb-2">
                <v-card-text class="py-3">
                  <div class="d-flex flex-wrap align-center justify-space-between ga-2 mb-2">
                    <div class="font-weight-medium">
                      Регистрация #{{ m.id }}
                    </div>
                    <v-chip
                      size="x-small"
                      :color="m.is_active ? 'success' : 'grey'"
                      variant="flat"
                    >
                      {{ m.is_active ? 'Действующая' : 'Закрыта' }}
                    </v-chip>
                  </div>

                  <div class="text-body-2 mb-1">
                    <strong>Открыта:</strong> {{ formatDateTime(m.opened_at) }}
                  </div>
                  <div class="text-body-2 mb-1">
                    <strong>Последняя перерегистрация:</strong>
                    {{ m.last_renewed_at ? formatDateTime(m.last_renewed_at) : 'Не проводилась' }}
                  </div>
                  <div v-if="m.closed_at" class="text-body-2 mb-2">
                    <strong>Закрыта:</strong> {{ formatDateTime(m.closed_at) }}
                  </div>

                  <div v-if="m.hall_assignments?.length" class="mt-2">
                    <div class="text-caption text-medium-emphasis mb-1">Закрепления за залами:</div>
                    <v-list density="compact" class="bg-grey-lighten-5 rounded">
                      <v-list-item
                        v-for="ha in m.hall_assignments"
                        :key="ha.id"
                        prepend-icon="mdi-office-building-marker-outline"
                      >
                        <v-list-item-title class="text-body-2">
                          Зал №{{ ha.hall_number }} — {{ ha.hall_name }}
                        </v-list-item-title>
                        <v-list-item-subtitle class="text-caption">
                          {{ formatDateTime(ha.started_at) }} —
                          {{ ha.ended_at ? formatDateTime(ha.ended_at) : 'по настоящее время' }}
                        </v-list-item-subtitle>
                      </v-list-item>
                    </v-list>
                  </div>
                </v-card-text>
              </v-card>
            </v-timeline-item>
          </v-timeline>
        </v-card-text>

        <v-divider />
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="historyDialog = false">Закрыть</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог: Записать нового читателя -->
    <v-dialog v-model="enrollDialog" max-width="720" persistent scrollable>
      <v-card>
        <v-card-title class="d-flex align-center justify-space-between">
          <span>Записать нового читателя</span>
          <v-btn icon="mdi-close" variant="text" @click="enrollDialog = false" />
        </v-card-title>
        <v-divider />

        <v-card-text>
          <v-form ref="enrollFormRef" @submit.prevent="submitEnroll">
            <div class="text-subtitle-2 text-medium-emphasis mb-2">Учётная запись и ФИО</div>
            <v-row dense>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model.trim="enrollForm.username"
                  label="Логин *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model="enrollForm.password"
                  label="Пароль *"
                  type="password"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required, rules.minPassword]"
                />
              </v-col>
              <v-col cols="12" sm="4">
                <v-text-field
                  v-model.trim="enrollForm.last_name"
                  label="Фамилия *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="4">
                <v-text-field
                  v-model.trim="enrollForm.first_name"
                  label="Имя *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="4">
                <v-text-field
                  v-model.trim="enrollForm.middle_name"
                  label="Отчество"
                  variant="outlined"
                  density="compact"
                />
              </v-col>
            </v-row>

            <div class="text-subtitle-2 text-medium-emphasis mt-3 mb-2">Читательский билет и контакты</div>
            <v-row dense>
              <v-col cols="12" sm="4">
                <v-text-field
                  v-model.trim="enrollForm.ticket_number"
                  label="Номер билета *"
                  placeholder="Например, T-2026-010"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="4">
                <v-text-field
                  v-model.trim="enrollForm.passport_number"
                  label="Номер паспорта *"
                  placeholder="4015 123456"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="4">
                <v-text-field
                  v-model="enrollForm.birth_date"
                  label="Дата рождения *"
                  type="date"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model.trim="enrollForm.phone"
                  label="Телефон *"
                  placeholder="+7 (999) 000-00-00"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model.trim="enrollForm.address"
                  label="Адрес проживания *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
            </v-row>

            <div class="text-subtitle-2 text-medium-emphasis mt-3 mb-2">Образование и читальный зал</div>
            <v-row dense align="center">
              <v-col cols="12" sm="4">
                <v-select
                  v-model="enrollForm.education"
                  :items="educationOptions"
                  item-title="title"
                  item-value="value"
                  label="Образование *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="5">
                <v-select
                  v-model="enrollForm.hall"
                  :items="hallOptions"
                  item-title="title"
                  item-value="value"
                  label="Читальный зал *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="3">
                <v-switch
                  v-model="enrollForm.has_academic_degree"
                  label="Учёная степень"
                  color="primary"
                  density="compact"
                  hide-details
                />
              </v-col>
            </v-row>
          </v-form>
        </v-card-text>

        <v-divider />
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" :disabled="submitting" @click="enrollDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="submitting" @click="submitEnroll">Записать</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог: Редактировать анкету читателя -->
    <v-dialog v-model="editDialog" max-width="640" persistent>
      <v-card v-if="selectedReader">
        <v-card-title>Редактировать анкету читателя</v-card-title>
        <v-card-subtitle>{{ selectedReader.user_full_name || selectedReader.username }}</v-card-subtitle>
        <v-divider class="mt-2" />

        <v-card-text>
          <v-form ref="editFormRef" @submit.prevent="submitEdit">
            <v-row dense>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model.trim="editForm.ticket_number"
                  label="Номер билета *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model.trim="editForm.passport_number"
                  label="Номер паспорта *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model="editForm.birth_date"
                  label="Дата рождения *"
                  type="date"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <v-text-field
                  v-model.trim="editForm.phone"
                  label="Телефон *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12">
                <v-text-field
                  v-model.trim="editForm.address"
                  label="Адрес *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <v-select
                  v-model="editForm.education"
                  :items="educationOptions"
                  item-title="title"
                  item-value="value"
                  label="Образование *"
                  variant="outlined"
                  density="compact"
                  :rules="[rules.required]"
                />
              </v-col>
              <v-col cols="12" sm="6" class="d-flex align-center">
                <v-switch
                  v-model="editForm.has_academic_degree"
                  label="Есть учёная степень"
                  color="primary"
                  density="compact"
                  hide-details
                />
              </v-col>
            </v-row>
          </v-form>
        </v-card-text>

        <v-divider />
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" :disabled="submitting" @click="editDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="submitting" @click="submitEdit">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог: Перерегистрация читателя -->
    <v-dialog v-model="renewDialog" max-width="480" persistent>
      <v-card v-if="selectedReader">
        <v-card-title>Перерегистрация читателя</v-card-title>
        <v-card-text>
          <p class="text-body-2 mb-4">
            Читатель: <strong>{{ selectedReader.user_full_name || selectedReader.username }}</strong><br>
            Текущий билет: <strong>{{ selectedReader.ticket_number }}</strong>
          </p>
          <v-text-field
            v-model.trim="renewTicketNumber"
            label="Новый номер билета (необязательно)"
            hint="Оставьте поле пустым, чтобы сохранить текущий номер билета"
            persistent-hint
            variant="outlined"
            density="compact"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" :disabled="submitting" @click="renewDialog = false">Отмена</v-btn>
          <v-btn color="teal" :loading="submitting" @click="submitRenew">Перерегистрировать</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог: Перевод читателя в другой зал -->
    <v-dialog v-model="transferDialog" max-width="480" persistent>
      <v-card v-if="selectedReader">
        <v-card-title>Перевести читателя в другой зал</v-card-title>
        <v-card-text>
          <p class="text-body-2 mb-4">
            Читатель: <strong>{{ selectedReader.user_full_name || selectedReader.username }}</strong>
            ({{ selectedReader.ticket_number }})<br>
            Текущий зал:
            <strong>
              {{
                selectedReader.current_hall
                  ? `Зал №${selectedReader.current_hall.number} — ${selectedReader.current_hall.name}`
                  : 'Не назначен'
              }}
            </strong>
          </p>
          <v-select
            v-model="transferHallId"
            :items="transferHallOptions"
            item-title="title"
            item-value="value"
            label="Новый читальный зал"
            variant="outlined"
            density="compact"
            no-data-text="Нет других доступных залов"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" :disabled="submitting" @click="transferDialog = false">Отмена</v-btn>
          <v-btn
            color="primary"
            :disabled="!transferHallId"
            :loading="submitting"
            @click="submitTransfer"
          >
            Перевести
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог: Исключить читателя -->
    <v-dialog v-model="excludeDialog" max-width="460" persistent>
      <v-card v-if="selectedReader">
        <v-card-title>Исключить читателя?</v-card-title>
        <v-card-text>
          <p class="text-body-2 mb-2">
            Вы уверены, что хотите исключить читателя
            <strong>{{ selectedReader.user_full_name || selectedReader.username }}</strong>
            (билет <strong>{{ selectedReader.ticket_number }}</strong>)?
          </p>
          <v-alert type="info" variant="tonal" density="compact">
            Текущая регистрация и закрепление за залом будут закрыты, но вся история посещений и выдач сохранится.
          </v-alert>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" :disabled="submitting" @click="excludeDialog = false">Отмена</v-btn>
          <v-btn color="error" :loading="submitting" @click="submitExclude">Исключить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог: Массовое исключение не перерегистрированных > 1 года -->
    <v-dialog v-model="excludeOverdueDialog" max-width="520" persistent>
      <v-card>
        <v-card-title class="d-flex align-center ga-2">
          <v-icon color="warning">mdi-account-clock-outline</v-icon>
          <span>Исключение не перерегистрированных</span>
        </v-card-title>
        <v-card-text>
          <template v-if="!overdueResult">
            <p class="text-body-2 mb-3">
              Будут исключены все действующие читатели, записанные более года назад и ни разу не прошедшие
              перерегистрацию.
            </p>
            <v-alert type="warning" variant="tonal" density="compact">
              Операция закроет активные регистрации и закрепления за залами подходящих читателей.
            </v-alert>
          </template>

          <template v-else>
            <v-alert
              :type="overdueResult.excluded_count > 0 ? 'success' : 'info'"
              variant="tonal"
              class="mb-3"
            >
              Исключено читателей: <strong>{{ overdueResult.excluded_count }}</strong>
            </v-alert>

            <div v-if="overdueResult.excluded_tickets?.length">
              <div class="text-caption text-medium-emphasis mb-2">Исключённые читательские билеты:</div>
              <div class="d-flex flex-wrap ga-2">
                <v-chip
                  v-for="ticket in overdueResult.excluded_tickets"
                  :key="ticket"
                  color="warning"
                  variant="tonal"
                  size="small"
                >
                  {{ ticket }}
                </v-chip>
              </div>
            </div>
            <div v-else class="text-body-2 text-medium-emphasis">
              Читателей, подлежащих исключению, не обнаружено.
            </div>
          </template>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <template v-if="!overdueResult">
            <v-btn variant="text" :disabled="submitting" @click="excludeOverdueDialog = false">Отмена</v-btn>
            <v-btn color="warning" :loading="submitting" @click="submitExcludeOverdue">
              Выполнить исключение
            </v-btn>
          </template>
          <template v-else>
            <v-btn color="primary" @click="excludeOverdueDialog = false">Готово</v-btn>
          </template>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useNotifyStore } from '../stores/notify'
import {
  getReaders,
  updateReader,
  enrollReader,
  renewReader,
  transferReaderHall,
  excludeReader,
  excludeOverdueReaders,
  getHalls,
} from '../api/library'

const notify = useNotifyStore()

const readers = ref([])
const halls = ref([])
const loading = ref(false)
const submitting = ref(false)

const filters = reactive({
  search: '',
  education: null,
  has_academic_degree: null,
  status: 'all',
})

const educationLabels = {
  primary: 'Начальное',
  secondary: 'Среднее',
  higher: 'Высшее',
}

const educationOptions = [
  { title: 'Начальное', value: 'primary' },
  { title: 'Среднее', value: 'secondary' },
  { title: 'Высшее', value: 'higher' },
]

const educationFilterOptions = [
  { title: 'Любое', value: null },
  ...educationOptions,
]

const degreeFilterOptions = [
  { title: 'Любая', value: null },
  { title: 'Есть', value: 'true' },
  { title: 'Нет', value: 'false' },
]

const statusFilterOptions = [
  { title: 'Все', value: 'all' },
  { title: 'Активные', value: 'active' },
  { title: 'Исключённые', value: 'inactive' },
]

const headers = [
  { title: 'Билет', key: 'ticket_number', sortable: true },
  { title: 'ФИО', key: 'user_full_name', sortable: true },
  { title: 'Текущий зал', key: 'current_hall', sortable: false },
  { title: 'Образование', key: 'education', sortable: true },
  { title: 'Уч. степень', key: 'has_academic_degree', sortable: true, align: 'center' },
  { title: 'Статус', key: 'is_active', sortable: true, align: 'center' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

const rules = {
  required: (v) => (v !== null && v !== undefined && String(v).trim() !== '') || 'Обязательное поле',
  minPassword: (v) => (v && v.length >= 8) || 'Минимум 8 символов',
}

const activeCount = computed(() => readers.value.filter((r) => r.is_active).length)
const inactiveCount = computed(() => readers.value.filter((r) => !r.is_active).length)

const hasActiveFilters = computed(
  () =>
    Boolean(filters.search) ||
    filters.education !== null ||
    filters.has_academic_degree !== null ||
    filters.status !== 'all',
)

// Фильтр по статусу применяется на клиенте, так как is_active вычисляется по открытым регистрациям
const filteredReaders = computed(() => {
  if (filters.status === 'active') {
    return readers.value.filter((r) => r.is_active)
  }
  if (filters.status === 'inactive') {
    return readers.value.filter((r) => !r.is_active)
  }
  return readers.value
})

const hallOptions = computed(() =>
  halls.value.map((h) => ({
    title: `Зал №${h.number} — ${h.name}`,
    value: h.id,
  })),
)

const selectedReader = ref(null)

const sortedMemberships = computed(() => {
  if (!selectedReader.value?.memberships) return []
  return [...selectedReader.value.memberships].sort(
    (a, b) => new Date(b.opened_at) - new Date(a.opened_at),
  )
})

const transferHallOptions = computed(() => {
  const currentId = selectedReader.value?.current_hall?.id
  return halls.value
    .filter((h) => h.id !== currentId)
    .map((h) => ({
      title: `Зал №${h.number} — ${h.name}`,
      value: h.id,
    }))
})

// Диалоги
const historyDialog = ref(false)
const enrollDialog = ref(false)
const editDialog = ref(false)
const renewDialog = ref(false)
const transferDialog = ref(false)
const excludeDialog = ref(false)
const excludeOverdueDialog = ref(false)

const enrollFormRef = ref(null)
const editFormRef = ref(null)

const defaultEnrollForm = () => ({
  username: '',
  password: '',
  last_name: '',
  first_name: '',
  middle_name: '',
  ticket_number: '',
  passport_number: '',
  birth_date: '',
  address: '',
  phone: '',
  education: 'higher',
  has_academic_degree: false,
  hall: halls.value[0]?.id ?? null,
})

const enrollForm = reactive(defaultEnrollForm())

const editForm = reactive({
  ticket_number: '',
  passport_number: '',
  birth_date: '',
  address: '',
  phone: '',
  education: 'higher',
  has_academic_degree: false,
})

const renewTicketNumber = ref('')
const transferHallId = ref(null)
const overdueResult = ref(null)

function normalizeList(data) {
  return Array.isArray(data) ? data : data?.results || []
}

function formatEducation(code) {
  return educationLabels[code] || code || '—'
}

function formatDate(val) {
  if (!val) return '—'
  const date = new Date(val)
  if (Number.isNaN(date.getTime())) return val
  return date.toLocaleDateString('ru-RU')
}

function formatDateTime(val) {
  if (!val) return '—'
  const date = new Date(val)
  if (Number.isNaN(date.getTime())) return val
  return date.toLocaleString('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

async function loadHalls() {
  try {
    const { data } = await getHalls()
    halls.value = normalizeList(data)
  } catch (err) {
    notify.error(err)
  }
}

// Загрузка списка читателей с серверной фильтрацией по поиску, образованию и учёной степени
async function loadReaders() {
  loading.value = true
  try {
    const params = {}
    if (filters.search?.trim()) params.search = filters.search.trim()
    if (filters.education) params.education = filters.education
    if (filters.has_academic_degree !== null) {
      params.has_academic_degree = filters.has_academic_degree
    }
    const { data } = await getReaders(params)
    readers.value = normalizeList(data)
  } catch (err) {
    notify.error(err)
  } finally {
    loading.value = false
  }
}

function onClearSearch() {
  filters.search = ''
  loadReaders()
}

function resetFilters() {
  filters.search = ''
  filters.education = null
  filters.has_academic_degree = null
  filters.status = 'all'
  loadReaders()
}

function openHistoryDialog(reader) {
  selectedReader.value = reader
  historyDialog.value = true
}

function openEnrollDialog() {
  Object.assign(enrollForm, defaultEnrollForm())
  enrollDialog.value = true
}

function openEditDialog(reader) {
  selectedReader.value = reader
  Object.assign(editForm, {
    ticket_number: reader.ticket_number || '',
    passport_number: reader.passport_number || '',
    birth_date: reader.birth_date || '',
    address: reader.address || '',
    phone: reader.phone || '',
    education: reader.education || 'higher',
    has_academic_degree: Boolean(reader.has_academic_degree),
  })
  editDialog.value = true
}

function openRenewDialog(reader) {
  selectedReader.value = reader
  renewTicketNumber.value = ''
  renewDialog.value = true
}

function openTransferDialog(reader) {
  selectedReader.value = reader
  transferHallId.value = null
  transferDialog.value = true
}

function openExcludeDialog(reader) {
  selectedReader.value = reader
  excludeDialog.value = true
}

function openExcludeOverdueDialog() {
  overdueResult.value = null
  excludeOverdueDialog.value = true
}

// Запись нового читателя: создаёт пользователя, билет, регистрацию и закрепление за залом
async function submitEnroll() {
  const { valid } = await enrollFormRef.value.validate()
  if (!valid) return

  submitting.value = true
  try {
    await enrollReader({ ...enrollForm })
    notify.success(`Читатель с билетом ${enrollForm.ticket_number} успешно записан`)
    enrollDialog.value = false
    await loadReaders()
  } catch (err) {
    notify.error(err)
  } finally {
    submitting.value = false
  }
}

// Обновление анкетных данных билета (PATCH /api/readers/{id}/)
async function submitEdit() {
  const { valid } = await editFormRef.value.validate()
  if (!valid || !selectedReader.value) return

  submitting.value = true
  try {
    await updateReader(selectedReader.value.id, { ...editForm })
    notify.success('Анкета читателя обновлена')
    editDialog.value = false
    await loadReaders()
  } catch (err) {
    notify.error(err)
  } finally {
    submitting.value = false
  }
}

// Перерегистрация с обновлением даты и опциональной сменой номера билета
async function submitRenew() {
  if (!selectedReader.value) return
  submitting.value = true
  try {
    const payload = renewTicketNumber.value ? { new_ticket_number: renewTicketNumber.value } : {}
    await renewReader(selectedReader.value.id, payload)
    notify.success('Читатель успешно перерегистрирован')
    renewDialog.value = false
    await loadReaders()
  } catch (err) {
    notify.error(err)
  } finally {
    submitting.value = false
  }
}

// Перевод активного читателя в другой читальный зал с закрытием предыдущего закрепления
async function submitTransfer() {
  if (!selectedReader.value || !transferHallId.value) return
  submitting.value = true
  try {
    await transferReaderHall(selectedReader.value.id, { hall: transferHallId.value })
    notify.success('Читатель переведён в новый читальный зал')
    transferDialog.value = false
    await loadReaders()
  } catch (err) {
    notify.error(err)
  } finally {
    submitting.value = false
  }
}

// Индивидуальное исключение читателя: закрывает активную регистрацию с сохранением истории
async function submitExclude() {
  if (!selectedReader.value) return
  submitting.value = true
  try {
    await excludeReader(selectedReader.value.id)
    notify.success(`Читатель ${selectedReader.value.ticket_number} исключён`)
    excludeDialog.value = false
    await loadReaders()
  } catch (err) {
    notify.error(err)
  } finally {
    submitting.value = false
  }
}

// Массовое исключение читателей, записанных более года назад без перерегистрации
async function submitExcludeOverdue() {
  submitting.value = true
  try {
    const { data } = await excludeOverdueReaders()
    overdueResult.value = data
    if (data.excluded_count > 0) {
      notify.success(`Исключено читателей: ${data.excluded_count}`)
      await loadReaders()
    } else {
      notify.success('Просрочивших перерегистрацию читателей не найдено')
    }
  } catch (err) {
    notify.error(err)
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  await Promise.all([loadReaders(), loadHalls()])
})
</script>

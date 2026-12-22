<template>
  <div>
    <v-card class="mt-6 mb-6 pa-6">
      <v-card-title class="text-h4">
        Альпинистский клуб
      </v-card-title>

      <v-card-text class="text-body-1 mt-4">
        <p>
          Система предназначена для организации и учёта
          деятельности альпинистского клуба.
        </p>

        <p class="mt-3">
          Здесь можно управлять информацией о горах, маршрутах,
          альпинистах и группах, планировать восхождения,
          фиксировать их результаты и формировать отчёты.
        </p>
      </v-card-text>
    </v-card>

    <h2 class="mb-4">Возможности системы</h2>

    <v-row>
      <v-col cols="12" md="4">
        <v-card height="100%" class="pa-3">
          <v-card-title>
            <v-icon color="primary" class="mr-2">
              mdi-image-filter-hdr
            </v-icon>
            Горы и маршруты
          </v-card-title>

          <v-card-text>
            Информация о горных вершинах, маршрутах
            и контрольных точках.
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="4">
        <v-card height="100%" class="pa-3">
          <v-card-title>
            <v-icon color="primary" class="mr-2">
              mdi-account-group
            </v-icon>
            Альпинисты и группы
          </v-card-title>

          <v-card-text>
            Учёт альпинистских клубов, участников
            и формирование групп.
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="4">
        <v-card height="100%" class="pa-3">
          <v-card-title>
            <v-icon color="primary" class="mr-2">
              mdi-hiking
            </v-icon>
            Восхождения
          </v-card-title>

          <v-card-text>
            Планирование восхождений, регистрация результатов
            и происшествий, просмотр статистики.
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>
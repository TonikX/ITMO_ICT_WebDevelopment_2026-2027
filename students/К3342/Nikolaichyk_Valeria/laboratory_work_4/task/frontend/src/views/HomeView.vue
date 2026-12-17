<template>
  <v-container class="mt-6">

    <v-card color="primary" class="pa-8 mb-6" rounded="lg">
      <v-icon size="55">mdi-paw</v-icon>

      <h1 class="mt-3">
        Информационная система зоопарка
      </h1>

      <p class="mt-3">
        Управление животными, сотрудниками и ресурсами зоопарка
      </p>
    </v-card>

    <h2 class="mb-5">Разделы системы</h2>

    <v-row>
      <v-col
          v-for="section in sections"
          :key="section.title"
          cols="12"
          sm="6"
          md="4"
      >
        <v-card
            class="pa-5"
            height="100%"
            elevation="3"
            rounded="lg"
        >
          <v-icon size="45" color="primary">
            {{ section.icon }}
          </v-icon>

          <h2 class="my-3">{{ section.title }}</h2>

          <p class="mb-5">{{ section.description }}</p>

          <v-btn
              color="primary"
              variant="outlined"
              block
              :to="section.ready ? section.path : undefined"
              :disabled="!section.ready"
          >
            Открыть раздел
          </v-btn>

        </v-card>
      </v-col>
    </v-row>

    <div class="mt-8">

      <v-btn color="primary" to="/profile" class="mr-3">
        <v-icon start>mdi-account</v-icon>
        Личный кабинет
      </v-btn>

      <v-btn color="error" @click="logout">
        <v-icon start>mdi-logout</v-icon>
        Выйти
      </v-btn>

    </div>

  </v-container>
</template>

<script>
import api from '../api'

export default {
  data() {
    return {
      sections: [
        {
          title: 'Животные',
          description: 'Учёт животных и их характеристик',
          icon: 'mdi-paw',
          path: '/animals',
          ready: true
        },
        {
          title: 'Рационы',
          description: 'Управление кормлением животных',
          icon: 'mdi-food-apple',
          path: '/diets',
          ready: true
        },
        {
          title: 'Размещение',
          description: 'Отделы, здания, вольеры и зоны обитания',
          icon: 'mdi-home-group',
          path: '/placement',
          ready: true
        },
        {
          title: 'Сотрудники',
          description: 'Смотрители и ветеринары зоопарка',
          icon: 'mdi-account-group',
          path: '/employees',
          ready: true
        },
        {
          title: 'Аренда и приобретение',
          description: 'Учёт аренды и покупки животных',
          icon: 'mdi-handshake',
          path: '/leases',
          ready: true
        },
        {
          title: 'Статистика и отчёты',
          description: 'Аналитические запросы и сводные отчёты',
          icon: 'mdi-chart-bar',
          path: '/reports',
          ready: true
        }
      ]
    }
  },

  methods: {
    async logout() {
      try {
        await api.post('/auth/token/logout/')
      } catch (e) {
        console.error(e)
      } finally {
        localStorage.removeItem('token')
        this.$router.push('/login')
      }
    }
  }
}
</script>
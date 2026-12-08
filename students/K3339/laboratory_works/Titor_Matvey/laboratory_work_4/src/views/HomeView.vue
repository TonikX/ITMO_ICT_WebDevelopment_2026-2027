<template>
  <v-row>
    <v-col cols="12" md="4">
      <v-card color="indigo-lighten-5">
        <v-card-title>Открытые вакансии</v-card-title>
        <v-card-text class="text-h4">{{ openVacancies }}</v-card-text>
        <v-card-actions><v-btn to="/vacancies">Смотреть</v-btn></v-card-actions>
      </v-card>
    </v-col>
    <v-col cols="12" md="4">
      <v-card color="teal-lighten-5">
        <v-card-title>Соискатели</v-card-title>
        <v-card-text class="text-h4">{{ applicants }}</v-card-text>
        <v-card-actions><v-btn to="/applicants">Смотреть</v-btn></v-card-actions>
      </v-card>
    </v-col>
    <v-col cols="12" md="4">
      <v-card color="amber-lighten-5">
        <v-card-title>Активные пособия</v-card-title>
        <v-card-text class="text-h4">{{ activeBenefits }}</v-card-text>
        <v-card-actions><v-btn to="/benefits">Смотреть</v-btn></v-card-actions>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import api from '../api'

export default {
  data() {
    return { openVacancies: 0, applicants: 0, activeBenefits: 0 }
  },
  async mounted() {
    const [v, a, b] = await Promise.all([
      api.get('vacancies/', { params: { state: 'open' } }),
      api.get('applicants/'),
      api.get('benefits/active/'),
    ])
    this.openVacancies = v.data.count
    this.applicants = a.data.count
    this.activeBenefits = b.data.length
  },
}
</script>

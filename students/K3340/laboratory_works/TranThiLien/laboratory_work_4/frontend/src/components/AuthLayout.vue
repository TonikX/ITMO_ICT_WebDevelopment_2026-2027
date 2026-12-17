<template>
  <v-container class="fill-height" fluid>
    <v-row justify="center" align="center">
      <v-col cols="12" sm="8" md="5" lg="4">
        <div class="text-center mb-6">
          <v-icon size="48" color="primary">mdi-bookshelf</v-icon>
          <div class="text-h5 page-title mt-2">Библиотека</div>
          <div class="text-body-2 text-medium-emphasis">рабочее место библиотекаря</div>
        </div>
        <v-card class="pa-2" elevation="2">
          <v-card-title class="text-h6">{{ title }}</v-card-title>
          <v-card-text>
            <slot />
          </v-card-text>
        </v-card>
        <div class="text-center mt-4 text-body-2">
          <slot name="footer" />
        </div>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
defineProps({ title: { type: String, required: true } })
</script>

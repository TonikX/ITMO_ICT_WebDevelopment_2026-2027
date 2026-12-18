<template>
  <v-container class="py-8">
    <v-card>
      <v-card-title>{{ title }}</v-card-title>
      <v-card-text>{{ description }}</v-card-text>
    </v-card>
  </v-container>
</template>

<script>
export default {
  name: 'SectionPlaceholder',
  props: {
    title: {
      type: String,
      required: true,
    },
    description: {
      type: String,
      required: true,
    },
  },
}
</script>

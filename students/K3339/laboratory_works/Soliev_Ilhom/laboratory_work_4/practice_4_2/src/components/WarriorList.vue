<template>
  <v-card>
    <v-card-title>Воины ({{ warriors.length }})</v-card-title>
    <v-card-text v-if="!warriors.length">Список пуст.</v-card-text>
    <v-list v-else>
      <v-list-item
        v-for="warrior in warriors"
        :key="warrior.id"
        :title="warrior.name"
        :subtitle="`Раса: ${warrior.race_display || warrior.race}, уровень: ${warrior.level}`"
      />
    </v-list>
  </v-card>
</template>

<script>
export default {
  name: 'WarriorList',
  props: {
    warriors: {
      type: Array,
      required: true,
    },
  },
}
</script>

<script setup>
import { computed } from "vue";
import { money } from "../format";

const lines = defineModel({ required: true });
const props = defineProps({
  services: Array,
  original: { type: Array, default: () => [] },
  locked: Boolean,
});

// Для уже записанной услуги показываем цену из приёма, даже если прайс изменился.
function price(id) {
  const saved = props.original.find((line) => line.service === id);
  if (saved) return saved.unit_price;
  return props.services.find((service) => service.id === id)?.current_price ?? 0;
}

const total = computed(() => {
  let kopecks = 0;
  for (const line of lines.value) {
    kopecks += Math.round(price(line.service) * 100) * line.quantity;
  }
  return kopecks / 100;
});
</script>
<template>
  <header>
    <h3>Услуги</h3>
    <v-spacer />
    <v-btn
      v-if="!locked"
      color="primary"
      variant="tonal"
      prepend-icon="mdi-plus"
      @click="lines.push({ quantity: 1 })"
    >
      Услуга
    </v-btn>
  </header>
  <div v-for="(line, index) in lines" :key="index" class="line">
    <v-autocomplete
      v-model="line.service"
      label="Услуга"
      :disabled="locked"
      :items="services.filter((s) => s.is_active || s.id === line.service)"
      item-title="name"
      item-value="id"
    />
    <v-text-field
      v-model="line.quantity"
      label="Кол-во"
      type="number"
      min="1"
      :disabled="locked"
    />
    <span>{{ money(price(line.service)) }} / ед.</span>
    <v-btn v-if="!locked" icon="mdi-close" variant="text" @click="lines.splice(index, 1)" />
  </div>
  <h3>Итого · {{ money(total) }}</h3>
</template>

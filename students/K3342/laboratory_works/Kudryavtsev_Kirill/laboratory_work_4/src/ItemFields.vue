<script setup>
import { data } from './api'
defineProps({ item: Object, used: Array })
</script>

<template>
  <div class="item-fields">
    <label>Товар
      <select required v-model="item.product">
        <option value="" disabled>Выберите товар</option>
        <option v-for="product in data.products" :key="product.id" :value="product.id"
          :disabled="used.includes(product.id) && product.id !== item.product">
          {{ product.product_code }} · {{ product.product_name }}, {{ product.unit_of_measure }}
        </option>
      </select>
    </label>
    <label>Количество<input type="number" min="0.001" step="0.001" required v-model="item.quantity"></label>
    <label>Цена за ед., ₽<input type="number" min="0.01" step="0.01" required v-model="item.unit_price"></label>
  </div>
</template>

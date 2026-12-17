<template>
  <section class="section-page">
    <div class="mb-6">
      <div class="text-overline text-primary font-weight-bold">ZOOCARE · УПРАВЛЕНИЕ</div>
      <h1 class="text-h4 font-weight-bold">{{ section.title }}</h1>
      <p class="text-body-2 text-medium-emphasis mt-2">{{ section.description }}</p>
    </div>
    <v-row>
      <v-col v-for="item in section.items" :key="item.key" cols="12" sm="6" lg="4">
        <v-card class="h-100 section-card" rounded="lg" elevation="0" border :to="`/management/${item.key}`">
          <v-card-text class="pa-5">
            <v-avatar color="primary" variant="tonal" rounded="lg" size="46"><v-icon :icon="item.icon" size="24" /></v-avatar>
            <div class="text-h6 font-weight-bold mt-4">{{ item.title }}</div>
            <div class="text-body-2 text-medium-emphasis mt-2">{{ item.description }}</div>
            <div class="d-flex align-center text-primary text-body-2 font-weight-medium mt-5">Открыть раздел <v-icon icon="mdi-arrow-right" class="ml-1" size="18" /></div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </section>
</template>
<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
const route = useRoute()
const sections: Record<string, { title: string; description: string; items: { key: string; title: string; description: string; icon: string }[] }> = {
  directories: { title: 'Справочники', description: 'Базовые сведения о видах животных, местах обитания и системах питания.', items: [
    { key: 'species', title: 'Виды животных', description: 'Классы, характеристики и нормативная температура видов.', icon: 'mdi-paw' },
    { key: 'habitat-zones', title: 'Зоны обитания', description: 'Континенты, страны и природные зоны.', icon: 'mdi-earth' },
    { key: 'diet-types', title: 'Типы питания', description: 'Категории и описание типов питания.', icon: 'mdi-food-apple-outline' },
    { key: 'diets', title: 'Рационы', description: 'Состав и описание рационов зоопарка.', icon: 'mdi-bowl-mix-outline' },
    { key: 'animal-diets', title: 'Назначение рационов', description: 'Периоды действия рационов для отдельных животных.', icon: 'mdi-calendar-check-outline' },
  ] },
  structure: { title: 'Структура зоопарка и размещение', description: 'Управление подразделениями, зданиями, вольерами и историей размещения животных.', items: [
    { key: 'departments', title: 'Отделы', description: 'Организационная структура зоопарка.', icon: 'mdi-domain' },
    { key: 'buildings', title: 'Здания', description: 'Здания и их принадлежность к отделам.', icon: 'mdi-office-building-outline' },
    { key: 'enclosures', title: 'Вольеры', description: 'Номера, типы и параметры изоляции вольеров.', icon: 'mdi-home-group' },
    { key: 'features', title: 'Особенности вольеров', description: 'Справочник характеристик и оснащения.', icon: 'mdi-tune-variant' },
    { key: 'enclosure-features', title: 'Оснащение вольеров', description: 'Связь вольеров с доступными особенностями.', icon: 'mdi-link-variant' },
    { key: 'animal-placements', title: 'История размещения', description: 'История нахождения животных в вольерах.', icon: 'mdi-map-marker-path' },
  ] },
  staff: { title: 'Сотрудники', description: 'Сведения о персонале и назначениях специалистов на животных.', items: [
    { key: 'employees', title: 'Сотрудники', description: 'Личные и контактные данные персонала.', icon: 'mdi-account-group-outline' },
    { key: 'keepers', title: 'Смотрители', description: 'Сотрудники с ролью смотрителя.', icon: 'mdi-account-heart-outline' },
    { key: 'veterinarians', title: 'Ветеринары', description: 'Сотрудники ветеринарной службы.', icon: 'mdi-medical-bag' },
    { key: 'animal-keepers', title: 'Назначения смотрителей', description: 'Ответственные смотрители и сроки назначения.', icon: 'mdi-account-check-outline' },
    { key: 'animal-veterinarians', title: 'Назначения ветеринаров', description: 'Ветеринарное сопровождение животных.', icon: 'mdi-stethoscope' },
  ] },
  operations: { title: 'Приобретение и аренда', description: 'Учёт организаций-партнёров, приобретения и аренды животных.', items: [
    { key: 'organizations', title: 'Организации', description: 'Контактные данные партнёров зоопарка.', icon: 'mdi-domain' },
    { key: 'animal-purchases', title: 'Приобретение животных', description: 'Учёт продавца, даты и стоимости приобретения.', icon: 'mdi-cart-plus' },
    { key: 'animal-rentals', title: 'Аренда животных', description: 'Направление, партнёр, сроки и стоимость аренды.', icon: 'mdi-handshake-outline' },
  ] },
}
type SectionConfig = { title: string; description: string; items: { key: string; title: string; description: string; icon: string }[] }
const defaultSection: SectionConfig = { title: 'Справочники', description: 'Базовые сведения о видах животных, местах обитания и системах питания.', items: [
  { key: 'species', title: 'Виды животных', description: 'Классы, характеристики и нормативная температура видов.', icon: 'mdi-paw' },
  { key: 'habitat-zones', title: 'Зоны обитания', description: 'Континенты, страны и природные зоны.', icon: 'mdi-earth' },
  { key: 'diet-types', title: 'Типы питания', description: 'Категории и описание типов питания.', icon: 'mdi-food-apple-outline' },
  { key: 'diets', title: 'Рационы', description: 'Состав и описание рационов зоопарка.', icon: 'mdi-bowl-mix-outline' },
  { key: 'animal-diets', title: 'Назначение рационов', description: 'Периоды действия рационов для отдельных животных.', icon: 'mdi-calendar-check-outline' },
] }
const section = computed<SectionConfig>(() => {
  const key = String(route.meta.sectionKey ?? '')
  const selectedSection = sections[key]
  return selectedSection !== undefined ? selectedSection : defaultSection
})
</script>
<style scoped>.section-page{max-width:1450px;margin:0 auto}.section-card{transition:transform .15s ease,box-shadow .15s ease}.section-card:hover{transform:translateY(-2px);box-shadow:0 8px 24px rgba(20,40,80,.08)!important}</style>

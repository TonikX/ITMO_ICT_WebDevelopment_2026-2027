<script setup>
import { onMounted } from "vue";
import StudioHeader from "@/components/StudioHeader.vue";
import StudioFooter from "@/components/StudioFooter.vue";
import { useThemeStore } from "@/stores/theme";
import { useToastStore } from "@/stores/toast";
import { initDitherTextures } from "@/utils/dither";

const theme = useThemeStore();
const toast = useToastStore();

onMounted(() => {
  initDitherTextures();
  theme.init();
});
</script>

<template>
  <v-app>
    <a class="skip" href="#main-content">К содержимому</a>
    <StudioHeader />
    <main id="main-content" class="wrap" style="flex: 1;">
      <RouterView />
    </main>
    <StudioFooter />
    <output v-if="toast.message" class="studio-toast" role="status">{{ toast.message }}</output>
  </v-app>
</template>

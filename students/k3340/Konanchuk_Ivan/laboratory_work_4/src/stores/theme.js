import { ref } from "vue";
import { defineStore } from "pinia";
import { vuetify } from "@/plugins/vuetify";
import { rebuildAllDitherLayers } from "@/utils/dither";

const THEME_KEY = "printstudio_theme";

export const useThemeStore = defineStore("theme", () => {
  const isLight = ref(localStorage.getItem(THEME_KEY) === "light");

  function applyTheme(light) {
    isLight.value = Boolean(light);
    document.body.classList.toggle("light", isLight.value);
    vuetify.theme.global.name.value = isLight.value ? "light" : "dark";
    localStorage.setItem(THEME_KEY, isLight.value ? "light" : "dark");
    rebuildAllDitherLayers();
  }

  function init() {
    applyTheme(isLight.value);
  }

  function toggle() {
    applyTheme(!isLight.value);
  }

  return { isLight, init, toggle, applyTheme };
});

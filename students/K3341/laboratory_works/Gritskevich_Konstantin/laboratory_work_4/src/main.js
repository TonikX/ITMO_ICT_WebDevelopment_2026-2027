import { createApp } from "vue";
import { createVuetify } from "vuetify";
import {
  VAlert,
  VApp,
  VAutocomplete,
  VBtn,
  VCard,
  VCardActions,
  VCardText,
  VCardTitle,
  VChip,
  VDialog,
  VIcon,
  VList,
  VListItem,
  VListSubheader,
  VMain,
  VNavigationDrawer,
  VProgressLinear,
  VSelect,
  VSnackbar,
  VSpacer,
  VSwitch,
  VTable,
  VTextField,
} from "vuetify/components";
import * as directives from "vuetify/directives";
import { ru } from "vuetify/locale";
import "vuetify/styles";
import "@mdi/font/css/materialdesignicons.css";
import "./style.css";
import App from "./App.vue";
const field = { variant: "outlined", density: "comfortable", hideDetails: "auto" };
createApp(App)
  .use(
    createVuetify({
      components: {
        VAlert,
        VApp,
        VAutocomplete,
        VBtn,
        VCard,
        VCardActions,
        VCardText,
        VCardTitle,
        VChip,
        VDialog,
        VIcon,
        VList,
        VListItem,
        VListSubheader,
        VMain,
        VNavigationDrawer,
        VProgressLinear,
        VSelect,
        VSnackbar,
        VSpacer,
        VSwitch,
        VTable,
        VTextField,
      },
      directives,
      locale: { locale: "ru", messages: { ru } },
      theme: {
        themes: {
          light: {
            colors: {
              primary: "#00695d",
              background: "#f4f7f9",
              surface: "#ffffff",
              "on-surface": "#162f3c",
            },
          },
        },
      },
      defaults: {
        VBtn: { rounded: "lg", elevation: 0 },
        VTextField: field,
        VSelect: field,
        VAutocomplete: field,
      },
    }),
  )
  .mount("#app");

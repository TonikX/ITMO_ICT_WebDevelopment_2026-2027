import { createApp } from "vue";
import { createRouter, createWebHistory } from "vue-router";
import { createVuetify } from "vuetify";
import {
  VAlert,
  VApp,
  VAppBar,
  VAppBarTitle,
  VBtn,
  VCard,
  VCardActions,
  VCardText,
  VCol,
  VContainer,
  VExpansionPanel,
  VExpansionPanelText,
  VExpansionPanels,
  VForm,
  VMain,
  VProgressLinear,
  VRow,
  VSelect,
  VSwitch,
  VTab,
  VTable,
  VTabs,
  VTextField,
  VTextarea,
} from "vuetify/components";
import * as directives from "vuetify/directives";
import "./style.css";
import "vuetify/styles";
import "@mdi/font/css/materialdesignicons.css";
import App from "./App.vue";
import Screen from "./Screen.vue";
import { session } from "./api";
const routes = [
  "tables",
  "tables/:id",
  "register",
  "login",
  "profile",
  "bookings",
  "admin/bookings",
  "admin/catalog",
  "admin/tariffs",
  "admin/opening-hours",
  "admin/reports",
].map((path) => ({
  path: `/${path}`,
  component: Screen,
  meta: {
    auth: /^(profile|bookings|admin)/.test(path),
    staff: path.startsWith("admin/"),
  },
}));
routes.push(
  { path: "/", redirect: "/tables" },
  { path: "/:pathMatch(.*)*", redirect: "/tables" },
);
const router = createRouter({ history: createWebHistory(), routes });
router.beforeEach((to) =>
  to.meta.auth && !session.user
    ? { path: "/login", query: { next: to.fullPath } }
    : to.meta.staff && !session.user?.is_staff
      ? "/tables"
      : true,
);
createApp(App)
  .use(router)
  .use(
    createVuetify({
      components: {
        VAlert,
        VApp,
        VAppBar,
        VAppBarTitle,
        VBtn,
        VCard,
        VCardActions,
        VCardText,
        VCol,
        VContainer,
        VExpansionPanel,
        VExpansionPanelText,
        VExpansionPanels,
        VForm,
        VMain,
        VProgressLinear,
        VRow,
        VSelect,
        VSwitch,
        VTab,
        VTable,
        VTabs,
        VTextField,
        VTextarea,
      },
      directives,
      theme: {
        defaultTheme: "club",
        themes: {
          club: {
            dark: false,
            colors: {
              primary: "#175c49",
              secondary: "#b47a3c",
              background: "#f5f5ef",
              surface: "#ffffff",
            },
          },
        },
      },
    }),
  )
  .mount("#app");

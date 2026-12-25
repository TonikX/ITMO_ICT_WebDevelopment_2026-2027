<script setup>
import { ref } from "vue";
import { api } from "./api";
import { provideFeedback } from "./composables/useFeedback";
import LoginView from "./views/LoginView.vue";
import ClinicWorkspace from "./views/ClinicWorkspace.vue";

const { busy, error, notice, run } = provideFeedback();
const user = ref(null);
async function init() {
  user.value = await run(() => api("/auth/users/me/"));
}
if (sessionStorage.token) init();
function logout() {
  run(async () => {
    try {
      await api("/auth/token/logout/", "POST");
    } finally {
      sessionStorage.removeItem("token");
      user.value = null;
      notice.value = "";
    }
  });
}
</script>

<template>
  <v-app>
    <v-progress-linear v-if="busy" indeterminate color="primary" fixed style="z-index: 3000" />

    <LoginView v-if="!user" @login="init" />
    <ClinicWorkspace v-else v-model:user="user" @logout="logout" />
    <v-snackbar :model-value="!!error" @update:model-value="error = ''" color="error">
      {{ error }}
    </v-snackbar>
    <v-snackbar :model-value="!!notice" @update:model-value="notice = ''" color="primary">
      {{ notice }}
    </v-snackbar>
  </v-app>
</template>

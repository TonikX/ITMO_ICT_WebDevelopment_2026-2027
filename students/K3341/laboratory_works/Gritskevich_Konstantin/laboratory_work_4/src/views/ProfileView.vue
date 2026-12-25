<script setup>
import { ref, computed } from "vue";
import { api } from "../api";
import { useFeedback } from "../composables/useFeedback";

const user = defineModel("user", { required: true });
const { run, notice } = useFeedback();
const password = ref({});
const access = computed(() => user.value?.role || user.value?.is_superuser);
function profile(change) {
  run(async () => {
    if (change) {
      await api("/auth/users/set_password/", "POST", password.value);
      password.value = {};
      notice.value = "Пароль изменён";
    } else {
      const { email, phone } = user.value;
      user.value = await api("/auth/users/me/", "PATCH", { email, phone });
      notice.value = "Профиль обновлён";
    }
  });
}
</script>

<template>
  <section class="profile">
    <v-alert v-if="!access" type="info" variant="tonal">
      Для доступа к данным обратитесь к администратору клиники.
    </v-alert>
    <h3>
      {{ user.username }} ·
      {{
        user.is_superuser || user.role === "admin"
          ? "Администратор"
          : user.role
            ? "Сотрудник"
            : "Без роли"
      }}
    </h3>
    <v-text-field v-model="user.email" label="Электронная почта" />
    <v-text-field v-model="user.phone" label="Телефон" />
    <v-btn color="primary" @click="profile(false)">Сохранить</v-btn>
    <h3>Смена пароля</h3>
    <v-text-field type="password" label="Текущий пароль" v-model="password.current_password" />
    <v-text-field type="password" label="Новый пароль" v-model="password.new_password" />
    <v-btn @click="profile(true)" variant="tonal">Изменить пароль</v-btn>
  </section>
</template>

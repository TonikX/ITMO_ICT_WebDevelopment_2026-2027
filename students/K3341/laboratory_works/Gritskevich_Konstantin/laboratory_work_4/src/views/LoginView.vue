<script setup>
import { ref } from "vue";
import { api } from "../api";
import { useFeedback } from "../composables/useFeedback";

const emit = defineEmits(["login"]);
const { busy, error, run } = useFeedback();
const auth = ref({}),
  register = ref(false);
async function login() {
  const authenticated = await run(async () => {
    if (register.value) await api("/auth/users/", "POST", auth.value);
    const { username, password } = auth.value;
    sessionStorage.token = (
      await api("/auth/token/login/", "POST", { username, password })
    ).auth_token;
    auth.value = {};
    register.value = false;
    return true;
  });
  if (authenticated) emit("login");
}
</script>

<template>
  <div class="login">
    <aside>
      <div class="brand">
        <v-icon>mdi-medical-bag</v-icon>
        Контур
      </div>
      <div>
        <small>ЛЕЧЕБНАЯ КЛИНИКА</small>
        <h1>
          Рабочее место
          <br />
          сотрудника
        </h1>
      </div>
      <svg viewBox="0 0 640 220" fill="none" stroke="#75e0bd" stroke-width="2">
        <path d="M0 124H142Q166 124 179 98L194 66L216 161L247 13L277 201L302 92L318 124H640" />
      </svg>
    </aside>
    <form @submit.prevent="login">
      <h2>{{ register ? "Регистрация" : "Вход в систему" }}</h2>
      <p>
        {{
          register
            ? "Доступ к данным выдаёт администратор."
            : "Используйте учётную запись клиники."
        }}
      </p>
      <v-text-field v-model="auth.username" label="Логин" autocomplete="username" required />
      <v-text-field
        v-if="register"
        v-model="auth.email"
        label="Электронная почта"
        type="email"
        required
      />
      <v-text-field
        v-model="auth.password"
        label="Пароль"
        type="password"
        :autocomplete="register ? 'new-password' : 'current-password'"
        required
      />
      <v-btn color="primary" size="large" type="submit" :loading="busy">
        {{ register ? "Создать аккаунт" : "Войти" }}
      </v-btn>
      <v-btn
        variant="text"
        color="primary"
        @click="
          register = !register;
          error = '';
        "
      >
        {{ register ? "Вернуться ко входу" : "Зарегистрироваться" }}
      </v-btn>
    </form>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import DitherButton from "@/components/DitherButton.vue";
import { useAuthStore } from "@/stores/auth";
import { useToastStore } from "@/stores/toast";
import { extractApiError } from "@/utils/format";

const auth = useAuthStore();
const toast = useToastStore();
const route = useRoute();
const router = useRouter();

const form = reactive({
  username: typeof route.query.username === "string" ? route.query.username : "",
  password: "",
});
const error = ref("");
const submitting = ref(false);

const isDev = import.meta.env.DEV;
const demoAccounts = [
  { username: "demo_operator", label: "Иван Конанчук", role: "Оператор" },
  { username: "demo_operator_2", label: "Бобёр Хмурый", role: "Оператор 2" },
  { username: "demo_client", label: "Лёня Завозной", role: "Клиент" },
  { username: "demo_client_2", label: "Аня Мирная", role: "Клиент 2" },
];

function fillDemo(username) {
  form.username = username;
  form.password = "DemoOnly123!";
  error.value = "";
}

async function onSubmit() {
  error.value = "";
  const username = form.username.trim();
  if (!username || !form.password) {
    error.value = "Укажите логин и пароль.";
    return;
  }
  submitting.value = true;
  try {
    await auth.login(username, form.password);
    toast.show(`Добро пожаловать, ${auth.displayName}`);
    const next = typeof route.query.next === "string" ? route.query.next : "";
    if (next.startsWith("/") && !next.startsWith("//")) {
      await router.replace(next);
    } else {
      await router.replace(auth.homeRoute);
    }
  } catch (err) {
    error.value = extractApiError(err, "Неверный логин или пароль.");
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <section class="page-head">
    <div class="date">PrintStudio</div>
    <h1>Вход</h1>
    <p>Авторизация клиентов и операторов студии 3D-печати.</p>
  </section>

  <section class="split-2 page-section">
    <form class="studio-form auth-form" novalidate @submit.prevent="onSubmit">
      <h2>Учётная запись</h2>

      <label>
        Логин
        <input
          v-model="form.username"
          type="text"
          name="username"
          autocomplete="username"
          placeholder="demo_client"
          required
        />
      </label>

      <label>
        Пароль
        <input
          v-model="form.password"
          type="password"
          name="password"
          autocomplete="current-password"
          placeholder="••••••••"
          required
        />
      </label>

      <p v-if="error" class="form-error" role="alert">{{ error }}</p>

      <div class="actions form-actions-left">
        <DitherButton type="submit" variant="primary" icon="play" :loading="submitting">
          {{ submitting ? "Вход..." : "Войти" }}
        </DitherButton>
        <RouterLink to="/register" class="outline">Создать аккаунт</RouterLink>
      </div>
    </form>

    <aside class="aside-column">
      <h3>Роли в системе</h3>
      <div class="info-list">
        <div class="info-row">
          <strong>Клиент</strong>
          <p>Загружает характеристики 3D-моделей, оформляет заказы на печать и отслеживает прогресс по деталям и запускам.</p>
        </div>
        <div class="info-row">
          <strong>Оператор цеха</strong>
          <p>Берёт новые заказы в работу, распределяет печать по принтерам, фиксирует годные детали, ведёт справочники и отчёты.</p>
        </div>
      </div>

      <div v-if="isDev" class="demo-picker">
        <small>Быстрая подстановка для локальной демонстрации</small>
        <div class="demo-buttons">
          <button
            v-for="acc in demoAccounts"
            :key="acc.username"
            type="button"
            class="outline btn-sm"
            @click="fillDemo(acc.username)"
          >
            {{ acc.label }} ({{ acc.role }})
          </button>
        </div>
      </div>
    </aside>
  </section>
</template>

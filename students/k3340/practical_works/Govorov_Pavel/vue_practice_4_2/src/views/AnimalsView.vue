<script setup>
import { onMounted, ref } from "vue";
import api from "../api.js";
import AnimalForm from "../components/AnimalForm.vue";
import AnimalList from "../components/AnimalList.vue";

const username = ref("");
const password = ref("");
const animals = ref([]);
const error = ref("");
const loading = ref(false);
const signingIn = ref(false);
const token = ref(localStorage.getItem("practice-token") || "");

async function loadAnimals() {
  loading.value = true;
  try {
    const data = (await api.get("/api/animals/")).data;
    animals.value = Array.isArray(data) ? data : data.results || [];
    error.value = "";
  }
  catch (reason) {
    if (reason.response?.status === 401) {
      signOut();
      error.value = "Сессия истекла. Войдите в API ещё раз.";
      return;
    }
    error.value = reason.response?.data?.detail || "Не удалось получить животных.";
  } finally {
    loading.value = false;
  }
}

async function signIn() {
  error.value = "";
  signingIn.value = true;
  try {
    const result = await api.post("/auth/token/login/", { username: username.value, password: password.value });
    token.value = result.data.auth_token;
    localStorage.setItem("practice-token", token.value);
    password.value = "";
    await loadAnimals();
  } catch (reason) { error.value = "Не удалось войти. Проверь логин и пароль."; }
  finally { signingIn.value = false; }
}

function signOut() {
  token.value = "";
  animals.value = [];
  localStorage.removeItem("practice-token");
}

onMounted(() => { if (token.value) loadAnimals(); });
</script>

<template>
  <section class="intro"><p class="eyebrow">Учёт животных</p><h1>Зоопарк</h1><p>Добавляй животных и смотри актуальный список. Вольеры фильтруются по отделу, дате поступления и занятости.</p></section>
  <section v-if="!token" class="card login">
          <h2>Вход в API</h2>
    <form class="form-grid" @submit.prevent="signIn"><label>Логин<input v-model.trim="username" autocomplete="username" required /></label><label>Пароль<input v-model="password" type="password" autocomplete="current-password" required /></label><p v-if="error" class="error wide" role="alert">{{ error }}</p><button class="primary wide" :disabled="signingIn">{{ signingIn ? "Входим…" : "Войти" }}</button></form>
  </section>
  <template v-else>
    <div class="toolbar"><span>Подключение к API выполнено</span><button class="secondary" @click="signOut">Выйти</button></div>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <AnimalForm :animals="animals" @created="loadAnimals" />
    <AnimalList :animals="animals" :loading="loading" />
  </template>
</template>

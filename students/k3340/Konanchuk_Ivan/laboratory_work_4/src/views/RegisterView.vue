<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import DitherButton from "@/components/DitherButton.vue";
import { useAuthStore } from "@/stores/auth";
import { useToastStore } from "@/stores/toast";
import { extractApiError } from "@/utils/format";

const auth = useAuthStore();
const toast = useToastStore();
const router = useRouter();

const form = reactive({
  username: "",
  email: "",
  first_name: "",
  last_name: "",
  password: "",
  confirm_password: "",
});
const error = ref("");
const submitting = ref(false);

async function onSubmit() {
  error.value = "";
  const username = form.username.trim();
  const email = form.email.trim();
  if (!username || !email || !form.password) {
    error.value = "Заполните логин, email и пароль.";
    return;
  }
  if (form.password !== form.confirm_password) {
    error.value = "Пароли не совпадают.";
    return;
  }
  submitting.value = true;
  try {
    await auth.register({
      username,
      email,
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
      password: form.password,
    });
    toast.show("Аккаунт создан. Войдите в систему.");
    await router.push({ name: "login", query: { username } });
  } catch (err) {
    error.value = extractApiError(err, "Не удалось зарегистрироваться.");
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <section class="page-head">
    <div class="date">PrintStudio</div>
    <h1>Регистрация</h1>
    <p>Новые учётные записи создаются с правами клиента. После входа можно добавить 3D-модели и оформить заказ.</p>
  </section>

  <section class="split-2 page-section">
    <form class="studio-form auth-form" novalidate @submit.prevent="onSubmit">
      <h2>Данные нового клиента</h2>

      <div class="fields-2">
        <label>
          Логин *
          <input
            v-model="form.username"
            type="text"
            name="username"
            autocomplete="username"
            placeholder="ivan_3d"
            required
          />
        </label>

        <label>
          Email *
          <input
            v-model="form.email"
            type="email"
            name="email"
            autocomplete="email"
            placeholder="name@example.com"
            required
          />
        </label>
      </div>

      <div class="fields-2">
        <label>
          Имя
          <input
            v-model="form.first_name"
            type="text"
            name="first_name"
            autocomplete="given-name"
            placeholder="Иван"
          />
        </label>

        <label>
          Фамилия
          <input
            v-model="form.last_name"
            type="text"
            name="last_name"
            autocomplete="family-name"
            placeholder="Петров"
          />
        </label>
      </div>

      <div class="fields-2">
        <label>
          Пароль *
          <input
            v-model="form.password"
            type="password"
            name="password"
            autocomplete="new-password"
            required
          />
        </label>

        <label>
          Подтверждение пароля *
          <input
            v-model="form.confirm_password"
            type="password"
            name="confirm_password"
            autocomplete="new-password"
            required
          />
        </label>
      </div>

      <p v-if="error" class="form-error" role="alert">{{ error }}</p>

      <div class="actions form-actions-left">
        <DitherButton type="submit" variant="primary" icon="plus" :loading="submitting">
          {{ submitting ? "Создание..." : "Зарегистрироваться" }}
        </DitherButton>
        <RouterLink to="/login" class="outline">Уже есть аккаунт</RouterLink>
      </div>
    </form>

    <aside class="aside-column">
      <h3>Требования к паролю</h3>
      <div class="info-list">
        <div class="info-row">
          <strong>Длина и сложность</strong>
          <p>Не менее 8 символов; пароль не должен состоять только из цифр или совпадать с логином.</p>
        </div>
        <div class="info-row">
          <strong>Дополнительные контакты</strong>
          <p>Телефон, Telegram, описание и аватар можно указать в личном профиле после входа.</p>
        </div>
      </div>
    </aside>
  </section>
</template>

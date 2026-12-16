<script setup>
import { computed, reactive, ref, watch } from "vue";
import { useRouter } from "vue-router";
import DitherButton from "@/components/DitherButton.vue";
import StatusBadge from "@/components/StatusBadge.vue";
import { useAuthStore } from "@/stores/auth";
import { useToastStore } from "@/stores/toast";
import { extractApiError, formatDate } from "@/utils/format";

const auth = useAuthStore();
const toast = useToastStore();
const router = useRouter();

const profileForm = reactive({
  first_name: "",
  last_name: "",
  email: "",
  phone: "",
  telegram: "",
  bio: "",
  avatar_url: "",
});
const avatarBroken = ref(false);
const profileError = ref("");
const savingProfile = ref(false);

const passwordForm = reactive({
  current_password: "",
  new_password: "",
  confirm_password: "",
});
const passwordError = ref("");
const savingPassword = ref(false);
const loggingOut = ref(false);

function syncFromUser(user) {
  if (!user) return;
  profileForm.first_name = user.first_name || "";
  profileForm.last_name = user.last_name || "";
  profileForm.email = user.email || "";
  profileForm.phone = user.phone || "";
  profileForm.telegram = user.telegram || "";
  profileForm.bio = user.bio || "";
  profileForm.avatar_url = user.avatar_url || "";
  avatarBroken.value = false;
}

watch(() => auth.user, syncFromUser, { immediate: true });
watch(
  () => profileForm.avatar_url,
  () => {
    avatarBroken.value = false;
  },
);

const initials = computed(() => {
  const first = (profileForm.first_name || auth.user?.username || "?").trim()[0] || "?";
  const last = (profileForm.last_name || "").trim()[0] || "";
  return (first + last).toUpperCase();
});

const hasPreviewImage = computed(() => {
  const url = profileForm.avatar_url.trim();
  return Boolean(url) && !avatarBroken.value;
});

async function saveProfile() {
  profileError.value = "";
  savingProfile.value = true;
  try {
    await auth.updateProfile({
      first_name: profileForm.first_name.trim(),
      last_name: profileForm.last_name.trim(),
      email: profileForm.email.trim(),
      phone: profileForm.phone.trim(),
      telegram: profileForm.telegram.trim(),
      bio: profileForm.bio.trim(),
      avatar_url: profileForm.avatar_url.trim(),
    });
    toast.show("Профиль обновлён");
  } catch (err) {
    profileError.value = extractApiError(err, "Не удалось сохранить профиль.");
  } finally {
    savingProfile.value = false;
  }
}

async function savePassword() {
  passwordError.value = "";
  if (!passwordForm.current_password || !passwordForm.new_password) {
    passwordError.value = "Укажите текущий и новый пароль.";
    return;
  }
  if (passwordForm.new_password !== passwordForm.confirm_password) {
    passwordError.value = "Новые пароли не совпадают.";
    return;
  }
  savingPassword.value = true;
  try {
    await auth.changePassword(passwordForm.current_password, passwordForm.new_password);
    passwordForm.current_password = "";
    passwordForm.new_password = "";
    passwordForm.confirm_password = "";
    toast.show("Пароль изменён");
  } catch (err) {
    passwordError.value = extractApiError(err, "Не удалось сменить пароль.");
  } finally {
    savingPassword.value = false;
  }
}

async function handleLogout() {
  loggingOut.value = true;
  try {
    await auth.logout();
    toast.show("Вы вышли из аккаунта");
    await router.push({ name: "login" });
  } finally {
    loggingOut.value = false;
  }
}
</script>

<template>
  <section class="page-head">
    <div class="line page-head-row">
      <div>
        <div class="line title">
          <h1>Профиль</h1>
          <StatusBadge
            :tone="auth.isOperator ? 'completed' : 'new'"
            :label="auth.isOperator ? 'Оператор' : 'Клиент'"
          />
        </div>
        <p class="customer">
          <span class="mono">@{{ auth.user?.username }}</span>
          <time>Регистрация: {{ formatDate(auth.user?.date_joined) }}</time>
        </p>
      </div>
      <DitherButton variant="danger" :loading="loggingOut" @click="handleLogout">
        {{ loggingOut ? "Выход..." : "Выйти из аккаунта" }}
      </DitherButton>
    </div>
  </section>

  <section class="split-2 page-section">
    <form class="studio-form" novalidate @submit.prevent="saveProfile">
      <div class="line profile-avatar-row">
        <div class="avatar-box" :title="auth.displayName">
          <img
            v-if="hasPreviewImage"
            :src="profileForm.avatar_url.trim()"
            alt="Аватар пользователя"
            @error="avatarBroken = true"
          />
          <span v-else>{{ initials }}</span>
        </div>
        <div>
          <h2>Личные данные</h2>
          <small>Логин {{ auth.user?.username }} не редактируется</small>
        </div>
      </div>

      <div class="fields-2">
        <label>
          Имя
          <input v-model="profileForm.first_name" type="text" autocomplete="given-name" />
        </label>
        <label>
          Фамилия
          <input v-model="profileForm.last_name" type="text" autocomplete="family-name" />
        </label>
      </div>

      <label>
        Email
        <input v-model="profileForm.email" type="email" autocomplete="email" />
      </label>

      <div class="fields-2">
        <label>
          Телефон
          <input v-model="profileForm.phone" type="tel" placeholder="+7 (999) 000-00-00" />
        </label>
        <label>
          Telegram
          <input v-model="profileForm.telegram" type="text" placeholder="@username" />
        </label>
      </div>

      <label>
        Ссылка на аватар (URL)
        <input
          v-model="profileForm.avatar_url"
          type="url"
          placeholder="https://example.com/avatar.png"
        />
      </label>

      <label>
        О себе
        <textarea
          v-model="profileForm.bio"
          maxlength="500"
          placeholder="Специализация, предпочтения по печати или контакты"
        ></textarea>
      </label>

      <p v-if="profileError" class="form-error" role="alert">{{ profileError }}</p>

      <div class="actions form-actions-left">
        <DitherButton type="submit" variant="primary" icon="check" :loading="savingProfile">
          {{ savingProfile ? "Сохранение..." : "Сохранить профиль" }}
        </DitherButton>
      </div>
    </form>

    <aside class="aside-column">
      <form class="studio-form" novalidate @submit.prevent="savePassword">
        <h2>Смена пароля</h2>
        <p>После смены пароля текущая сессия остаётся активной.</p>

        <label>
          Текущий пароль
          <input
            v-model="passwordForm.current_password"
            type="password"
            autocomplete="current-password"
            required
          />
        </label>

        <label>
          Новый пароль
          <input
            v-model="passwordForm.new_password"
            type="password"
            autocomplete="new-password"
            required
          />
        </label>

        <label>
          Подтверждение нового пароля
          <input
            v-model="passwordForm.confirm_password"
            type="password"
            autocomplete="new-password"
            required
          />
        </label>

        <p v-if="passwordError" class="form-error" role="alert">{{ passwordError }}</p>

        <div class="actions form-actions-left">
          <DitherButton type="submit" variant="finish" icon="check" :loading="savingPassword">
            {{ savingPassword ? "Обновление..." : "Обновить пароль" }}
          </DitherButton>
        </div>
      </form>
    </aside>
  </section>
</template>

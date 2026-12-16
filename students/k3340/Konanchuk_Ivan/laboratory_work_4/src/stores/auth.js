import { computed, ref } from "vue";
import { defineStore } from "pinia";
import { authApi } from "@/api/auth";
import { TOKEN_STORAGE_KEY } from "@/api/client";

export const useAuthStore = defineStore("auth", () => {
  const token = ref(localStorage.getItem(TOKEN_STORAGE_KEY) || "");
  const user = ref(null);
  const initialized = ref(false);

  const isAuthenticated = computed(() => Boolean(token.value && user.value));
  const isOperator = computed(() => Boolean(user.value?.is_operator));
  const displayName = computed(() => {
    if (!user.value) return "";
    const full = `${user.value.first_name || ""} ${user.value.last_name || ""}`.trim();
    return full || user.value.username;
  });
  const homeRoute = computed(() => (isOperator.value ? "/operator" : "/orders"));

  function setToken(value) {
    token.value = value || "";
    if (token.value) {
      localStorage.setItem(TOKEN_STORAGE_KEY, token.value);
    } else {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  }

  function clearSession() {
    setToken("");
    user.value = null;
  }

  async function init() {
    if (initialized.value) return;
    if (token.value) {
      try {
        user.value = await authApi.getMe();
      } catch (err) {
        const status = err?.response?.status;
        if (status === 401 || status === 403) {
          clearSession();
        }
      }
    }
    initialized.value = true;
  }

  async function login(username, password) {
    const res = await authApi.login({ username, password });
    setToken(res.auth_token);
    user.value = await authApi.getMe();
    initialized.value = true;
    return user.value;
  }

  async function register(payload) {
    return authApi.register(payload);
  }

  async function updateProfile(payload) {
    user.value = await authApi.updateMe(payload);
    return user.value;
  }

  async function changePassword(currentPassword, newPassword) {
    await authApi.setPassword({
      current_password: currentPassword,
      new_password: newPassword,
    });
  }

  async function logout() {
    try {
      if (token.value) {
        await authApi.logout();
      }
    } catch {
      // Токен мог уже быть отозван на сервере, всё равно очищаем локальную сессию.
    } finally {
      clearSession();
    }
  }

  return {
    token,
    user,
    initialized,
    isAuthenticated,
    isOperator,
    displayName,
    homeRoute,
    init,
    login,
    register,
    updateProfile,
    changePassword,
    logout,
    clearSession,
  };
});

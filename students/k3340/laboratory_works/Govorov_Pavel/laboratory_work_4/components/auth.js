(function () {
  window.ZooComponents = window.ZooComponents || {};
  window.ZooComponents.AuthPanel = {
    props: ["isRegister", "login", "registration", "error", "notice"],
    emits: ["update:isRegister", "signIn", "signUp"],
    template: `
      <div class="auth-page">
        <v-card class="auth-card panel" elevation="0">
          <div class="brand mb-7"><span class="brand-mark"><v-icon icon="mdi-paw" /></span><span>Зоопарк <span class="muted">· вариант 19</span></span></div>
          <template v-if="!isRegister">
            <div class="eyebrow">Система учёта животных</div><h1 class="title">Вход в систему</h1><p class="muted mb-5">Используйте учётную запись сотрудника зоопарка.</p>
            <v-text-field v-model="login.username" label="Логин" variant="outlined" />
            <v-text-field v-model="login.password" label="Пароль" type="password" variant="outlined" @keyup.enter="$emit('signIn')" />
            <v-btn block color="primary" size="large" @click="$emit('signIn')">Войти</v-btn>
            <div class="text-center mt-4"><v-btn variant="text" @click="$emit('update:isRegister', true)">Создать учётную запись</v-btn></div>
          </template>
          <template v-else>
            <div class="eyebrow">Учётная запись</div><h1 class="title">Регистрация</h1>
            <v-text-field v-model="registration.username" label="Логин" variant="outlined" />
            <v-text-field v-model="registration.email" label="Электронная почта (необязательно)" type="email" variant="outlined" />
            <v-text-field v-model="registration.password" label="Пароль" type="password" variant="outlined" />
            <v-btn block color="primary" size="large" @click="$emit('signUp')">Зарегистрироваться</v-btn>
            <div class="text-center mt-4"><v-btn variant="text" @click="$emit('update:isRegister', false)">Вернуться ко входу</v-btn></div>
          </template>
          <v-alert v-if="error" class="mt-4" type="error" variant="tonal">{{ error }}</v-alert>
          <v-alert v-if="notice" class="mt-4" type="success" variant="tonal">{{ notice }}</v-alert>
        </v-card>
      </div>`,
  };
})();

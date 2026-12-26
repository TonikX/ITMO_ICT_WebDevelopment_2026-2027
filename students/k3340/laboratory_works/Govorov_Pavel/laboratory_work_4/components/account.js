(function () {
  window.ZooComponents = window.ZooComponents || {};
  window.ZooComponents.AccountPage = {
    props: ["user"],
    emits: ["save"],
    template: `
      <div>
        <div class="mb-5"><div class="eyebrow">Учётная запись</div><h1 class="title">Личный кабинет</h1><div class="muted">{{ user?.username }}</div></div>
        <v-card class="panel pa-5" max-width="620"><v-text-field v-model="user.email" type="email" label="Электронная почта" variant="outlined" /><div class="section-title mb-3">Изменить пароль</div><v-text-field v-model="user.currentPassword" type="password" label="Текущий пароль" variant="outlined" /><v-text-field v-model="user.newPassword" type="password" label="Новый пароль" variant="outlined" /><v-btn color="primary" @click="$emit('save')">Сохранить данные</v-btn></v-card>
      </div>`,
  };
})();

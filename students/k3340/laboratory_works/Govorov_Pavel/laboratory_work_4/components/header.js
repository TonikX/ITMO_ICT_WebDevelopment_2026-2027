(function () {
  window.ZooComponents = window.ZooComponents || {};
  window.ZooComponents.AppHeader = {
    props: ["tab", "busy"],
    emits: ["navigate", "refresh", "signOut"],
    template: `
      <div>
        <v-toolbar class="topbar px-4" height="68" flat>
          <div class="brand"><span class="brand-mark"><v-icon icon="mdi-paw" /></span><span>Зоопарк</span></div>
          <v-spacer />
          <v-btn class="mr-1" prepend-icon="mdi-home-outline" variant="tonal" @click="$emit('navigate', 'overview')">На главную</v-btn>
          <v-btn class="d-none d-sm-flex" prepend-icon="mdi-refresh" variant="text" :loading="busy" @click="$emit('refresh')">Обновить</v-btn>
          <v-btn prepend-icon="mdi-logout" variant="text" @click="$emit('signOut')">Выйти</v-btn>
        </v-toolbar>
        <nav class="main-nav" aria-label="Разделы зоопарка">
          <button v-for="item in [{id:'overview',label:'Обзор'},{id:'animals',label:'Животные'},{id:'catalogs',label:'Справочники'},{id:'reports',label:'Отчёты'},{id:'account',label:'Личный кабинет'}]" :key="item.id" type="button" class="nav-link" :class="{ active: tab === item.id }" @click="$emit('navigate', item.id)">{{ item.label }}</button>
        </nav>
      </div>`,
  };
})();

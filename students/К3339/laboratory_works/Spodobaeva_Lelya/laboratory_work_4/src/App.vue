<script>
import { refreshProfile, session } from './api.js'
import { sections } from './router.js'

export default {
  data() {
    return { drawer: false, sections, session }
  },
  computed: {
    showWorkspace() {
      return !!this.session.token && !!this.$route.meta.requiresAuth
    },
    mobile() {
      return this.$vuetify.display.mobile
    },
  },
  watch: {
    '$route.name'() {
      this.drawer = false
    },
    'session.token': {
      immediate: true,
      handler(token) {
        if (token) refreshProfile()
        else if (this.$route.meta.requiresAuth) this.$router.replace({ name: 'login' })
      },
    },
  },
}
</script>

<template>
  <v-app>
    <template v-if="showWorkspace">
      <v-navigation-drawer
        :model-value="mobile ? drawer : true"
        :permanent="!mobile"
        :temporary="mobile"
        width="248"
        color="#17372e"
        aria-label="Боковое меню"
        @update:model-value="drawer = $event"
      >
        <router-link :to="{ name: 'home' }" class="sidebar-brand">
          <span class="brand-icon"><v-icon icon="mdi-bookshelf" size="21" aria-hidden="true" /></span>
          Библиотека
        </router-link>
        <v-list nav density="comfortable" class="sidebar-menu" aria-label="Разделы библиотеки">
          <v-list-item
            v-for="item in sections"
            :key="item.name"
            :to="{ name: item.name }"
            :title="item.title"
            :prepend-icon="item.icon"
            :active="$route.name === item.name"
            rounded="lg"
          />
        </v-list>
      </v-navigation-drawer>

      <v-app-bar flat height="68" class="topbar">
        <v-app-bar-nav-icon
          v-if="mobile"
          aria-label="Открыть меню"
          @click.stop="drawer = !drawer"
        />
        <div class="topbar-content">
          <span class="section-title">{{ $route.meta.title }}</span>
          <v-btn :to="{ name: 'account' }" variant="text" class="profile-button" aria-label="Личный кабинет">
            <v-avatar color="#e5eee9" size="34" class="profile-avatar">
              <v-icon icon="mdi-account-outline" size="20" aria-hidden="true" />
            </v-avatar>
            <span class="profile-name">{{ session.profile?.username || 'Профиль' }}</span>
          </v-btn>
        </div>
      </v-app-bar>
    </template>

    <v-main>
      <div v-if="showWorkspace" class="workspace">
        <router-view />
      </div>
      <div v-else class="auth-shell">
        <router-view />
      </div>
    </v-main>
  </v-app>
</template>

<style>
:root {
  --ink: #182b25;
  --muted: #55655e;
  --line: #e0e8e3;
  --forest: #17372e;
}
.v-application { color: var(--ink); }
.workspace { max-width: 1280px; margin-inline: auto; padding: 38px 42px; }
.topbar { border-bottom: 1px solid var(--line); }
.topbar-content {
  width: 100%; padding: 0 42px; display: flex; align-items: center; justify-content: space-between;
  min-width: 0; gap: 12px;
}
.section-title { font-weight: 650; }
.profile-button { text-transform: none; letter-spacing: 0; max-width: min(46vw, 260px); }
.profile-avatar { color: #285849; margin-inline-end: 8px; }
.profile-name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: min(28vw, 170px); }
.sidebar-brand, .auth-brand {
  display: flex; gap: 12px; align-items: center; font-weight: 750; text-decoration: none; font-size: 1.12rem;
}
.sidebar-brand { margin: 24px 16px 27px; color: #f5faf7; }
.brand-icon {
  display: inline-grid; place-items: center; border-radius: 9px; width: 36px; height: 36px;
  background: #31574b; color: #eef6f1; flex: none;
}
.sidebar-menu { padding: 0 10px; color: #dce8e1; }
.sidebar-menu .v-list-item { margin-bottom: 4px; }
.sidebar-menu .v-list-item--active { background: #2b5044; color: white; }
.sidebar-menu .v-list-item__prepend > .v-icon { opacity: 1; }
.sidebar-menu .v-list-item__prepend > .v-list-item__spacer { width: 12px; }
.page-title { color: var(--ink); font-size: clamp(1.7rem, 3.8vw, 2.35rem); font-weight: 740; line-height: 1.15; }
.panel.v-card { border: 1px solid var(--line); background: white; box-shadow: none; }
.auth-shell { min-height: 100dvh; display: grid; align-items: center; justify-items: center; padding: 30px 16px; }
.auth-content { width: min(100%, 440px); }
.auth-brand { color: var(--forest); margin-bottom: 18px; }
.auth-card .v-card-text { padding: 26px; }
.auth-link { color: #285849; font-weight: 640; }
.action { text-transform: none; letter-spacing: 0; }
@media (max-width: 700px) {
  .workspace { padding: 24px 16px; }
  .topbar-content { padding-inline: 8px 12px; }
  .section-title { font-size: .92rem; }
}
@media (max-width: 380px) {
  .profile-name { display: none; }
  .profile-avatar { margin-inline-end: 0; }
  .auth-card .v-card-text { padding: 18px; }
}
</style>

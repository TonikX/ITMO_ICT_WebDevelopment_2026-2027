<script setup>
import { ref, computed, onMounted, nextTick } from "vue";
import { useDisplay } from "vuetify";
import { pages } from "../config";
import { useRecords } from "../composables/useRecords";
import ProfileView from "./ProfileView.vue";
import Analytics from "../components/Analytics.vue";
import RecordsTable from "../components/RecordsTable.vue";
import RecordDialog from "../components/RecordDialog.vue";
import { useFeedback } from "../composables/useFeedback";

const user = defineModel("user", { required: true });
defineEmits(["logout"]);
const { run, error } = useFeedback();
const { mobile } = useDisplay();
const drawer = ref(!mobile.value);
const records = useRecords();
const editor = ref(null);
const access = computed(() => user.value?.role || user.value?.is_superuser);

const page = ref(access.value ? "appointments" : "profile");
const config = computed(() => pages[page.value]);
const revision = ref(0);
async function go(section) {
  if (mobile.value) drawer.value = false;
  await records.loadPage(section);
  page.value = section;
  revision.value++;
}
onMounted(() => run(() => records.loadPage(page.value)));
function edit(row) {
  run(() => editor.value.edit(row));
}
function openVisit(row) {
  run(async () => {
    await go("appointments");
    await nextTick();
    await editor.value.edit(row);
  });
}
</script>

<template>
  <v-navigation-drawer v-model="drawer" width="246" color="#123a40">
    <div class="brand">
      <v-icon>mdi-medical-bag</v-icon>
      Контур
    </div>
    <v-list density="compact" nav>
      <template v-for="(item, p) in pages" :key="p">
        <v-list-subheader v-if="access && item.group">{{ item.group }}</v-list-subheader>
        <v-list-item
          v-if="access && p !== 'profile'"
          :active="page === p"
          :prepend-icon="'mdi-' + item.icon"
          :title="item.title"
          @click="run(() => go(p))"
        />
      </template>
    </v-list>
    <template #append>
      <v-list nav>
        <v-list-item
          prepend-icon="mdi-account-circle-outline"
          :title="user.username"
          subtitle="Профиль"
          @click="run(() => go('profile'))"
        >
          <template #append>
            <v-btn
              icon="mdi-logout"
              title="Выйти"
              variant="text"
              @click.stop="$emit('logout')"
            />
          </template>
        </v-list-item>
      </v-list>
    </template>
  </v-navigation-drawer>
  <v-main>
    <main>
      <header>
        <v-btn v-if="mobile" icon="mdi-menu" @click="drawer = true" />
        <h2>{{ config.title }}</h2>
        <v-spacer />
        <template v-if="Object.keys(config.fields).length">
          <v-btn
            icon="mdi-refresh"
            title="Обновить"
            variant="text"
            @click="run(() => go(page))"
          />
          <v-btn color="primary" prepend-icon="mdi-plus" @click="edit()">
            {{ page === "appointments" ? "Новый приём" : "Добавить" }}
          </v-btn>
        </template>
      </header>

      <ProfileView v-if="page === 'profile'" v-model:user="user" />
      <Analytics
        v-else-if="page === 'analytics'"
        :doctors="records.choices('doctor')"
        @error="error = $event"
      />
      <RecordsTable v-else :key="revision" :page="page" :records="records" @edit="edit" />
    </main>
  </v-main>
  <RecordDialog ref="editor" :page="page" :records="records" @open-visit="openVisit" />
</template>

<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { request, all, session } from "./api";
import { availableEnds } from "./slots";
const route = useRoute(),
  router = useRouter(),
  path = route.path;
const loading = ref(false),
  error = ref(""),
  notice = ref(""),
  rows = ref([]),
  types = ref([]),
  tariffs = ref([]),
  hours = ref([]),
  item = ref(null),
  availability = ref(null),
  page = ref(1),
  next = ref(false),
  previous = ref(false),
  filter = ref(""),
  tab = ref("tables"),
  editing = ref(null),
  detail = ref(null),
  report = ref(null);
const form = reactive({}),
  password = reactive({}),
  dates = reactive({ date_from: "", date_to: "" }),
  date = ref(
    new Intl.DateTimeFormat("sv-SE", {
      timeZone: "Europe/Moscow",
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
    }).format(new Date()),
  ),
  start = ref(""),
  end = ref("");
const catalog = path === "/tables",
  tablePage = /^\/tables\/\d+$/.test(path),
  bookingPage = path.endsWith("/bookings"),
  adminCatalog = path === "/admin/catalog",
  tariffPage = path === "/admin/tariffs",
  openingPage = path === "/admin/opening-hours",
  reports = path === "/admin/reports",
  login = path === "/login",
  register = path === "/register",
  profile = path === "/profile";
const weekdays = [
  "",
  "Понедельник",
  "Вторник",
  "Среда",
  "Четверг",
  "Пятница",
  "Суббота",
  "Воскресенье",
];
const statusLabel = (status) =>
  ({ confirmed: "Подтверждена", cancelled: "Отменена" })[status] || status;
const money = (x) => `${Number(x || 0).toFixed(2)} ₽`;
const label = (list, id, key = "name") =>
  list.find((x) => x.id === id)?.[key] ?? `#${id}`;
const fmt = (x) =>
  new Date(x).toLocaleString("ru-RU", {
    timeZone: "Europe/Moscow",
    dateStyle: "short",
    timeStyle: "short",
  });
const duration = (b) =>
  Math.round((new Date(b.ends_at) - new Date(b.starts_at)) / 60000);
const options = computed(() =>
  (availability.value?.free_slots || [])
    .filter((x) => Date.parse(x.starts_at) > Date.now())
    .map((x) => ({
      title: `${fmt(x.starts_at)} — ${fmt(x.ends_at)}`,
      value: x.starts_at,
    })),
);
const ends = computed(() =>
  availableEnds(availability.value?.free_slots || [], start.value).map(
    (value) => ({ title: fmt(value), value }),
  ),
);
const estimate = computed(() =>
  money(
    (Number(
      tariffs.value.find((t) => t.id === item.value?.tariff)?.hourly_price || 0,
    ) *
      (new Date(end.value) - new Date(start.value))) /
      3600000,
  ),
);
async function run(fn) {
  if (loading.value) return;
  loading.value = true;
  notice.value = "";
  error.value = "";
  try {
    await fn();
  } catch (e) {
    if (e.status === 401 && !login)
      router.replace({
        path: "/login",
        query: { next: route.fullPath, expired: "1" },
      });
    error.value = e.message;
  } finally {
    loading.value = false;
  }
}
async function loadList() {
  const base = bookingPage
    ? "/api/bookings/"
    : catalog || (adminCatalog && tab.value === "tables")
      ? "/api/tables/"
      : adminCatalog
        ? "/api/billiard-types/"
        : "/api/tariffs/";
  const q = new URLSearchParams({ page: page.value });
  if (catalog && filter.value) q.set("billiard_type", filter.value);
  const data = await request(`${base}?${q}`);
  rows.value = data.results;
  next.value = !!data.next;
  previous.value = !!data.previous;
}
async function load() {
  await run(async () => {
    if (catalog || tablePage || adminCatalog || bookingPage) {
      [types.value, tariffs.value] = await Promise.all([
        all("/api/billiard-types/"),
        all("/api/tariffs/"),
      ]);
    }
    if (catalog || adminCatalog || tariffPage || bookingPage) await loadList();
    if (catalog || openingPage) hours.value = await all("/api/opening-hours/");
    if (tablePage) {
      item.value = await request(`/api/tables/${route.params.id}/`);
      await loadAvailability();
    }
    if (profile) Object.assign(form, await request("/auth/users/me/"));
  });
}
async function loadAvailability() {
  start.value = "";
  end.value = "";
  availability.value = null;
  availability.value = await request(
    `/api/tables/${route.params.id}/availability/?date=${date.value}`,
  );
}
async function submitAuth() {
  await run(async () => {
    if (register) {
      if (form.password !== form.confirm) throw Error("Пароли не совпадают");
      const { confirm, ...body } = form;
      await request("/auth/users/", { method: "POST", body });
      router.push({ path: "/login", query: { next: route.query.next } });
    } else {
      const data = await request("/auth/token/login/", {
        method: "POST",
        body: { username: form.username, password: form.password },
      });
      session.token = data.auth_token;
      try {
        session.user = await request("/auth/users/me/");
      } catch (e) {
        session.token = "";
        throw e;
      }
      router.push(
        typeof route.query.next === "string" &&
          route.query.next.startsWith("/") &&
          !route.query.next.startsWith("//")
          ? route.query.next
          : "/tables",
      );
    }
  });
}
async function book() {
  if (!session.user)
    return router.push({ path: "/login", query: { next: route.fullPath } });
  await run(async () => {
    try {
      const b = await request("/api/bookings/", {
        method: "POST",
        body: {
          table: Number(route.params.id),
          starts_at: start.value,
          ends_at: end.value,
        },
      });
      notice.value = `Бронь №${b.id} создана. Итог: ${money(b.total_price)}`;
      await loadAvailability();
    } catch (e) {
      if (e.status === 409) {
        await loadAvailability();
        throw Error("Время уже занято. Выберите новый интервал.");
      }
      throw e;
    }
  });
}
async function cancel(b) {
  if (!confirm(`Отменить бронь №${b.id}?`)) return;
  await run(async () => {
    await request(`/api/bookings/${b.id}/cancel/`, { method: "POST" });
    detail.value = null;
    await loadList();
  });
}
async function saveProfile() {
  await run(async () => {
    session.user = await request("/auth/users/me/", {
      method: "PATCH",
      body: {
        email: form.email,
        first_name: form.first_name,
        last_name: form.last_name,
      },
    });
    notice.value = "Профиль сохранён";
  });
}
async function changePassword() {
  await run(async () => {
    await request("/auth/users/set_password/", {
      method: "POST",
      body: password,
    });
    session.token = "";
    session.user = null;
    router.push({ path: "/login", query: { password_changed: "1" } });
  });
}
function edit(row) {
  editing.value = row?.id || null;
  for (const key of Object.keys(form)) delete form[key];
  Object.assign(
    form,
    row || (tab.value === "tables" ? { is_active: true } : {}),
  );
}
async function saveCatalog() {
  await run(async () => {
    const base = tab.value === "tables" ? "tables" : "billiard-types";
    const keys =
      tab.value === "tables"
        ? ["number", "billiard_type", "tariff", "description", "is_active"]
        : ["name", "description"];
    const body = Object.fromEntries(
      keys.filter((k) => form[k] !== undefined).map((k) => [k, form[k]]),
    );
    await request(`/api/${base}/${editing.value ? editing.value + "/" : ""}`, {
      method: editing.value ? "PATCH" : "POST",
      body,
    });
    if (tab.value === "types") types.value = await all("/api/billiard-types/");
    edit(null);
    await loadList();
  });
}
async function saveTariff() {
  await run(async () => {
    await request("/api/tariffs/", {
      method: "POST",
      body: {
        code: form.code,
        name: form.name,
        hourly_price: form.hourly_price,
      },
    });
    edit(null);
    await loadList();
  });
}
async function toggleTariff(row) {
  await run(async () => {
    await request(`/api/tariffs/${row.id}/`, {
      method: "PATCH",
      body: { is_active: !row.is_active },
    });
    await loadList();
  });
}
async function saveHours(row) {
  await run(async () => {
    await request(`/api/opening-hours/${row.weekday}/`, {
      method: "PATCH",
      body: {
        is_closed: row.is_closed,
        opens_at: row.is_closed ? null : row.opens_at,
        closes_at: row.is_closed ? null : row.closes_at,
      },
    });
    notice.value = "День сохранён";
  });
}
async function loadReport() {
  await run(async () => {
    const q = new URLSearchParams(dates);
    const [summary, tables, days, clients] = await Promise.all(
      ["summary", "tables", "days", "clients"].map((x) =>
        request(`/api/reports/${x}/?${q}`),
      ),
    );
    report.value = { summary, tables, days, clients };
  });
}
onMounted(() => {
  if (adminCatalog) edit(null);
  if (login) {
    if (route.query.expired) error.value = "Сессия истекла. Войдите снова.";
    if (route.query.password_changed)
      notice.value = "Пароль изменён. Войдите с новым паролем.";
    return;
  }
  load();
});
</script>
<template>
  <v-progress-linear v-if="loading" indeterminate />
  <v-alert v-if="error" type="error" class="mb-4">
    {{ error }}
    <v-btn variant="text" @click="load">Повторить загрузку</v-btn>
  </v-alert>
  <v-alert v-if="notice" type="success" class="mb-4">{{ notice }}</v-alert>
  <template v-if="catalog">
    <h1>Забронировать стол</h1>
    <v-select
      v-model="filter"
      label="Дисциплина"
      :items="types"
      item-title="name"
      item-value="id"
      clearable
      @update:model-value="
        page = 1;
        load();
      "
    />
    <v-expansion-panels>
      <v-expansion-panel title="Часы работы">
        <v-expansion-panel-text>
          <p v-for="h in hours" :key="h.weekday">
            {{ weekdays[h.weekday] }}:
            {{ h.is_closed ? "Выходной" : `${h.opens_at}–${h.closes_at}` }}
          </p>
        </v-expansion-panel-text>
      </v-expansion-panel>
    </v-expansion-panels>
    <v-row class="mt-3">
      <v-col v-for="t in rows" :key="t.id" cols="12" md="4">
        <v-card
          :title="`Стол №${t.number} · ${label(types, t.billiard_type)}`"
          :subtitle="`${money(tariffs.find((x) => x.id === t.tariff)?.hourly_price)} / час`"
        >
          <v-card-text>{{ t.description }}</v-card-text>
          <v-card-actions>
            <v-btn :to="`/tables/${t.id}`">Выбрать время</v-btn>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row>
  </template>
  <template v-if="tablePage && item">
    <v-btn to="/tables">К каталогу</v-btn>
    <h1>Стол №{{ item.number }} · {{ label(types, item.billiard_type) }}</h1>
    <p>
      {{ item.description }} ·
      {{ money(tariffs.find((x) => x.id === item.tariff)?.hourly_price) }}/час
    </p>
    <p>Время: Москва, UTC+3</p>
    <v-text-field
      v-model="date"
      type="date"
      label="Дата"
      @change="run(loadAvailability)"
    />
    <p v-if="!options.length">Свободных интервалов нет</p>
    <v-select
      v-model="start"
      label="Начало"
      :items="options"
      @update:model-value="end = ''"
    />
    <v-select v-model="end" label="Конец" :items="ends" />
    <p v-if="start && end">Предварительно: {{ estimate }}</p>
    <v-btn color="primary" :disabled="loading || !start || !end" @click="book">
      {{ session.user ? "Забронировать" : "Войти и забронировать" }}
    </v-btn>
  </template>
  <template v-if="login || register">
    <h1>{{ login ? "Вход" : "Регистрация" }}</h1>
    <v-form @submit.prevent="submitAuth">
      <v-text-field v-model="form.username" label="Имя пользователя" required />
      <template v-if="register">
        <v-text-field
          v-model="form.email"
          label="Email"
          type="email"
          required
        />
        <v-text-field v-model="form.first_name" label="Имя" />
        <v-text-field v-model="form.last_name" label="Фамилия" />
      </template>
      <v-text-field
        v-model="form.password"
        label="Пароль"
        type="password"
        required
      />
      <v-text-field
        v-if="register"
        v-model="form.confirm"
        label="Повторите пароль"
        type="password"
        required
      />
      <v-btn type="submit" :disabled="loading">
        {{ login ? "Войти" : "Зарегистрироваться" }}
      </v-btn>
    </v-form>
  </template>
  <template v-if="profile">
    <h1>Профиль</h1>
    <v-form @submit.prevent="saveProfile">
      <v-text-field v-model="form.username" label="Имя пользователя" readonly />
      <v-text-field v-model="form.email" label="Email" type="email" required />
      <v-text-field v-model="form.first_name" label="Имя" />
      <v-text-field v-model="form.last_name" label="Фамилия" />
      <v-btn type="submit" :disabled="loading">Сохранить</v-btn>
    </v-form>
    <h2 class="mt-6">Смена пароля</h2>
    <v-form @submit.prevent="changePassword">
      <v-text-field
        v-model="password.current_password"
        label="Текущий пароль"
        type="password"
        required
      />
      <v-text-field
        v-model="password.new_password"
        label="Новый пароль"
        type="password"
        required
      />
      <v-btn type="submit" :disabled="loading">Сменить пароль</v-btn>
    </v-form>
  </template>
  <template v-if="bookingPage">
    <h1>
      {{ session.user?.is_staff ? "Бронирования клуба" : "Мои бронирования" }}
    </h1>
    <p>Время: Москва, UTC+3</p>
    <v-card
      v-for="b in rows"
      :key="b.id"
      class="my-3"
      :title="`Бронь №${b.id} · стол #${b.table}`"
    >
      <v-card-text>
        {{ fmt(b.starts_at) }} — {{ fmt(b.ends_at) }} · {{ duration(b) }} мин ·
        {{ money(b.total_price) }} · {{ statusLabel(b.status) }}
        <span v-if="session.user?.is_staff">· Клиент #{{ b.user }}</span>
      </v-card-text>
      <v-card-actions>
        <v-btn
          @click="
            run(async () => (detail = await request(`/api/bookings/${b.id}/`)))
          "
        >
          Подробнее
        </v-btn>
        <v-btn
          v-if="
            b.status === 'confirmed' &&
            new Date(session.user?.is_staff ? b.ends_at : b.starts_at) >
              new Date()
          "
          :disabled="loading"
          @click="cancel(b)"
        >
          Отменить
        </v-btn>
      </v-card-actions>
    </v-card>
    <v-card v-if="detail" title="Подробности бронирования" class="my-4">
      <v-table>
        <tbody>
          <tr>
            <th>Номер брони</th>
            <td>{{ detail.id }}</td>
          </tr>
          <tr>
            <th>Стол</th>
            <td>#{{ detail.table }}</td>
          </tr>
          <tr v-if="session.user?.is_staff">
            <th>Клиент</th>
            <td>#{{ detail.user }}</td>
          </tr>
          <tr>
            <th>Начало</th>
            <td>{{ fmt(detail.starts_at) }}</td>
          </tr>
          <tr>
            <th>Окончание</th>
            <td>{{ fmt(detail.ends_at) }}</td>
          </tr>
          <tr>
            <th>Длительность</th>
            <td>{{ duration(detail) }} мин</td>
          </tr>
          <tr>
            <th>Тариф</th>
            <td>{{ label(tariffs, detail.tariff) }}</td>
          </tr>
          <tr>
            <th>Стоимость</th>
            <td>{{ money(detail.total_price) }}</td>
          </tr>
          <tr>
            <th>Статус</th>
            <td>{{ statusLabel(detail.status) }}</td>
          </tr>
          <tr>
            <th>Создана</th>
            <td>{{ fmt(detail.created_at) }}</td>
          </tr>
          <tr v-if="detail.cancelled_at">
            <th>Отменена</th>
            <td>{{ fmt(detail.cancelled_at) }}</td>
          </tr>
        </tbody>
      </v-table>
      <v-card-actions>
        <v-btn @click="detail = null">Закрыть</v-btn>
      </v-card-actions>
    </v-card>
  </template>
  <template v-if="adminCatalog">
    <h1>Столы и дисциплины</h1>
    <v-tabs
      v-model="tab"
      @update:model-value="
        page = 1;
        detail = null;
        edit(null);
        load();
      "
    >
      <v-tab value="tables">Столы</v-tab>
      <v-tab value="types">Дисциплины</v-tab>
    </v-tabs>
    <v-card v-for="r in rows" :key="r.id" class="my-2">
      <v-card-text>
        {{
          tab === "tables"
            ? `Стол №${r.number} · ${label(types, r.billiard_type)} · ${r.is_active ? "активен" : "отключён"}`
            : r.name
        }}
      </v-card-text>
      <v-card-actions>
        <v-btn @click="edit(r)">Редактировать</v-btn>
        <v-btn
          v-if="tab === 'tables'"
          @click="
            run(
              async () =>
                (detail = await request(`/api/tables/${r.id}/clients/`)),
            )
          "
        >
          История клиентов
        </v-btn>
      </v-card-actions>
    </v-card>
    <v-card
      v-if="detail"
      class="my-4"
      :title="`История клиентов стола №${detail.number}`"
    >
      <v-table v-if="detail.clients.length">
        <thead>
          <tr>
            <th>ID</th>
            <th>Имя пользователя</th>
            <th>Имя</th>
            <th>Фамилия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="client in detail.clients" :key="client.id">
            <td>{{ client.id }}</td>
            <td>{{ client.username }}</td>
            <td>{{ client.first_name || "—" }}</td>
            <td>{{ client.last_name || "—" }}</td>
          </tr>
        </tbody>
      </v-table>
      <v-card-text v-else>Клиентов пока нет</v-card-text>
      <v-card-actions>
        <v-btn @click="detail = null">Закрыть</v-btn>
      </v-card-actions>
    </v-card>
    <h2>{{ editing ? "Редактировать" : "Создать" }}</h2>
    <v-form @submit.prevent="saveCatalog">
      <template v-if="tab === 'tables'">
        <v-text-field
          v-model.number="form.number"
          type="number"
          label="Номер"
          required
        />
        <v-select
          v-model="form.billiard_type"
          :items="types"
          item-title="name"
          item-value="id"
          label="Дисциплина"
          required
        />
        <v-select
          v-model="form.tariff"
          :items="tariffs"
          item-title="name"
          item-value="id"
          label="Тариф"
          required
        />
        <v-switch v-model="form.is_active" label="Активен" />
      </template>
      <v-text-field v-else v-model="form.name" label="Название" required />
      <v-textarea v-model="form.description" label="Описание" />
      <v-btn type="submit" :disabled="loading">Сохранить</v-btn>
      <v-btn @click="edit(null)">Очистить</v-btn>
    </v-form>
  </template>
  <template v-if="tariffPage">
    <h1>Тарифы</h1>
    <v-card v-for="r in rows" :key="r.id" class="my-2">
      <v-card-text>
        {{ r.code }} · {{ r.name }} · {{ money(r.hourly_price) }} ·
        {{ r.is_active ? "активен" : "отключён" }}
      </v-card-text>
      <v-btn :disabled="loading" @click="toggleTariff(r)">
        {{ r.is_active ? "Отключить" : "Включить" }}
      </v-btn>
    </v-card>
    <h2>Новая версия тарифа</h2>
    <v-form @submit.prevent="saveTariff">
      <v-text-field v-model="form.code" label="Код" required />
      <v-text-field v-model="form.name" label="Название" required />
      <v-text-field
        v-model="form.hourly_price"
        label="Цена за час"
        type="number"
        step="0.01"
        required
      />
      <v-btn type="submit" :disabled="loading">Создать</v-btn>
    </v-form>
  </template>
  <template v-if="openingPage">
    <h1>Расписание</h1>
    <v-card
      v-for="h in hours"
      :key="h.weekday"
      class="my-3"
      :title="weekdays[h.weekday]"
    >
      <v-card-text>
        <v-switch v-model="h.is_closed" label="Выходной" />
        <v-text-field
          v-model="h.opens_at"
          type="time"
          label="Открытие"
          :disabled="h.is_closed"
        />
        <v-text-field
          v-model="h.closes_at"
          type="time"
          label="Закрытие"
          :disabled="h.is_closed"
        />
        <v-btn :disabled="loading" @click="saveHours(h)">Сохранить день</v-btn>
      </v-card-text>
    </v-card>
  </template>
  <template v-if="reports">
    <h1>Отчёты</h1>
    <p>
      Стоимость подтверждённых броней, включая будущие; не оплаченная выручка.
    </p>
    <v-form @submit.prevent="loadReport">
      <v-text-field v-model="dates.date_from" type="date" label="С" required />
      <v-text-field v-model="dates.date_to" type="date" label="По" required />
      <v-btn type="submit" :disabled="loading">Показать</v-btn>
    </v-form>
    <template v-if="report">
      <p>
        Брони: {{ report.summary.booking_count }} · Стоимость:
        {{ money(report.summary.booking_value) }} · Минуты:
        {{ report.summary.booked_minutes }} · Клиенты:
        {{ report.summary.client_count }} · Отменено:
        {{ report.summary.cancelled_count }}
      </p>
      <v-tabs v-model="tab">
        <v-tab value="tables">По столам</v-tab>
        <v-tab value="days">По дням</v-tab>
        <v-tab value="clients">По клиентам</v-tab>
      </v-tabs>
      <v-table>
        <thead>
          <tr>
            <th>Группа</th>
            <th>Брони</th>
            <th>Стоимость</th>
            <th>Минуты</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(r, i) in report[tab]" :key="i">
            <td>
              {{
                tab === "tables"
                  ? `Стол №${r.table__number}`
                  : tab === "days"
                    ? r.day.split("-").reverse().join(".")
                    : `${r.user__username} (ID ${r.user_id})`
              }}
            </td>
            <td>{{ r.booking_count }}</td>
            <td>{{ money(r.booking_value) }}</td>
            <td>{{ r.booked_minutes }}</td>
          </tr>
        </tbody>
      </v-table>
      <p v-if="!report[tab].length">Нет данных за период</p>
    </template>
  </template>
  <template v-if="catalog || bookingPage || adminCatalog || tariffPage">
    <p v-if="!loading && !rows.length">Нет данных</p>
    <div class="mt-4">
      <v-btn
        :disabled="!previous || loading"
        @click="
          page--;
          load();
        "
      >
        Назад
      </v-btn>
      Страница {{ page }}
      <v-btn
        :disabled="!next || loading"
        @click="
          page++;
          load();
        "
      >
        Далее
      </v-btn>
    </div>
  </template>
</template>

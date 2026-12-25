const { createApp, ref, reactive, computed, onMounted } = Vue;
const { createVuetify } = Vuetify;

const API = localStorage.getItem("zoo-api") || "http://127.0.0.1:8000";
const RESOURCES = {
  departments: { title: "Отделы", fields: [["name", "Название"]] },
  buildings: { title: "Здания", fields: [["department", "Отдел", "select", "departments"], ["name", "Название"], ["season", "Сезон", "choice", [["summer", "Летнее"], ["winter", "Зимнее"]]]] },
  cages: { title: "Вольеры", fields: [["department", "Отдел", "select", "departments"], ["building", "Здание", "select", "buildings", true], ["code", "Номер"], ["shared", "Коммунальный", "boolean"], ["isolated", "Изолированный", "boolean"], ["has_pool", "Бассейн", "boolean"], ["has_room", "Внутреннее помещение", "boolean"], ["equipment", "Оборудование"]] },
  habitats: { title: "Зоны обитания", fields: [["name", "Название"], ["continent", "Материк"], ["country", "Страна"], ["description", "Описание"]] },
  sellers: { title: "Организации-продавцы", fields: [["name", "Название"]] },
  "winter-places": { title: "Места зимовки", key: "code", fields: [["code", "Код"], ["country", "Страна"]] },
  "diet-types": { title: "Типы рационов", fields: [["name", "Название"]] },
  diets: { title: "Рационы", fields: [["type", "Тип", "select", "diet-types"], ["name", "Название"], ["version", "Версия", "number"], ["food", "Состав"]] },
  staff: { title: "Сотрудники", key: "staff_no", fields: [["staff_no", "Табельный номер", "number"], ["last_name", "Фамилия"], ["first_name", "Имя"], ["middle_name", "Отчество"], ["birth_date", "Дата рождения", "date"], ["job", "Должность", "choice", [["keeper", "Смотритель"], ["vet", "Ветеринар"]]], ["phone", "Телефон"], ["email", "Электронная почта"]] },
  zoos: { title: "Зоопарки", fields: [["name", "Название"], ["city", "Город"]] },
};
const LABELS = { mammal: "Млекопитающее", bird: "Птица", reptile: "Рептилия", other: "Другое", female: "Самка", male: "Самец", unknown: "Неизвестен", keeper: "Смотритель", vet: "Ветеринар", summer: "Летнее", winter: "Зимнее", incoming: "Входящая", outgoing: "Исходящая" };

createApp({
  setup() {
    const token = ref(localStorage.getItem("zoo-token") || "");
    const user = ref(null);
    const tab = ref("overview");
    const error = ref("");
    const notice = ref("");
    const busy = ref(false);
    const savingAnimal = ref(false);
    const login = reactive({ username: "", password: "" });
    const registration = reactive({ username: "", email: "", password: "" });
    const isRegister = ref(false);
    const animals = ref([]);
    const counts = ref([]);
    const catalogs = reactive(Object.fromEntries(Object.keys(RESOURCES).map((key) => [key, []])));
    const report = ref(null);
    const reportTitle = ref("");
    const neighborId = ref("");
    const animalDialog = ref(false);
    const detailsDialog = ref(false);
    const moveDialog = ref(false);
    const moveError = ref("");
    const savingMove = ref(false);
    const moveDateMin = ref(today());
    const selectedAnimal = ref(null);
    const editingAnimal = ref(false);
    const animalForm = reactive({ id: null, name: "", birth_date: "", sex: "unknown", kind: "mammal", habitat: null, department: null, temp_c: "", arrival_date: "", owned_since: null, seller: null, staff_ids: [], cage_stays: [], diet_history: [], winter_trips: [], hibernations: [], rentals: [] });
    const historyJson = reactive({ cage_stays: "[]", diet_history: "[]", winter_trips: "[]", hibernations: "[]", rentals: "[]" });
    const moveForm = reactive({ animal: null, currentCage: null, cage: null, start_date: "" });
    const resourceKey = ref("departments");
    const catalogDialog = ref(false);
    const editingCatalog = ref(false);
    const catalogForm = reactive({});
    const catalogId = ref(null);
    const newCageId = ref(null);
    const newDietId = ref(null);
    const quickResource = ref("cages");
    const quickAnimalId = ref(null);
    const extraPanel = ref(undefined);
    const keeperOptions = computed(() => catalogs.staff.filter((person) => person.job === "keeper"));

    const loggedIn = computed(() => Boolean(token.value));
    const totalAnimals = computed(() => counts.value.reduce((sum, item) => sum + Number(item.animal_count), 0));
    const currentResource = computed(() => RESOURCES[resourceKey.value]);
    function cageFreeOn(cageId, date, exceptAnimalId = null) {
      return !animals.value.some((animal) => animal.id !== exceptAnimalId && (animal.cage_stays || []).some((stay) =>
        Number(stay.cage) === Number(cageId) && (!stay.end_date || stay.end_date > date)));
    }
    const availableAnimalCages = computed(() => catalogs.cages.filter((cage) =>
      Number(cage.department) === Number(animalForm.department) && cageFreeOn(cage.id, animalForm.arrival_date, animalForm.id)));
    const availableMoveCages = computed(() => catalogs.cages.filter((cage) =>
      Number(cage.department) === Number(selectedAnimal.value?.department) && Number(cage.id) !== Number(moveForm.currentCage) && cageFreeOn(cage.id, moveForm.start_date, moveForm.animal)));
    const selectedKeeperCount = computed(() => animalForm.staff_ids.filter((id) => keeperOptions.value.some((keeper) => Number(keeper.staff_no) === Number(id))).length);
    const reportSections = computed(() => {
      if (Array.isArray(report.value)) return [{ title: reportTitle.value, rows: report.value }];
      if (report.value?.by_zoo_and_group) return [
        { title: "По зоопаркам и отделам", rows: report.value.by_zoo_and_group },
        { title: "Итого по зоопаркам", rows: report.value.by_zoo },
        { title: "Итого по отделам", rows: report.value.by_group },
      ];
      return [];
    });
    const reportLabels = { animal_id: "№ животного", name: "Животное", department_id: "ID отдела", department_name: "Отдел", cage_code: "Вольер", building_id: "ID здания", building_name: "Здание", zoo_id: "ID зоопарка", zoo_name: "Зоопарк", city: "Город", animal_count: "Животных", total_cost: "Сумма, ₽", animal_group: "Отдел животных", id: "ID", code: "Код" };
    const reportActions = [
      { title: "Животные по отделам", description: "Текущее число животных по каждому отделу.", path: "/api/departments/counts/" },
      { title: "Общие вольеры", description: "Животные, размещённые совместно.", path: "/api/animals/shared-cages/" },
      { title: "Пустые вольеры", description: "Вольеры без текущего размещения.", path: "/api/cages/empty/" },
      { title: "Входящая аренда", description: "Сводка по животным, полученным от зоопарков.", path: "/api/rentals/incoming-summary/" },
      { title: "Исходящая аренда", description: "Сводка по животным, переданным другим зоопаркам.", path: "/api/rentals/outgoing-report/" },
    ];

    function reportLabel(key) {
      if (reportTitle.value === "Животные по отделам" && key === "name") return "Отдел";
      if (reportTitle.value === "Животные по отделам" && key === "id") return "ID отдела";
      return reportLabels[key] || key;
    }
    function reportValue(key, value) { return key === "total_cost" ? new Intl.NumberFormat("ru-RU", { style: "currency", currency: "RUB", minimumFractionDigits: 2 }).format(Number(value || 0)) : value ?? "—"; }

    async function api(path, options = {}) {
      const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
      if (token.value) headers.Authorization = `Token ${token.value}`;
      const response = await fetch(API + path, { ...options, headers });
      const data = response.status === 204 ? null : await response.json().catch(() => null);
      if (!response.ok) {
        let detail = data?.detail || Object.entries(data || {}).map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(", ") : typeof value === "object" ? JSON.stringify(value) : value}`).join("; ");
        if (response.status === 401 && token.value) {
          token.value = ""; user.value = null; localStorage.removeItem("zoo-token");
          detail = "Сессия истекла. Войди снова.";
        } else if (detail.includes("needs at least two keepers")) {
          detail = "Нужно выбрать минимум двух сотрудников с должностью «Смотритель».";
        } else if (detail.includes("Запись конфликтует со связанными данными")) {
          detail = "В выбранном вольере уже есть размещение на эту дату. Обнови данные и выбери свободный вольер.";
        }
        const failure = new Error(detail || `Ошибка сервера ${response.status}`);
        failure.status = response.status;
        throw failure;
      }
      return data;
    }
    function clearMessages() { error.value = ""; notice.value = ""; }
    function goHome() { tab.value = "overview"; }
    function showError(reason) { error.value = reason?.message || String(reason); notice.value = ""; }
    function today() { const date = new Date(); return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`; }
    function staffName(person) { return [person.last_name, person.first_name, person.middle_name].filter(Boolean).join(" "); }
    function departmentName(id) { return catalogs.departments.find((item) => item.id === id)?.name || "—"; }
    function cageName(id) { const cage = catalogs.cages.find((item) => item.id === id); return cage ? `${cage.code} · ${departmentName(cage.department)}` : "—"; }
    function relatedName(resource, id) { const item = catalogs[resource]?.find((row) => row.id === id || row.code === id); return item?.name || item?.code || "—"; }
    function catalogValue(item, field) {
      const [key, , type] = field;
      if (type === "boolean") return item[key] ? "Да" : "Нет";
      if (type === "choice") return field[3].find((pair) => pair[0] === item[key])?.[1] || item[key];
      if (type === "select") return relatedName(field[3], item[key]);
      return item[key] ?? "—";
    }
    async function loadProfile() {
      try { user.value = await api("/auth/users/me/"); user.value.savedEmail = user.value.email || ""; return true; }
      catch (reason) { if (reason.status === 401) await signOut(); else showError(reason); return false; }
    }
    async function loadData() {
      busy.value = true;
      try {
        const keys = Object.keys(RESOURCES);
        const values = await Promise.all([api("/api/animals/"), api("/api/departments/counts/"), ...keys.map((key) => api(`/api/${key}/`))]);
        animals.value = values[0]; counts.value = values[1];
        keys.forEach((key, index) => { catalogs[key] = values[index + 2]; });
        clearMessages();
      } catch (reason) { showError(reason); }
      finally { busy.value = false; }
    }
    async function signIn() {
      try {
        const result = await api("/auth/token/login/", { method: "POST", body: JSON.stringify(login) });
        token.value = result.auth_token; localStorage.setItem("zoo-token", token.value);
        if (await loadProfile()) await loadData();
      } catch (reason) { showError(reason); }
    }
    async function signUp() {
      const data = { ...registration };
      if (!data.email) delete data.email;
      try {
        await api("/auth/users/", { method: "POST", body: JSON.stringify(data) });
        login.username = registration.username; login.password = ""; isRegister.value = false;
        notice.value = "Учётная запись создана. Войдите в систему.";
      } catch (reason) { showError(reason); }
    }
    async function saveAccount() {
      try {
        if (user.value.email !== user.value.savedEmail) {
          user.value = await api("/auth/users/me/", { method: "PATCH", body: JSON.stringify({ email: user.value.email }) });
          user.value.savedEmail = user.value.email || "";
        }
        if (user.value.newPassword) {
          await api("/auth/users/set_password/", { method: "POST", body: JSON.stringify({ current_password: user.value.currentPassword, new_password: user.value.newPassword }) });
          user.value.currentPassword = ""; user.value.newPassword = "";
        }
        notice.value = "Данные учётной записи сохранены.";
      } catch (reason) { showError(reason); }
    }
    async function signOut() {
      try { await api("/auth/token/logout/", { method: "POST" }); } catch (_) {}
      token.value = ""; user.value = null; localStorage.removeItem("zoo-token"); tab.value = "overview";
    }
    function syncHistory() { Object.keys(historyJson).forEach((key) => { historyJson[key] = JSON.stringify(animalForm[key], null, 2); }); }
    function openNewAnimal() {
      Object.assign(animalForm, { id: null, name: "", birth_date: "", sex: "unknown", kind: "mammal", habitat: null, department: null, temp_c: "", arrival_date: today(), owned_since: today(), seller: null, staff_ids: [], cage_stays: [{ cage: null, start_date: today(), end_date: null }], diet_history: [{ diet: null, start_date: today(), end_date: null }], winter_trips: [], hibernations: [], rentals: [] });
      newCageId.value = null; newDietId.value = null;
      extraPanel.value = undefined;
      editingAnimal.value = false; syncHistory(); animalDialog.value = true;
    }
    function closeAnimalDialog() { animalDialog.value = false; error.value = ""; }
    function openEditAnimal(animal, showExtras = false) {
      const copy = JSON.parse(JSON.stringify(animal));
      Object.assign(animalForm, { ...copy, staff_ids: (copy.staff || []).map((person) => person.staff_no), owned_since: copy.owned_since || null, seller: copy.seller || null });
      editingAnimal.value = true; extraPanel.value = showExtras ? 0 : undefined; syncHistory(); animalDialog.value = true;
    }
    function openAnimalExtrasFromHome() {
      const animal = animals.value.find((item) => Number(item.id) === Number(quickAnimalId.value));
      if (animal) openEditAnimal(animal, true);
    }
    function parseHistory(key) {
      try {
        const data = JSON.parse(historyJson[key] || "[]");
        if (!Array.isArray(data)) throw new Error();
        return data;
      } catch (_) { throw new Error(`Поле «${key}» должно содержать JSON-массив.`); }
    }
    async function saveAnimal() {
      if (savingAnimal.value) return;
      clearMessages();
      savingAnimal.value = true;
      try {
        if (!animalForm.name.trim()) throw new Error("Укажи кличку животного.");
        if (!animalForm.birth_date || !animalForm.department || !animalForm.habitat || !animalForm.arrival_date) throw new Error("Заполни дату рождения, отдел, зону обитания и дату поступления.");
        if (!editingAnimal.value && animalForm.arrival_date < today()) throw new Error("Дата поступления не может быть в прошлом.");
        if (animalForm.birth_date && animalForm.birth_date > animalForm.arrival_date) throw new Error("Дата рождения не может быть позже даты поступления.");
        const selectedKeepers = animalForm.staff_ids.filter((id) => keeperOptions.value.some((keeper) => Number(keeper.staff_no) === Number(id)));
        if (selectedKeepers.length < 2) throw new Error("Выбери минимум двух сотрудников с должностью «Смотритель».");
        const data = { ...animalForm };
        delete data.id; delete data.staff; delete data.currentPassword; delete data.newPassword;
        Object.keys(historyJson).forEach((key) => { data[key] = parseHistory(key); });
        if (!editingAnimal.value) {
          if (!newCageId.value) throw new Error("Выбери свободный вольер.");
          if (!newDietId.value) throw new Error("Выбери рацион.");
          if (!availableAnimalCages.value.some((cage) => Number(cage.id) === Number(newCageId.value))) throw new Error("Этот вольер занят на дату поступления. Выбери другой вольер или дату.");
          data.cage_stays = [{ cage: Number(newCageId.value), start_date: animalForm.arrival_date, end_date: null }];
          data.diet_history = [{ diet: Number(newDietId.value), start_date: animalForm.arrival_date, end_date: null }];
        }
        if (!data.temp_c) data.temp_c = null;
        if (!data.seller) data.seller = null;
        const path = editingAnimal.value ? `/api/animals/${animalForm.id}/` : "/api/animals/";
        await api(path, { method: editingAnimal.value ? "PATCH" : "POST", body: JSON.stringify(data) });
        animalDialog.value = false; notice.value = "Карточка животного сохранена."; await loadData();
      } catch (reason) { showError(reason); }
      finally { savingAnimal.value = false; }
    }
    async function removeAnimal(animal) {
      if (!window.confirm(`Удалить карточку «${animal.name}»?`)) return;
      try { await api(`/api/animals/${animal.id}/`, { method: "DELETE" }); notice.value = "Карточка удалена."; await loadData(); }
      catch (reason) { showError(reason); }
    }
    function openDetails(animal) { selectedAnimal.value = animal; detailsDialog.value = true; }
    function nextDate(date) {
      const [year, month, day] = date.split("-").map(Number);
      const next = new Date(year, month - 1, day + 1);
      return `${next.getFullYear()}-${String(next.getMonth() + 1).padStart(2, "0")}-${String(next.getDate()).padStart(2, "0")}`;
    }
    function openMove(animal) {
      const currentDate = today();
      const active = (animal.cage_stays || []).filter((stay) => stay.start_date <= currentDate && (!stay.end_date || stay.end_date > currentDate)).sort((a, b) => a.start_date.localeCompare(b.start_date)).at(-1);
      if (!active) { showError(new Error("У животного нет открытого периода размещения.")); return; }
      selectedAnimal.value = animal;
      moveDateMin.value = active.start_date >= currentDate ? nextDate(active.start_date) : currentDate;
      Object.assign(moveForm, { animal: animal.id, currentCage: active.cage, cage: null, start_date: moveDateMin.value });
      moveError.value = "";
      moveDialog.value = true;
    }
    async function saveMove() {
      if (savingMove.value) return;
      moveError.value = "";
      savingMove.value = true;
      try {
        if (!availableMoveCages.value.length) throw new Error("На выбранную дату нет свободного вольера. Выберите другую дату или добавьте вольер в справочник.");
        if (!moveForm.cage) throw new Error("Выберите новый вольер.");
        if (Number(moveForm.cage) === Number(moveForm.currentCage)) throw new Error("Выберите другой вольер.");
        if (moveForm.start_date < moveDateMin.value) throw new Error("Дата переселения должна быть позже начала текущего размещения.");
        if (!availableMoveCages.value.some((cage) => Number(cage.id) === Number(moveForm.cage))) throw new Error("Вольер занят на эту дату. Выбери другой вольер или дату.");
        const stays = JSON.parse(JSON.stringify(selectedAnimal.value.cage_stays));
        const current = stays.filter((stay) => !stay.end_date).sort((a, b) => a.start_date.localeCompare(b.start_date)).at(-1);
        if (!current || moveForm.start_date <= current.start_date) throw new Error("Дата переселения должна быть позже даты начала текущего размещения.");
        current.end_date = moveForm.start_date;
        stays.push({ cage: Number(moveForm.cage), start_date: moveForm.start_date, end_date: null });
        await api(`/api/animals/${moveForm.animal}/`, { method: "PATCH", body: JSON.stringify({ cage_stays: stays }) });
        moveDialog.value = false;
        moveError.value = "";
        notice.value = "Переселение добавлено в историю размещения.";
        await loadData();
      } catch (reason) {
        moveError.value = reason?.message || String(reason);
      } finally {
        savingMove.value = false;
      }
    }
    function openCatalog(resource, item = null) {
      resourceKey.value = resource; editingCatalog.value = Boolean(item);
      catalogId.value = item ? item[RESOURCES[resource].key || "id"] : null;
      Object.keys(catalogForm).forEach((key) => delete catalogForm[key]);
      RESOURCES[resource].fields.forEach(([key, , type]) => { catalogForm[key] = item?.[key] ?? (type === "boolean" ? false : ""); });
      if (item && RESOURCES[resource].key) catalogForm[RESOURCES[resource].key] = catalogId.value;
      catalogDialog.value = true;
    }
    function addQuickCatalog() { openCatalog(quickResource.value); }
    async function saveCatalog() {
      try {
        const resource = RESOURCES[resourceKey.value];
        const data = { ...catalogForm };
        resource.fields.forEach(([key, , type]) => { if (type === "number" && data[key] !== "") data[key] = Number(data[key]); if (data[key] === "") data[key] = null; });
        const id = catalogId.value;
        await api(`/api/${resourceKey.value}/${editingCatalog.value ? `${id}/` : ""}`, { method: editingCatalog.value ? "PATCH" : "POST", body: JSON.stringify(data) });
        catalogDialog.value = false; notice.value = "Запись справочника сохранена."; await loadData();
      } catch (reason) { showError(reason); }
    }
    async function removeCatalog(item) {
      const resource = RESOURCES[resourceKey.value];
      const id = item[resource.key || "id"];
      if (!window.confirm(`Удалить запись «${item.name || item.code || id}»?`)) return;
      try { await api(`/api/${resourceKey.value}/${id}/`, { method: "DELETE" }); notice.value = "Запись удалена."; await loadData(); }
      catch (reason) { showError(reason); }
    }
    async function runReport(title, path) {
      clearMessages();
      reportTitle.value = title; report.value = null;
      try { report.value = await api(path); }
      catch (reason) { showError(reason); }
    }
    async function runNeighbors() {
      if (!neighborId.value) { showError(new Error("Введите номер животного.")); return; }
      tab.value = "reports";
      await runReport("Соседи по зданию", `/api/animals/${neighborId.value}/building-neighbors/`);
    }
    function openReport(title, path) { tab.value = "reports"; runReport(title, path); }
    onMounted(async () => { if (token.value && await loadProfile()) await loadData(); });
    return { token, user, tab, error, notice, busy, savingAnimal, login, registration, isRegister, animals, counts, catalogs, report, reportTitle, reportSections, reportLabels, reportActions, quickAnimalId, extraPanel, neighborId, animalDialog, detailsDialog, moveDialog, moveError, savingMove, moveDateMin, selectedAnimal, editingAnimal, animalForm, historyJson, moveForm, resourceKey, quickResource, catalogDialog, editingCatalog, catalogForm, newCageId, newDietId, RESOURCES, LABELS, loggedIn, totalAnimals, currentResource, keeperOptions, selectedKeeperCount, availableAnimalCages, availableMoveCages, today, staffName, departmentName, cageName, relatedName, catalogValue, reportLabel, reportValue, signIn, signUp, saveAccount, signOut, loadData, goHome, openNewAnimal, closeAnimalDialog, openEditAnimal, openAnimalExtrasFromHome, saveAnimal, removeAnimal, openDetails, openMove, saveMove, openCatalog, addQuickCatalog, saveCatalog, removeCatalog, runReport, openReport, runNeighbors };
  },
  template: `
  <v-app>
    <div v-if="!loggedIn" class="auth-page">
      <v-card class="auth-card panel" elevation="0">
        <div class="brand mb-7"><span class="brand-mark"><v-icon icon="mdi-paw" /></span><span>Зоопарк <span class="muted">· вариант 19</span></span></div>
        <template v-if="!isRegister">
          <div class="eyebrow">Система учёта животных</div><h1 class="title">Вход в систему</h1><p class="muted mb-5">Используйте учётную запись сотрудника зоопарка.</p>
          <v-text-field v-model="login.username" label="Логин" variant="outlined" />
          <v-text-field v-model="login.password" label="Пароль" type="password" variant="outlined" @keyup.enter="signIn" />
          <v-btn block color="primary" size="large" @click="signIn">Войти</v-btn>
          <div class="text-center mt-4"><v-btn variant="text" @click="isRegister = true">Создать учётную запись</v-btn></div>
        </template>
        <template v-else>
          <div class="eyebrow">Учётная запись</div><h1 class="title">Регистрация</h1>
          <v-text-field v-model="registration.username" label="Логин" variant="outlined" />
          <v-text-field v-model="registration.email" label="Электронная почта (необязательно)" type="email" variant="outlined" />
          <v-text-field v-model="registration.password" label="Пароль" type="password" variant="outlined" />
          <v-btn block color="primary" size="large" @click="signUp">Зарегистрироваться</v-btn>
          <div class="text-center mt-4"><v-btn variant="text" @click="isRegister = false">Вернуться ко входу</v-btn></div>
        </template>
        <v-alert v-if="error" class="mt-4" type="error" variant="tonal">{{ error }}</v-alert>
        <v-alert v-if="notice" class="mt-4" type="success" variant="tonal">{{ notice }}</v-alert>
      </v-card>
    </div>
    <div v-else class="shell">
      <v-app-bar class="topbar px-4" height="68">
        <div class="brand"><span class="brand-mark"><v-icon icon="mdi-paw" /></span><span>Зоопарк</span></div>
        <v-spacer />
        <v-btn class="mr-1" prepend-icon="mdi-home-outline" variant="tonal" @click="goHome">На главную</v-btn>
        <v-btn class="d-none d-sm-flex" prepend-icon="mdi-refresh" variant="text" :loading="busy" @click="loadData">Обновить</v-btn>
        <v-btn prepend-icon="mdi-logout" variant="text" @click="signOut">Выйти</v-btn>
        </v-app-bar>
        <nav class="main-nav" aria-label="Разделы зоопарка">
          <button type="button" class="nav-link" :class="{ active: tab === 'overview' }" @click="tab = 'overview'">Обзор</button>
          <button type="button" class="nav-link" :class="{ active: tab === 'animals' }" @click="tab = 'animals'">Животные</button>
          <button type="button" class="nav-link" :class="{ active: tab === 'catalogs' }" @click="tab = 'catalogs'">Справочники</button>
          <button type="button" class="nav-link" :class="{ active: tab === 'reports' }" @click="tab = 'reports'">Отчёты</button>
          <button type="button" class="nav-link" :class="{ active: tab === 'account' }" @click="tab = 'account'">Личный кабинет</button>
        </nav>
        <v-main><main class="page">
        <v-alert v-if="error" class="mb-4" type="error" variant="tonal" closable @click:close="error = ''">{{ error }}</v-alert>
        <v-alert v-if="notice" class="mb-4" type="success" variant="tonal" closable @click:close="notice = ''">{{ notice }}</v-alert>
        <template v-if="tab === 'overview'">
          <div class="d-flex flex-wrap justify-space-between align-end ga-4 mb-6"><div><div class="eyebrow">Панель сотрудника</div><h1 class="title">Добрый день, {{ user?.username || 'сотрудник' }}</h1><div class="muted">Краткая сводка по отделам зоопарка</div></div><v-btn color="primary" prepend-icon="mdi-plus" @click="openNewAnimal">Добавить животное</v-btn></div>
          <v-row class="mb-4"><v-col cols="12" sm="6"><v-card class="panel stat pa-5"><div class="d-flex justify-space-between"><div><div class="muted">Животных сейчас в зоопарке</div><div class="stat-value">{{ totalAnimals }}</div></div><div class="stat-icon"><v-icon icon="mdi-paw" /></div></div></v-card></v-col><v-col cols="12" sm="6"><v-card class="panel stat pa-5"><div class="d-flex justify-space-between"><div><div class="muted">Отделов</div><div class="stat-value">{{ counts.length }}</div></div><div class="stat-icon"><v-icon icon="mdi-map-marker-radius-outline" /></div></div></v-card></v-col></v-row>
          <v-card class="panel pa-5 mb-4"><div class="section-title mb-1">Быстрые действия</div><div class="muted text-body-2 mb-4">Создавай записи и открывай разделы прямо отсюда.</div><div class="d-flex flex-wrap align-center ga-2"><v-btn variant="tonal" color="primary" prepend-icon="mdi-paw" @click="tab = 'animals'">Все животные</v-btn><v-btn variant="tonal" color="primary" prepend-icon="mdi-book-open-variant" @click="tab = 'catalogs'">Все справочники</v-btn><v-select v-model="quickResource" label="Что добавить в базу" :items="Object.entries(RESOURCES).map(([value, resource])=>({title:resource.title,value}))" density="compact" hide-details style="min-width:240px;max-width:320px" /><v-btn color="primary" prepend-icon="mdi-plus" @click="addQuickCatalog">Добавить запись</v-btn></div><div class="d-flex flex-wrap align-center ga-2 mt-4"><v-select v-model="quickAnimalId" label="Дополнительные данные животного" :items="animals.map(item=>({title:item.name+' · № '+item.id,value:item.id}))" density="compact" hide-details style="min-width:260px;max-width:360px" /><v-btn variant="tonal" color="primary" :disabled="!quickAnimalId" @click="openAnimalExtrasFromHome">Открыть зимовки, спячку и аренду</v-btn></div></v-card>
          <v-card class="panel pa-5 mb-4"><div class="d-flex flex-wrap justify-space-between align-center ga-3 mb-3"><div><div class="section-title">Запросы и отчёты</div><div class="muted text-body-2">Все запросы варианта 19 доступны здесь и в разделе «Отчёты».</div></div><v-btn variant="text" color="primary" @click="tab = 'reports'">Открыть все</v-btn></div><div class="d-flex flex-wrap ga-2"><v-btn size="small" variant="tonal" @click="openReport('Животные в общих вольерах','/api/animals/shared-cages/')">Общие вольеры</v-btn><v-btn size="small" variant="tonal" @click="openReport('Пустые вольеры','/api/cages/empty/')">Пустые вольеры</v-btn><v-btn size="small" variant="tonal" @click="openReport('Входящая аренда','/api/rentals/incoming-summary/')">Входящая аренда</v-btn><v-btn size="small" variant="tonal" @click="openReport('Исходящая аренда','/api/rentals/outgoing-report/')">Исходящая аренда</v-btn></div><div class="d-flex align-center flex-wrap ga-2 mt-3"><v-text-field v-model="neighborId" type="number" min="1" label="Номер животного для поиска соседей" density="compact" hide-details style="max-width:320px" /><v-btn size="small" variant="tonal" @click="runNeighbors">Соседи по зданию</v-btn></div></v-card>
          <v-card class="panel pa-5"><div class="d-flex flex-wrap justify-space-between align-center ga-3 mb-3"><div><div class="section-title">Количество животных по отделам</div><div class="muted text-body-2">Сводка с учётом текущего размещения</div></div><v-btn variant="tonal" color="primary" @click="tab = 'reports'">Все запросы</v-btn></div><v-table><thead><tr><th>Отдел</th><th class="text-right">Животных</th></tr></thead><tbody><tr v-for="item in counts" :key="item.id"><td>{{ item.name }}</td><td class="text-right font-weight-bold">{{ item.animal_count }}</td></tr><tr v-if="!counts.length"><td colspan="2" class="muted text-center py-6">Добавьте отделы, чтобы увидеть сводку.</td></tr></tbody></v-table></v-card>
        </template>
        <template v-else-if="tab === 'animals'">
          <div class="d-flex flex-wrap justify-space-between align-end ga-4 mb-5"><div><div class="eyebrow">Учёт и перемещения</div><h1 class="title">Животные</h1><div class="muted">Карточки, сотрудники и история переселений</div></div><v-btn color="primary" prepend-icon="mdi-plus" @click="openNewAnimal">Добавить животное</v-btn></div>
          <v-card class="panel pa-3"><div class="table-scroll"><v-table><thead><tr><th>Животное</th><th>Вид</th><th>Отдел</th><th>Сотрудники</th><th class="text-right">Действия</th></tr></thead><tbody><tr v-for="animal in animals" :key="animal.id"><td><button class="animal-link" @click="openDetails(animal)">{{ animal.name }}</button><div class="muted text-caption">№ {{ animal.id }} · {{ animal.birth_date }}</div></td><td>{{ LABELS[animal.kind] || animal.kind }}</td><td>{{ departmentName(animal.department) }}</td><td><div class="staff-names">{{ (animal.staff || []).map(staffName).join(', ') || '—' }}</div></td><td class="text-right"><v-btn size="small" variant="text" @click="openDetails(animal)">Карточка</v-btn><v-btn size="small" variant="text" @click="openMove(animal)">Переселить</v-btn><v-btn size="small" variant="text" @click="openEditAnimal(animal)">Изменить</v-btn><v-btn size="small" color="error" variant="text" @click="removeAnimal(animal)">Удалить</v-btn></td></tr><tr v-if="!animals.length"><td colspan="5" class="muted text-center py-8">Животных пока нет.</td></tr></tbody></v-table></div></v-card>
        </template>
        <template v-else-if="tab === 'catalogs'">
          <div class="mb-5"><div class="eyebrow">Справочная информация</div><h1 class="title">Справочники</h1></div>
          <v-card class="panel pa-5"><v-select v-model="resourceKey" :items="Object.entries(RESOURCES).map(([value, resource]) => ({ title: resource.title, value }))" label="Раздел" style="max-width: 440px" /><div class="d-flex justify-space-between align-center mb-3"><div class="section-title">{{ currentResource.title }}</div><v-btn color="primary" prepend-icon="mdi-plus" @click="openCatalog(resourceKey)">Добавить</v-btn></div><div class="table-scroll"><v-table><thead><tr><th v-for="field in currentResource.fields" :key="field[0]">{{ field[1] }}</th><th class="text-right">Действия</th></tr></thead><tbody><tr v-for="item in catalogs[resourceKey]" :key="item[currentResource.key || 'id']"><td v-for="field in currentResource.fields" :key="field[0]">{{ catalogValue(item, field) }}</td><td class="text-right"><v-btn size="small" variant="text" @click="openCatalog(resourceKey, item)">Изменить</v-btn><v-btn size="small" color="error" variant="text" @click="removeCatalog(item)">Удалить</v-btn></td></tr><tr v-if="!catalogs[resourceKey].length"><td :colspan="currentResource.fields.length + 1" class="muted text-center py-6">Записей пока нет.</td></tr></tbody></v-table></div></v-card>
        </template>
        <template v-else-if="tab === 'reports'">
          <div class="mb-5"><div class="eyebrow">Пять запросов варианта 19 и сводка</div><h1 class="title">Отчёты и запросы</h1><div class="muted">Выбери запрос. Результат появится ниже в виде таблицы.</div></div>
          <v-row><v-col v-for="item in reportActions" :key="item.path" cols="12" sm="6" lg="4"><v-card class="panel report-card pa-4 h-100"><div class="section-title">{{ item.title }}</div><div class="muted text-body-2 my-3">{{ item.description }}</div><v-btn color="primary" variant="tonal" @click="runReport(item.title,item.path)">Выполнить запрос</v-btn></v-card></v-col></v-row>
          <v-card class="panel pa-5 mt-3"><div class="section-title">Соседи по зданию</div><div class="muted text-body-2 mb-3">Укажи номер животного, чтобы найти соседей по текущему зданию.</div><div class="d-flex align-center flex-wrap ga-2"><v-text-field v-model="neighborId" type="number" min="1" label="Номер животного" density="compact" hide-details style="max-width:240px" /><v-btn color="primary" @click="runNeighbors">Найти соседей</v-btn></div></v-card>
          <v-card v-if="report !== null" class="panel pa-5 mt-5"><div class="d-flex flex-wrap justify-space-between align-center ga-3 mb-4"><div class="section-title">{{ reportTitle }}</div><v-chip size="small" color="primary" variant="tonal">Результат запроса</v-chip></div><v-alert v-if="Array.isArray(report) && !report.length" type="info" variant="tonal">По этому запросу сейчас нет записей.</v-alert><template v-for="section in reportSections" :key="section.title"><div v-if="reportSections.length > 1" class="section-title text-body-1 mt-4 mb-2">{{ section.title }}</div><div v-if="section.rows.length" class="table-scroll"><v-table density="comfortable"><thead><tr><th v-for="(value,key) in section.rows[0]" :key="key">{{ reportLabel(key) }}</th></tr></thead><tbody><tr v-for="(row,index) in section.rows" :key="index"><td v-for="(value,key) in row" :key="key">{{ reportValue(key,value) }}</td></tr></tbody></v-table></div><div v-else-if="!Array.isArray(report)" class="muted text-body-2">Нет данных.</div></template><v-alert v-if="report.total" class="mt-3" type="info" variant="tonal">Всего животных: {{ report.total.animal_count }} · сумма: {{ reportValue('total_cost',report.total.total_cost) }}</v-alert></v-card>
        </template>
        <template v-else-if="tab === 'account'"><div class="mb-5"><div class="eyebrow">Учётная запись</div><h1 class="title">Личный кабинет</h1><div class="muted">{{ user?.username }}</div></div><v-card class="panel pa-5" max-width="620"><v-text-field v-model="user.email" type="email" label="Электронная почта" variant="outlined" /><div class="section-title mb-3">Изменить пароль</div><v-text-field v-model="user.currentPassword" type="password" label="Текущий пароль" variant="outlined" /><v-text-field v-model="user.newPassword" type="password" label="Новый пароль" variant="outlined" /><v-btn color="primary" @click="saveAccount">Сохранить данные</v-btn></v-card></template>
      </main></v-main>
      <v-dialog v-model="animalDialog" max-width="920" scrollable><v-card rounded="xl"><v-card-title class="pa-6 pb-2"><div class="eyebrow">Животное</div><div class="section-title">{{ editingAnimal ? 'Изменить карточку' : 'Новая карточка' }}</div><div class="muted text-body-2">Заполни обязательные поля, вольер выбирается среди свободных на дату поступления.</div></v-card-title><v-card-text class="px-6"><v-row><v-col cols="12" sm="6"><v-text-field v-model="animalForm.name" label="Кличка *" variant="outlined" /></v-col><v-col cols="12" sm="6"><v-select v-model="animalForm.kind" label="Вид *" :items="[{title:'Млекопитающее',value:'mammal'},{title:'Птица',value:'bird'},{title:'Рептилия',value:'reptile'},{title:'Другое',value:'other'}]" variant="outlined" /></v-col><v-col cols="12" sm="6"><v-text-field v-model="animalForm.birth_date" type="date" label="Дата рождения *" variant="outlined" /></v-col><v-col cols="12" sm="6"><v-select v-model="animalForm.sex" label="Пол *" :items="[{title:'Самка',value:'female'},{title:'Самец',value:'male'},{title:'Неизвестен',value:'unknown'}]" variant="outlined" /></v-col><v-col cols="12" sm="6"><v-select v-model="animalForm.habitat" label="Зона обитания *" :items="catalogs.habitats.map(item=>({title:item.name+' · '+item.country,value:item.id}))" variant="outlined" /></v-col><v-col cols="12" sm="6"><v-select v-model="animalForm.department" label="Отдел *" :items="catalogs.departments.map(item=>({title:item.name,value:item.id}))" variant="outlined" /></v-col><v-col v-if="animalForm.kind === 'reptile'" cols="12" sm="6"><v-text-field v-model="animalForm.temp_c" type="number" step="0.1" label="Нормальная температура, °C" variant="outlined" /></v-col><v-col cols="12" sm="6"><v-text-field v-model="animalForm.arrival_date" type="date" label="Дата поступления *" variant="outlined" /></v-col><v-col cols="12" sm="6"><v-text-field v-model="animalForm.owned_since" type="date" label="В зоопарке с" variant="outlined" clearable /></v-col><v-col cols="12" sm="6"><v-select v-model="animalForm.seller" label="Организация-продавец" :items="catalogs.sellers.map(item=>({title:item.name,value:item.id}))" variant="outlined" clearable /></v-col><v-col cols="12"><v-select v-model="animalForm.staff_ids" label="Сотрудники (минимум два смотрителя)" :items="catalogs.staff.map(item=>({title:staffName(item)+' · '+LABELS[item.job],value:item.staff_no}))" multiple chips variant="outlined" /><div class="muted text-caption">Выбрано смотрителей: {{ selectedKeeperCount }} из 2 необходимых. Ветеринаров можно добавить отдельно.</div></v-col><v-col v-if="!editingAnimal" cols="12" sm="6"><v-select v-model="newCageId" label="Свободный вольер *" :items="availableAnimalCages.map(item=>({title:item.code,value:item.id}))" :disabled="!animalForm.department || !availableAnimalCages.length" variant="outlined" /></v-col><v-col v-if="!editingAnimal" cols="12" sm="6"><v-select v-model="newDietId" label="Рацион *" :items="catalogs.diets.map(item=>({title:item.name+' · версия '+item.version,value:item.id}))" variant="outlined" /></v-col></v-row>
        <v-alert v-if="!editingAnimal && animalForm.department && !availableAnimalCages.length" type="warning" variant="tonal" class="mb-3">В этом отделе нет свободного вольера на выбранную дату. Выбери другую дату или добавь вольер в разделе «Справочники».</v-alert>
        <template v-if="editingAnimal"><div class="section-title mt-3 mb-2">История размещения</div><div class="muted text-caption mb-2">Даты в формате ГГГГ-ММ-ДД. Для обычного переселения используй кнопку «Переселить» в карточке животного.</div><v-textarea v-model="historyJson.cage_stays" rows="3" variant="outlined" />
        <div class="section-title mt-3 mb-2">Рационы</div><div class="muted text-caption mb-2">Историю рационов можно изменить в формате JSON-массива.</div><v-textarea v-model="historyJson.diet_history" rows="3" variant="outlined" /></template>
        <v-expansion-panels v-model="extraPanel" class="mb-3"><v-expansion-panel title="Дополнительные данные"><v-expansion-panel-text><div class="muted text-caption mb-2">У птиц winter_trips содержит place, leave_date и return_date. У рептилий hibernations содержит start_date и end_date. rentals содержит zoo, direction, start_date, end_date и cost.</div><v-textarea v-model="historyJson.winter_trips" label="Зимовки птиц (JSON)" rows="2" variant="outlined" /><v-textarea v-model="historyJson.hibernations" label="Спячка рептилий (JSON)" rows="2" variant="outlined" /><v-textarea v-model="historyJson.rentals" label="Аренда (JSON)" rows="2" variant="outlined" /></v-expansion-panel-text></v-expansion-panel></v-expansion-panels>
      </v-card-text><v-card-actions class="pa-6 pt-0"><v-spacer /><v-btn variant="text" :disabled="savingAnimal" @click="closeAnimalDialog">Отмена</v-btn><v-btn color="primary" :loading="savingAnimal" :disabled="savingAnimal || (!editingAnimal && !availableAnimalCages.length)" @click="saveAnimal">{{ savingAnimal ? 'Сохраняю…' : 'Сохранить' }}</v-btn></v-card-actions></v-card></v-dialog>
      <v-dialog v-model="moveDialog" max-width="560"><v-card rounded="xl"><v-card-title class="pa-6"><div class="eyebrow">История размещения</div><div class="section-title">Переселение {{ selectedAnimal?.name }}</div></v-card-title><v-card-text class="px-6"><v-alert v-if="moveError" class="mb-3" type="error" variant="tonal">{{ moveError }}</v-alert><v-text-field :model-value="cageName(moveForm.currentCage)" label="Текущий вольер" readonly variant="outlined" /><v-text-field v-model="moveForm.start_date" type="date" label="Дата переселения" :min="moveDateMin" variant="outlined" @update:model-value="moveError = &quot;&quot;" /><v-select v-model="moveForm.cage" label="Свободный вольер на выбранную дату" :items="availableMoveCages.map(item=>({title:item.code,value:item.id}))" :disabled="!availableMoveCages.length" variant="outlined" @update:model-value="moveError = &quot;&quot;" /><v-alert v-if="!availableMoveCages.length" type="warning" variant="tonal">На эту дату нет свободных вольеров в отделе. Выбери другую дату или добавь вольер в справочниках.</v-alert></v-card-text><v-card-actions class="pa-6 pt-0"><v-spacer /><v-btn variant="text" :disabled="savingMove" @click="moveDialog = false">Отмена</v-btn><v-btn color="primary" :loading="savingMove" @click="saveMove">Оформить переселение</v-btn></v-card-actions></v-card></v-dialog>
      <v-dialog v-model="detailsDialog" max-width="720"><v-card v-if="selectedAnimal" rounded="xl"><v-card-title class="pa-6"><div class="eyebrow">Карточка животного № {{ selectedAnimal.id }}</div><div class="section-title">{{ selectedAnimal.name }}</div></v-card-title><v-card-text class="px-6"><v-row><v-col cols="6"><div class="muted">Вид</div>{{ LABELS[selectedAnimal.kind] }}</v-col><v-col cols="6"><div class="muted">Пол</div>{{ LABELS[selectedAnimal.sex] }}</v-col><v-col cols="6"><div class="muted">Дата рождения</div>{{ selectedAnimal.birth_date }}</v-col><v-col cols="6"><div class="muted">Отдел</div>{{ departmentName(selectedAnimal.department) }}</v-col><v-col cols="12"><div class="muted">Зона обитания</div>{{ relatedName('habitats', selectedAnimal.habitat) }}</v-col><v-col cols="12"><div class="muted">Закреплённые сотрудники</div><v-chip v-for="person in selectedAnimal.staff" :key="person.staff_no" class="mr-1 mt-1" size="small">{{ staffName(person) }} · {{ LABELS[person.job] }}</v-chip></v-col><v-col cols="12"><div class="muted mb-1">История размещения</div><div v-for="stay in selectedAnimal.cage_stays" :key="stay.start_date">{{ cageName(stay.cage) }} · {{ stay.start_date }} — {{ stay.end_date || 'по настоящее время' }}</div></v-col><v-col cols="12"><div class="muted mb-1">Рационы</div><div v-for="diet in selectedAnimal.diet_history" :key="diet.start_date">{{ relatedName('diets', diet.diet) }} · {{ diet.start_date }} — {{ diet.end_date || 'по настоящее время' }}</div></v-col></v-row></v-card-text><v-card-actions class="pa-6 pt-0"><v-spacer /><v-btn color="primary" @click="detailsDialog = false">Закрыть</v-btn></v-card-actions></v-card></v-dialog>
      <v-dialog v-model="catalogDialog" max-width="650"><v-card rounded="xl"><v-card-title class="pa-6"><div class="section-title">{{ editingCatalog ? 'Изменить' : 'Добавить' }} · {{ currentResource.title }}</div></v-card-title><v-card-text class="px-6"><template v-for="field in currentResource.fields" :key="field[0]"><v-select v-if="field[2] === 'select'" v-model="catalogForm[field[0]]" :label="field[1]" :items="(catalogs[field[3]] || []).map(item=>({title:item.name || item.code,value:item.id ?? item.code}))" variant="outlined" :clearable="field[4]" /><v-select v-else-if="field[2] === 'choice'" v-model="catalogForm[field[0]]" :label="field[1]" :items="field[3].map(pair=>({title:pair[1],value:pair[0]}))" variant="outlined" /><v-checkbox v-else-if="field[2] === 'boolean'" v-model="catalogForm[field[0]]" :label="field[1]" /><v-text-field v-else v-model="catalogForm[field[0]]" :label="field[1]" :type="field[2] === 'number' ? 'number' : field[2] === 'date' ? 'date' : 'text'" variant="outlined" :disabled="editingCatalog && field[0] === (currentResource.key || '')" /></template></v-card-text><v-card-actions class="pa-6 pt-0"><v-spacer /><v-btn variant="text" @click="catalogDialog = false">Отмена</v-btn><v-btn color="primary" @click="saveCatalog">Сохранить</v-btn></v-card-actions></v-card></v-dialog>
    </div>
  </v-app>`,
}).use(createVuetify({ icons: { defaultSet: "mdi" }, theme: { defaultTheme: "light", themes: { light: { colors: { primary: "#28664d", secondary: "#d7ed9f", background: "#f4f7f2", surface: "#ffffff" } } } } })).mount("#app");

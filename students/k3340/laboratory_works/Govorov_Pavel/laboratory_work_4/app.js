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
  components: window.ZooComponents,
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
        Number(stay.cage) === Number(cageId) && stay.start_date <= date && (!stay.end_date || stay.end_date > date)));
    }
    const availableAnimalCages = computed(() => catalogs.cages.filter((cage) =>
      Number(cage.department) === Number(animalForm.department) && cageFreeOn(cage.id, animalForm.arrival_date, animalForm.id)));
    const availableMoveCages = computed(() => catalogs.cages.filter((cage) =>
      Number(cage.department) === Number(selectedAnimal.value?.department) && Number(cage.id) !== Number(moveForm.currentCage) && cageFreeOn(cage.id, moveForm.start_date)));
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
        animalDialog.value = false; await loadData(); if (!error.value) notice.value = "Карточка животного сохранена.";
      } catch (reason) { showError(reason); }
      finally { savingAnimal.value = false; }
    }
    async function removeAnimal(animal) {
      if (!window.confirm(`Удалить карточку «${animal.name}»?`)) return;
      try { await api(`/api/animals/${animal.id}/`, { method: "DELETE" }); await loadData(); if (!error.value) notice.value = "Карточка удалена."; }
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
      const scheduled = (animal.cage_stays || []).filter((stay) => stay.start_date > currentDate).sort((a, b) => a.start_date.localeCompare(b.start_date))[0];
      if (scheduled) {
        showError(new Error(`Уже запланировано переселение в ${cageName(scheduled.cage)} с ${scheduled.start_date}.`));
        return;
      }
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
        await loadData();
        if (!error.value) notice.value = `Переселение запланировано с ${moveForm.start_date}. До этой даты текущий вольер — ${cageName(moveForm.currentCage)}.`;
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
        catalogDialog.value = false; await loadData(); if (!error.value) notice.value = "Запись справочника сохранена.";
      } catch (reason) { showError(reason); }
    }
    async function removeCatalog(item) {
      const resource = RESOURCES[resourceKey.value];
      const id = item[resource.key || "id"];
      if (!window.confirm(`Удалить запись «${item.name || item.code || id}»?`)) return;
      try { await api(`/api/${resourceKey.value}/${id}/`, { method: "DELETE" }); await loadData(); if (!error.value) notice.value = "Запись удалена."; }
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
      <auth-panel v-if="!loggedIn" :is-register="isRegister" :login="login" :registration="registration" :error="error" :notice="notice" @update:is-register="isRegister = $event" @sign-in="signIn" @sign-up="signUp" />
      <div v-else class="shell">
        <app-header :tab="tab" :busy="busy" @navigate="tab = $event" @refresh="loadData" @sign-out="signOut" />
        <v-main><main class="page">
          <v-alert v-if="error" class="mb-4" type="error" variant="tonal" closable @click:close="error = ''">{{ error }}</v-alert>
          <v-alert v-if="notice" class="mb-4" type="success" variant="tonal" closable @click:close="notice = ''">{{ notice }}</v-alert>
          <overview-page v-if="tab === 'overview'" :user="user" :total-animals="totalAnimals" :counts="counts" :resources="RESOURCES" :quick-resource="quickResource" :quick-animal-id="quickAnimalId" :animals="animals" :report-actions="reportActions" :neighbor-id="neighborId" @update:quick-resource="quickResource = $event" @update:quick-animal-id="quickAnimalId = $event" @update:neighbor-id="neighborId = $event" @add-animal="openNewAnimal" @navigate="tab = $event" @add-catalog="addQuickCatalog" @open-animal-extras="openAnimalExtrasFromHome" @open-report="openReport" @run-neighbors="runNeighbors" />
          <animals-page v-else-if="tab === 'animals'" :animals="animals" :labels="LABELS" :department-name="departmentName" :staff-name="staffName" @add-animal="openNewAnimal" @details="openDetails" @move="openMove" @edit="openEditAnimal" @remove="removeAnimal" />
          <catalogs-page v-else-if="tab === 'catalogs'" :resource-key="resourceKey" :resources="RESOURCES" :current-resource="currentResource" :catalogs="catalogs" :catalog-value="catalogValue" @update:resource-key="resourceKey = $event" @add="openCatalog(resourceKey)" @edit="openCatalog(resourceKey, $event)" @remove="removeCatalog" />
          <reports-page v-else-if="tab === 'reports'" :report-actions="reportActions" :report-title="reportTitle" :report="report" :report-sections="reportSections" :report-label="reportLabel" :report-value="reportValue" :neighbor-id="neighborId" @update:neighbor-id="neighborId = $event" @run-report="runReport($event.title, $event.path)" @run-neighbors="runNeighbors" />
          <account-page v-else :user="user" @save="saveAccount" />
        </main></v-main>
        <animal-dialog :open="animalDialog" :saving="savingAnimal" :editing="editingAnimal" :form="animalForm" :history="historyJson" :catalogs="catalogs" :labels="LABELS" :keeper-count="selectedKeeperCount" :available-cages="availableAnimalCages" :new-cage-id="newCageId" :new-diet-id="newDietId" :extra-panel="extraPanel" @update:open="animalDialog = $event" @update:new-cage-id="newCageId = $event" @update:new-diet-id="newDietId = $event" @update:extra-panel="extraPanel = $event" @save="saveAnimal" @close="closeAnimalDialog" />
        <move-dialog :open="moveDialog" :saving="savingMove" :error="moveError" :form="moveForm" :date-min="moveDateMin" :animal="selectedAnimal" :available-cages="availableMoveCages" :cage-name="cageName" @update:open="moveDialog = $event" @clear-error="moveError = ''" @save="saveMove" />
        <details-dialog :open="detailsDialog" :animal="selectedAnimal" :labels="LABELS" :department-name="departmentName" :related-name="relatedName" :staff-name="staffName" :cage-name="cageName" @update:open="detailsDialog = $event" />
        <catalog-dialog :open="catalogDialog" :editing="editingCatalog" :resource="currentResource" :form="catalogForm" :catalogs="catalogs" @update:open="catalogDialog = $event" @save="saveCatalog" />
      </div>
    </v-app>`,
}).use(createVuetify({ icons: { defaultSet: "mdi" }, theme: { defaultTheme: "light", themes: { light: { colors: { primary: "#28664d", secondary: "#d7ed9f", background: "#f4f7f2", surface: "#ffffff" } } } } })).mount("#app");

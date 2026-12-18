const list = document.querySelector("#warriors");
const search = document.querySelector("#search");
const count = document.querySelector("#count");
const status = document.querySelector("#status");
const error = document.querySelector("#error");
const reload = document.querySelector("#reload");

const form = document.querySelector("#warrior-form");
const fields = document.querySelector("#form-fields");
const nameInput = document.querySelector("#name");
const raceInput = document.querySelector("#race");
const levelInput = document.querySelector("#level");

const raceFilter = document.querySelector("#race-filter");
const sort = document.querySelector("#sort");

const races = {
  s: "student",
  d: "developer",
  t: "teamlead",
};

let warriors = [];
let nextId = 1;
let loading = false;

function renderWarriors() {
  const query = search.value.trim().toLocaleLowerCase("ru");
  const selectedRace = raceFilter.value;

  // Фильтрация по имени и расе
  const visible = warriors.filter((warrior) => {
    const matchesName = warrior.name.toLocaleLowerCase("ru").includes(query);

    const matchesRace = selectedRace === "" || warrior.race === selectedRace;

    return matchesName && matchesRace;
  });

  // Сортировка по имени
  if (sort.value === "asc") {
    visible.sort((a, b) => a.name.localeCompare(b.name, "ru"));
  } else if (sort.value === "desc") {
    visible.sort((a, b) => b.name.localeCompare(a.name, "ru"));
  }

  list.replaceChildren();

  // Пустой результат поиска
  if (visible.length === 0) {
    const item = document.createElement("li");
    item.textContent = "Ничего не найдено";
    list.append(item);
  }

  // Отображение списка
  for (const warrior of visible) {
    const item = document.createElement("li");

    item.textContent =
      `${warrior.name} — ${races[warrior.race]}, ` +
      `уровень: ${warrior.level} `;

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.textContent = "Удалить";
    deleteButton.disabled = loading;

    deleteButton.addEventListener("click", () => {
      deleteWarrior(warrior.id);
    });

    item.append(deleteButton);
    list.append(item);
  }

  count.textContent = `Показано: ${visible.length} из ${warriors.length}`;
}

// Удаление записи
function deleteWarrior(id) {
  if (loading) {
    return;
  }

  warriors = warriors.filter((warrior) => warrior.id !== id);

  status.textContent = "Воин удалён из локального списка";
  error.textContent = "";

  renderWarriors();
}

// Проверка структуры данных
function isWarrior(value) {
  return (
    value !== null &&
    typeof value === "object" &&
    Number.isSafeInteger(value.id) &&
    value.id > 0 &&
    typeof value.name === "string" &&
    value.name.trim().length > 0 &&
    value.name.length <= 120 &&
    ["s", "d", "t"].includes(value.race) &&
    Number.isSafeInteger(value.level) &&
    value.level >= 0
  );
}

// Загрузка исходного списка
async function loadWarriors() {
  loading = true;
  reload.disabled = true;
  fields.disabled = true;

  status.textContent = "Загрузка…";
  error.textContent = "";

  renderWarriors();

  try {
    const response = await fetch("./warriors.json", {
      cache: "no-store",
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();

    if (!Array.isArray(data) || !data.every(isWarrior)) {
      throw new Error("Ожидался массив воинов с полями id, name, race и level");
    }

    warriors = data;

    nextId =
      warriors.reduce((max, warrior) => Math.max(max, warrior.id), 0) + 1;

    status.textContent = "Исходный список загружен";
  } catch (cause) {
    status.textContent = "";
    error.textContent = `Не удалось загрузить список: ${cause.message}`;
  } finally {
    loading = false;
    reload.disabled = false;
    fields.disabled = false;

    renderWarriors();
  }
}

// Обработка событий
search.addEventListener("input", renderWarriors);
raceFilter.addEventListener("change", renderWarriors);
sort.addEventListener("change", renderWarriors);
reload.addEventListener("click", loadWarriors);

// Добавление персонажа
form.addEventListener("submit", (event) => {
  event.preventDefault();

  if (loading) {
    return;
  }

  const name = nameInput.value.trim();
  const race = raceInput.value;
  const rawLevel = levelInput.value.trim();
  const level = Number(rawLevel);

  if (!name || name.length > 120 || !["s", "d", "t"].includes(race)) {
    error.textContent = "Введите имя и выберите расу";
    return;
  }

  if (rawLevel === "" || !Number.isSafeInteger(level) || level < 0) {
    error.textContent = "Уровень должен быть целым неотрицательным числом";
    return;
  }

  warriors.push({
    id: nextId,
    name,
    race,
    level,
  });

  nextId += 1;

  form.reset();
  error.textContent = "";
  status.textContent = "Воин добавлен в локальный список";

  renderWarriors();
});

loadWarriors();
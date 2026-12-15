const list = document.querySelector("#rooms");
const search = document.querySelector("#search");
const count = document.querySelector("#count");
const status = document.querySelector("#status");
const error = document.querySelector("#error");
const reload = document.querySelector("#reload");

const form = document.querySelector("#room-form");
const fields = document.querySelector("#form-fields");
const numberInput = document.querySelector("#number");
const capacityInput = document.querySelector("#capacity");
const priceInput = document.querySelector("#price");

let rooms = [];
let nextId = 1;

// Отображение и поиск номеров
function renderRooms() {
  const query = search.value.trim().toLowerCase();

  const visible = rooms.filter((room) =>
    room.number.toLowerCase().includes(query),
  );

  list.replaceChildren();

  if (visible.length === 0) {
    const item = document.createElement("li");
    item.textContent = "Номера не найдены";
    list.append(item);
  }

  for (const room of visible) {
    const item = document.createElement("li");

    item.textContent =
      `Номер ${room.number} — ${room.capacity} чел., ` +
      `${room.price_per_day} руб./сутки`;

    list.append(item);
  }

  count.textContent = `Показано: ${visible.length} из ${rooms.length}`;
}

// Проверка структуры данных
function isRoom(value) {
  return (
    value !== null &&
    typeof value === "object" &&
    Number.isSafeInteger(value.id) &&
    value.id > 0 &&
    typeof value.number === "string" &&
    value.number.trim().length > 0 &&
    value.number.length <= 20 &&
    Number.isSafeInteger(value.capacity) &&
    value.capacity > 0 &&
    Number.isFinite(value.price_per_day) &&
    value.price_per_day > 0
  );
}

// Загрузка данных
async function loadRooms() {
  reload.disabled = true;
  fields.disabled = true;

  status.textContent = "Загрузка…";
  error.textContent = "";

  try {
    const response = await fetch("./rooms.json", {
      cache: "no-store",
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();

    if (!Array.isArray(data) || !data.every(isRoom)) {
      throw new Error("Некорректная структура данных");
    }

    rooms = data;

    nextId = rooms.reduce((max, room) => Math.max(max, room.id), 0) + 1;

    status.textContent = "Список номеров загружен";
  } catch (cause) {
    status.textContent = "";
    error.textContent = `Ошибка загрузки: ${cause.message}`;
  } finally {
    reload.disabled = false;
    fields.disabled = false;

    renderRooms();
  }
}

// Добавление номера
form.addEventListener("submit", (event) => {
  event.preventDefault();

  if (fields.disabled) {
    return;
  }

  const number = numberInput.value.trim();
  const capacity = Number(capacityInput.value);
  const price = Number(priceInput.value);

  if (
    !number ||
    number.length > 20 ||
    !Number.isSafeInteger(capacity) ||
    capacity < 1 ||
    !Number.isFinite(price) ||
    price <= 0
  ) {
    error.textContent = "Проверьте введённые данные";
    return;
  }

  if (rooms.some((room) => room.number === number)) {
    error.textContent = "Номер уже существует";
    return;
  }

  rooms.push({
    id: nextId,
    number,
    capacity,
    price_per_day: price,
  });

  nextId += 1;

  form.reset();
  error.textContent = "";
  status.textContent = "Номер добавлен в локальный список";

  renderRooms();
});

search.addEventListener("input", renderRooms);
reload.addEventListener("click", loadRooms);

loadRooms();

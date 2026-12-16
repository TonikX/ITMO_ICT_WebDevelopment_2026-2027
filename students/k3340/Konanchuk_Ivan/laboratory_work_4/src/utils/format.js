export function formatDims(obj) {
  if (!obj) return "";
  return `${obj.width_mm} × ${obj.depth_mm} × ${obj.height_mm} мм`;
}

export function formatMinutes(min) {
  const total = Math.max(0, Math.round(min || 0));
  const hours = Math.floor(total / 60);
  const rest = total % 60;
  if (hours === 0) return `${rest} мин`;
  if (rest === 0) return `${hours} ч`;
  return `${hours} ч ${rest} мин`;
}

export function elapsedMinutes(startedAt, nowMs = Date.now()) {
  if (!startedAt) return 0;
  const diff = nowMs - new Date(startedAt).getTime();
  return Math.max(0, Math.floor(diff / 60000));
}

export function formatRemaining(job, nowMs = Date.now()) {
  const elapsed = elapsedMinutes(job.started_at, nowMs);
  const left = job.estimated_duration_min - elapsed;
  if (left <= 0) return "Проверьте печать";
  return `Ещё ≈ ${formatMinutes(left)}`;
}

export function jobProgressPercent(job, nowMs = Date.now()) {
  if (!job || !job.estimated_duration_min) return 0;
  const elapsed = elapsedMinutes(job.started_at, nowMs);
  return Math.min(100, Math.round((elapsed / job.estimated_duration_min) * 100));
}

export function formatDateTime(iso) {
  if (!iso) return "-";
  const d = new Date(iso);
  return d.toLocaleString("ru-RU", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatDate(iso) {
  if (!iso) return "-";
  return new Date(iso).toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export function orderStatusLabel(status) {
  return {
    new: "Новый",
    in_progress: "В работе",
    completed: "Завершён",
  }[status] || status;
}

export function jobStatusLabel(status) {
  return {
    printing: "Печатается",
    completed: "Завершён",
    cancelled: "Отменён",
  }[status] || status;
}

export function fitsPrinter(partModel, printer) {
  if (!partModel || !printer) return false;
  return (
    partModel.width_mm <= printer.width_mm &&
    partModel.depth_mm <= printer.depth_mm &&
    partModel.height_mm <= printer.height_mm
  );
}

export function orderTotals(order) {
  const items = order?.items || [];
  const totalQty = items.reduce((sum, item) => sum + item.quantity, 0);
  const printedQty = items.reduce((sum, item) => sum + (item.printed_qty || 0), 0);
  const inProgressQty = items.reduce((sum, item) => sum + (item.in_progress_qty || 0), 0);
  const activeJobs = order?.active_jobs_count || 0;
  const canComplete =
    order?.status === "in_progress" &&
    activeJobs === 0 &&
    items.length > 0 &&
    items.every((item) => item.printed_qty === item.quantity);
  return { totalQty, printedQty, inProgressQty, activeJobs, canComplete };
}

const FIELD_LABELS = {
  username: "Логин",
  email: "Email",
  first_name: "Имя",
  last_name: "Фамилия",
  password: "Пароль",
  current_password: "Текущий пароль",
  new_password: "Новый пароль",
  phone: "Телефон",
  telegram: "Telegram",
  bio: "О себе",
  avatar_url: "Ссылка на аватар",
  name: "Название",
  file_format: "Формат файла",
  file_url: "Ссылка на файл",
  width_mm: "Ширина",
  depth_mm: "Глубина",
  height_mm: "Высота",
  layer_height_mm: "Толщина слоя",
  infill_percent: "Заполнение",
  max_speed_mm_s: "Скорость",
  printer_id: "Принтер",
  item_id: "Позиция",
  planned_qty: "План",
  printed_qty: "Годные детали",
  estimated_duration_min: "Время печати",
  start: "Начало периода",
  end: "Конец периода",
};

export function extractApiError(error, fallback = "Не удалось выполнить запрос") {
  const data = error?.response?.data;
  if (!data) return error?.message || fallback;
  if (typeof data === "string") return data;
  if (data.detail) return Array.isArray(data.detail) ? data.detail.join(" ") : String(data.detail);
  if (data.non_field_errors) return data.non_field_errors.join(" ");
  const messages = [];
  for (const [field, value] of Object.entries(data)) {
    const text = Array.isArray(value)
      ? value.map((item) => (typeof item === "object" ? JSON.stringify(item) : String(item))).join(" ")
      : String(value);
    const label = FIELD_LABELS[field];
    messages.push(field === "items" ? text : `${label || field}: ${text}`);
  }
  return messages.join(" ") || fallback;
}

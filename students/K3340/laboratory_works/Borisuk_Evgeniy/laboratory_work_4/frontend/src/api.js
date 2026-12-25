import { reactive } from "vue";
export const session = reactive({ token: "", user: null });
export async function request(url, options = {}) {
  const headers = { ...options.headers };
  if (session.token) headers.Authorization = `Token ${session.token}`;
  if (options.body !== undefined) headers["Content-Type"] = "application/json";
  let response;
  try {
    response = await fetch(url, {
      ...options,
      headers,
      body:
        options.body === undefined ? undefined : JSON.stringify(options.body),
    });
  } catch {
    throw new Error(
      "Нет связи с сервером. Если отправляли бронь, проверьте список броней перед повтором.",
    );
  }
  const data =
    response.status === 204 ? null : await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401) {
      session.token = "";
      session.user = null;
    }
    const error = new Error(describeError(data, response.status));
    error.status = response.status;
    throw error;
  }
  return data;
}
export async function all(url) {
  let page = url;
  const result = [];
  while (page) {
    const data = await request(page);
    result.push(...data.results);
    page = data.next
      ? new URL(data.next, location.origin).pathname +
        new URL(data.next, location.origin).search
      : null;
  }
  return result;
}

export function describeError(data, status) {
  const messages = {
    400: "Проверьте введённые данные.",
    401: "Требуется повторный вход.",
    403: "Нет доступа к этой операции.",
    404: "Запись не найдена.",
    409: "Данные изменились. Обновите страницу.",
  };
  const fields = {
    username: "Имя пользователя",
    email: "Почта",
    password: "Пароль",
    new_password: "Новый пароль",
    current_password: "Текущий пароль",
    non_field_errors: "Ошибка",
    detail: "Причина",
    starts_at: "Начало",
    ends_at: "Конец",
    number: "Номер",
    hourly_price: "Цена",
  };
  const details =
    data && typeof data === "object"
      ? Object.entries(data).map(
          ([field, value]) =>
            (fields[field] || field) +
            ": " +
            (Array.isArray(value) ? value.join(" ") : String(value)),
        )
      : [];
  return [messages[status] || "Ошибка сервера " + status, ...details].join(
    "\n",
  );
}

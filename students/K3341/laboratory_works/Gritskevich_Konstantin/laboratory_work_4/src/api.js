function errorMessage(error) {
  if (typeof error === "string") return error;
  return Object.values(error).map(errorMessage).join(" ");
}

export async function api(path, method = "GET", body) {
  const token = sessionStorage.token;
  const response = await fetch(
    (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000") + path,
    {
      method,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: "Token " + token } : {}),
      },
      body: JSON.stringify(body),
    },
  );
  if (response.status === 401 && token) {
    sessionStorage.removeItem("token");
    location.reload();
  }
  if (response.status === 204) return;
  if (!response.headers.get("content-type")?.includes("json"))
    throw Error("Сервер недоступен. Код " + response.status);
  const data = await response.json();
  if (!response.ok) throw Error(errorMessage(data));
  return data;
}

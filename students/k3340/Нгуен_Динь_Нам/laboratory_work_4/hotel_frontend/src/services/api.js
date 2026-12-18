import axios from "axios";
import { reactive } from "vue";

export const auth = reactive({
  token: sessionStorage.getItem("hotel_token") || "",
});

export function setToken(token) {
  auth.token = token;
  sessionStorage.setItem("hotel_token", token);
}

export function clearToken() {
  auth.token = "";
  sessionStorage.removeItem("hotel_token");
}

const api = axios.create({
  baseURL: "http://localhost:8001",
});

api.interceptors.request.use((config) => {
  if (auth.token) {
    config.headers.Authorization = `Token ${auth.token}`;
  }

  return config;
});

export default api;
import { api } from "./client";

export const authApi = {
  async register(payload) {
    const { data } = await api.post("/auth/users/", payload);
    return data;
  },
  async login(credentials) {
    const { data } = await api.post("/auth/token/login/", credentials);
    return data;
  },
  async logout() {
    await api.post("/auth/token/logout/");
  },
  async getMe() {
    const { data } = await api.get("/auth/users/me/");
    return data;
  },
  async updateMe(payload) {
    const { data } = await api.patch("/auth/users/me/", payload);
    return data;
  },
  async setPassword(payload) {
    await api.post("/auth/users/set_password/", payload);
  },
};

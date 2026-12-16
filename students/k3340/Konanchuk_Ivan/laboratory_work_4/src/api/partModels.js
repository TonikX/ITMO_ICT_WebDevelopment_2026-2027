import { api } from "./client";

export const partModelsApi = {
  async list() {
    const { data } = await api.get("/part-models/");
    return data;
  },
  async get(id) {
    const { data } = await api.get(`/part-models/${id}/`);
    return data;
  },
  async create(payload) {
    const { data } = await api.post("/part-models/", payload);
    return data;
  },
  async update(id, payload) {
    const { data } = await api.patch(`/part-models/${id}/`, payload);
    return data;
  },
  async remove(id) {
    await api.delete(`/part-models/${id}/`);
  },
};

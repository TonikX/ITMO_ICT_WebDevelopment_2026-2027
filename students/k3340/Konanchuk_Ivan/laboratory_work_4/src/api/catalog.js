import { api } from "./client";

export const catalogApi = {
  async listMaterials() {
    const { data } = await api.get("/materials/");
    return data;
  },
  async createMaterial(payload) {
    const { data } = await api.post("/materials/", payload);
    return data;
  },
  async updateMaterial(id, payload) {
    const { data } = await api.patch(`/materials/${id}/`, payload);
    return data;
  },
  async removeMaterial(id) {
    await api.delete(`/materials/${id}/`);
  },
  async listPrinters() {
    const { data } = await api.get("/printers/");
    return data;
  },
  async createPrinter(payload) {
    const { data } = await api.post("/printers/", payload);
    return data;
  },
  async updatePrinter(id, payload) {
    const { data } = await api.patch(`/printers/${id}/`, payload);
    return data;
  },
  async removePrinter(id) {
    await api.delete(`/printers/${id}/`);
  },
};

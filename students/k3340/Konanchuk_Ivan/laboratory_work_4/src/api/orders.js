import { api } from "./client";

export const ordersApi = {
  async list(params = {}) {
    const { data } = await api.get("/orders/", { params });
    return data;
  },
  async get(id) {
    const { data } = await api.get(`/orders/${id}/`);
    return data;
  },
  async create(items) {
    const { data } = await api.post("/orders/", { items });
    return data;
  },
  async update(id, items) {
    const { data } = await api.put(`/orders/${id}/`, { items });
    return data;
  },
  async remove(id) {
    await api.delete(`/orders/${id}/`);
  },
  async getItems(id) {
    const { data } = await api.get(`/orders/${id}/items/`);
    return data;
  },
  async getMaterials(id) {
    const { data } = await api.get(`/orders/${id}/materials/`);
    return data;
  },
  async take(id) {
    const { data } = await api.post(`/orders/${id}/take/`);
    return data;
  },
  async listJobs(id) {
    const { data } = await api.get(`/orders/${id}/jobs/`);
    return data;
  },
  async startJob(orderId, payload) {
    const { data } = await api.post(`/orders/${orderId}/jobs/`, payload);
    return data;
  },
  async finishJob(orderId, jobId, payload) {
    const { data } = await api.post(`/orders/${orderId}/jobs/${jobId}/finish/`, payload);
    return data;
  },
  async complete(id) {
    const { data } = await api.post(`/orders/${id}/complete/`);
    return data;
  },
};

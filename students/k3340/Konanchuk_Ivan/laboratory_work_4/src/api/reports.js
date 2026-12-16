import { api } from "./client";

export const reportsApi = {
  async getOrdersByStatus(start, end) {
    const { data } = await api.get("/reports/orders-by-status/", { params: { start, end } });
    return data;
  },
  async getOrdersByMaterial(start, end) {
    const { data } = await api.get("/reports/orders-by-material/", { params: { start, end } });
    return data;
  },
  async getPrintedItems(start, end) {
    const { data } = await api.get("/reports/printed-items/", { params: { start, end } });
    return data;
  },
  async getAvgCompletionTime(start, end) {
    const { data } = await api.get("/reports/avg-completion-time/", { params: { start, end } });
    return data;
  },
  async getAll(start, end) {
    const [byStatus, byMaterial, printedItems, avgCompletion] = await Promise.all([
      this.getOrdersByStatus(start, end),
      this.getOrdersByMaterial(start, end),
      this.getPrintedItems(start, end),
      this.getAvgCompletionTime(start, end),
    ]);
    return { byStatus, byMaterial, printedItems, avgCompletion };
  },
};

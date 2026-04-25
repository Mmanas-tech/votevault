import { api } from "./axios";

export const adminApi = {
  stats: () => api.get("/admin/stats"),
  fraudEvents: () => api.get("/admin/fraud-events"),
  electionsAudit: (electionId: string) => api.get(`/admin/elections/${electionId}/audit`)
};

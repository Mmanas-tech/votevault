import { api } from "./axios";

export const electionsApi = {
  list: () => api.get("/elections"),
  create: (payload: Record<string, unknown>) => api.post("/elections", payload)
};

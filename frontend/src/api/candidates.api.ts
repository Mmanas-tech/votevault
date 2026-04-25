import { api } from "./axios";

export const candidatesApi = {
  list: (election_id?: string) => api.get("/candidates", { params: { election_id } }),
  achievements: (candidateId: string) => api.get(`/candidates/${candidateId}/achievements`)
};

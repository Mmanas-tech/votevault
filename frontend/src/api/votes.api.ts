import { VoteSubmitPayload } from "../types/vote.types";
import { api } from "./axios";

export const votesApi = {
  submit: (payload: VoteSubmitPayload) => api.post("/votes/submit", payload),
  results: (electionId: string) => api.get(`/votes/results/${electionId}`)
};

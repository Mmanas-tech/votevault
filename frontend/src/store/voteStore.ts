import { create } from "zustand";

interface VoteState {
  selectedCandidateId: string | null;
  currentStep: "idle" | "otp_request" | "otp_verify" | "face_capture" | "confirm" | "success";
  txHash: string | null;
  setSelectedCandidate: (id: string | null) => void;
  setStep: (step: VoteState["currentStep"]) => void;
  setTxHash: (txHash: string | null) => void;
}

export const useVoteStore = create<VoteState>((set) => ({
  selectedCandidateId: null,
  currentStep: "idle",
  txHash: null,
  setSelectedCandidate: (id) => set({ selectedCandidateId: id }),
  setStep: (step) => set({ currentStep: step }),
  setTxHash: (txHash) => set({ txHash })
}));

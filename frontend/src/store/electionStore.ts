import { create } from "zustand";
import { Election } from "../types/election.types";

interface ElectionState {
  elections: Election[];
  activeElectionId: string | null;
  setElections: (elections: Election[]) => void;
  setActiveElectionId: (id: string) => void;
}

export const useElectionStore = create<ElectionState>((set) => ({
  elections: [],
  activeElectionId: null,
  setElections: (elections) => set({ elections }),
  setActiveElectionId: (id) => set({ activeElectionId: id })
}));

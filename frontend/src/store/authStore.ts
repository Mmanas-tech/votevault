import { create } from "zustand";
import { UserProfile } from "../types/user.types";

interface AuthState {
  accessToken: string | null;
  refreshToken: string | null;
  tempToken: string | null;
  biometricToken: string | null;
  user: UserProfile | null;
  setTokens: (access: string, refresh?: string) => void;
  setTempToken: (token: string | null) => void;
  setBiometricToken: (token: string | null) => void;
  setUser: (user: UserProfile | null) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  accessToken: localStorage.getItem("access_token"),
  refreshToken: localStorage.getItem("refresh_token"),
  tempToken: null,
  biometricToken: null,
  user: null,
  setTokens: (access, refresh) =>
    set(() => {
      localStorage.setItem("access_token", access);
      if (refresh) {
        localStorage.setItem("refresh_token", refresh);
      }
      return { accessToken: access, refreshToken: refresh ?? localStorage.getItem("refresh_token") };
    }),
  setTempToken: (token) => set({ tempToken: token }),
  setBiometricToken: (token) => set({ biometricToken: token }),
  setUser: (user) => set({ user }),
  logout: () =>
    set(() => {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      return { accessToken: null, refreshToken: null, tempToken: null, biometricToken: null, user: null };
    })
}));

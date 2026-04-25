import { api } from "./axios";

export const authApi = {
  register: (payload: Record<string, unknown>) => api.post("/auth/register", payload),
  login: (student_id: string, password: string) => api.post("/auth/login", { student_id, password }),
  sendOtp: () => api.post("/auth/otp/send"),
  verifyOtp: (otp_code: string) => api.post("/auth/otp/verify", { otp_code }),
  verifyFace: (image_base64: string) => api.post("/biometric/verify", { image_base64 }),
  logout: () => api.post("/auth/logout"),
  me: () => api.get("/auth/me"),
};

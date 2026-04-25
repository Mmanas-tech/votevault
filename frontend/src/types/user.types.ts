export interface UserProfile {
  id: string;
  student_id: string;
  email: string;
  full_name: string;
  department: string;
  year: number;
  role: "voter" | "candidate" | "admin";
  is_eligible: boolean;
  is_blocked: boolean;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
}

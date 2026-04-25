import { useForm } from "react-hook-form";
import { useNavigate, Link } from "react-router-dom";
import { useState } from "react";
import { authApi } from "../../api/auth.api";
import { useAuthStore } from "../../store/authStore";
import toast from "react-hot-toast";

interface FormData {
  student_id: string;
  password: string;
}

export default function Login() {
  const { register, handleSubmit, formState: { isSubmitting } } = useForm<FormData>();
  const { setTokens, setUser } = useAuthStore();
  const navigate = useNavigate();
  const [error, setError] = useState<string | null>(null);

  const onSubmit = async (values: FormData) => {
    setError(null);
    try {
      const res = await authApi.login(values.student_id, values.password);
      const { access_token, refresh_token, user_partial } = res.data;
      setTokens(access_token, refresh_token);
      setUser({
        id: user_partial.id,
        student_id: user_partial.student_id,
        full_name: user_partial.full_name,
        role: user_partial.role,
        email: "",
        department: "",
        year: 1,
        is_eligible: true,
        is_blocked: false,
      });

      toast.success(`Welcome back, ${user_partial.full_name}!`);
      // Send OTP immediately after login
      try {
        await authApi.sendOtp();
        navigate("/auth/otp");
      } catch {
        navigate("/auth/otp");
      }
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        "Login failed. Check your credentials and try again.";
      setError(msg);
    }
  };

  return (
    <main className="grid min-h-screen place-items-center px-4 pt-20">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="mb-8 text-center">
          <h1 className="font-display text-3xl font-bold tracking-widest">VOTEVAULT</h1>
          <p className="mt-2 text-sm text-textSecondary">Secure Campus Elections Platform</p>
        </div>

        <form
          onSubmit={handleSubmit(onSubmit)}
          className="rounded-2xl border border-white/10 bg-surface p-8 shadow-2xl"
        >
          <h2 className="mb-6 text-xl font-semibold">Sign In</h2>

          <div className="space-y-4">
            <div>
              <label className="mb-1.5 block text-sm text-textSecondary">Student ID</label>
              <input
                {...register("student_id", { required: true })}
                className="w-full rounded-lg border border-white/20 bg-bg px-4 py-3 text-sm text-textPrimary placeholder-textSecondary focus:border-[var(--accent)] focus:outline-none transition"
                placeholder="e.g. GFU-25-0001"
                autoComplete="username"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-sm text-textSecondary">Password</label>
              <input
                {...register("password", { required: true })}
                type="password"
                className="w-full rounded-lg border border-white/20 bg-bg px-4 py-3 text-sm text-textPrimary placeholder-textSecondary focus:border-[var(--accent)] focus:outline-none transition"
                placeholder="Your password"
                autoComplete="current-password"
              />
            </div>
          </div>

          {error && (
            <div className="mt-4 rounded-lg border border-red-500/30 bg-red-900/20 px-4 py-3 text-sm text-red-300">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={isSubmitting}
            className="mt-6 w-full rounded-xl bg-[var(--accent)] py-3 font-semibold transition hover:brightness-110 disabled:opacity-50"
          >
            {isSubmitting ? "Signing in…" : "Continue"}
          </button>

          <p className="mt-4 text-center text-sm text-textSecondary">
            Don&apos;t have an account?{" "}
            <Link to="/" className="text-[var(--accent)] hover:underline">
              Contact your institution admin
            </Link>
          </p>
        </form>
      </div>
    </main>
  );
}

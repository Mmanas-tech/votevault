import { Link, useNavigate } from "react-router-dom";
import { useAuthStore } from "../../store/authStore";
import { authApi } from "../../api/auth.api";
import toast from "react-hot-toast";

export function Navbar() {
  const { user, accessToken, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      await authApi.me(); // reuse axios instance; actual logout is below
      // The API call above refreshes the session check; now blacklist
    } catch {
      // ignore — we still logout locally
    }
    logout();
    toast.success("Logged out successfully");
    navigate("/");
  };

  return (
    <header className="fixed left-0 right-0 top-0 z-50 border-b border-white/10 bg-surface/60 backdrop-blur-xl">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        {/* Logo */}
        <Link
          to="/"
          className="font-display text-xl font-bold tracking-[0.15em] text-textPrimary transition hover:text-[var(--accent)]"
        >
          VOTEVAULT
        </Link>

        {/* Nav links */}
        <div className="hidden items-center gap-6 text-sm text-textSecondary md:flex">
          <Link to="/" className="transition hover:text-textPrimary">Home</Link>
          <Link to="/candidates" className="transition hover:text-textPrimary">Candidates</Link>
          <Link to="/vote" className="transition hover:text-textPrimary">Vote</Link>
          <Link to="/results" className="transition hover:text-textPrimary">Results</Link>
          {user?.role === "admin" && (
            <Link to="/admin" className="transition hover:text-[var(--accent)]">Admin</Link>
          )}
        </div>

        {/* Auth actions */}
        <div className="flex items-center gap-3">
          {accessToken ? (
            <>
              {user && (
                <span className="hidden text-sm text-textSecondary sm:inline">
                  {user.full_name}
                </span>
              )}
              <button
                onClick={handleLogout}
                className="rounded-full border border-white/20 px-4 py-2 text-sm transition hover:border-red-400/50 hover:text-red-300"
              >
                Logout
              </button>
            </>
          ) : (
            <Link
              to="/auth/login"
              className="rounded-full border border-white/20 px-4 py-2 text-sm transition hover:border-[var(--accent)]/60 hover:text-[var(--accent)]"
            >
              Login
            </Link>
          )}
        </div>
      </nav>
    </header>
  );
}

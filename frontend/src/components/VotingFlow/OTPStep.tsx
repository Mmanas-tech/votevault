import { useRef, useState } from "react";
import { OTPInput } from "../UI/OTPInput";
import { GlowButton } from "../UI/GlowButton";
import { useOTP } from "../../hooks/useOTP";

interface Props {
  onVerify: (otp: string) => Promise<void> | void;
}

export function OTPStep({ onVerify }: Props) {
  const { digits, value, isComplete, setDigit, clear } = useOTP(6);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [shake, setShake] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const handleVerify = async () => {
    if (!isComplete) return;
    setLoading(true);
    setError(null);
    try {
      await onVerify(value);
    } catch {
      setError("Incorrect OTP. Please try again.");
      clear();
      setShake(true);
      setTimeout(() => setShake(false), 500);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-surface p-6">
      <div className="mb-1 flex items-center gap-2">
        <span className="text-2xl">🔐</span>
        <h3 className="text-xl font-semibold">Enter Your OTP</h3>
      </div>
      <p className="mb-5 text-sm text-textSecondary">
        Enter the 6-digit code sent to your registered email address.
      </p>

      <div ref={containerRef} className={shake ? "shake" : ""}>
        <OTPInput value={digits} onChange={setDigit} />
      </div>

      {error && (
        <p className="mt-3 text-sm text-red-400">{error}</p>
      )}

      <GlowButton
        className="mt-5 w-full"
        onClick={handleVerify}
        disabled={!isComplete || loading}
      >
        {loading ? "Verifying…" : "Verify OTP"}
      </GlowButton>
    </div>
  );
}

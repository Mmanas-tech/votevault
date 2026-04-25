import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Candidate } from "../../types/candidate.types";
import { authApi } from "../../api/auth.api";
import { votesApi } from "../../api/votes.api";
import { OTPStep } from "./OTPStep";
import { FaceStep } from "./FaceStep";
import { ConfirmStep } from "./ConfirmStep";
import { SuccessStep } from "./SuccessStep";
import { useAuthStore } from "../../store/authStore";
import toast from "react-hot-toast";

type Step = "otp_request" | "otp_verify" | "face_capture" | "confirm" | "success";

interface Props {
  open: boolean;
  onClose: () => void;
  candidate: Candidate;
  electionId: string;
  electionTitle: string;
}

export function VotingModal({ open, onClose, candidate, electionId, electionTitle }: Props) {
  const [step, setStep] = useState<Step>("otp_request");
  const [txHash, setTxHash] = useState("");
  const [time, setTime] = useState("");
  const [sending, setSending] = useState(false);
  const { setTokens, setBiometricToken, biometricToken } = useAuthStore();

  const handleSendOtp = async () => {
    setSending(true);
    try {
      await authApi.sendOtp();
      setStep("otp_verify");
      toast.success("OTP sent to your registered email!");
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        "Failed to send OTP. Please try again.";
      toast.error(msg);
    } finally {
      setSending(false);
    }
  };

  const handleOtpVerify = async (otp: string) => {
    try {
      const res = await authApi.verifyOtp(otp);
      setTokens(res.data.access_token);
      setStep("face_capture");
    } catch {
      toast.error("Invalid OTP. Please try again.");
      throw new Error("Invalid OTP");
    }
  };

  const handleFaceVerify = async (imageBase64: string) => {
    const res = await authApi.verifyFace(imageBase64);
    setBiometricToken(res.data.biometric_token);
    setStep("confirm");
  };

  const handleSubmitVote = async () => {
    try {
      const res = await votesApi.submit({
        election_id: electionId,
        candidate_id: candidate._id,
        biometric_token: biometricToken ?? "",
      });
      setTxHash(res.data.tx_hash);
      setTime(res.data.timestamp);
      setStep("success");
      setTimeout(onClose, 5000);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        "Vote submission failed.";
      toast.error(msg);
    }
  };

  if (!open) return null;

  return (
    <AnimatePresence>
      <motion.div
        key="modal-backdrop"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-[120] grid place-items-center p-4 backdrop-blur-xl"
        style={{
          background: "rgba(0,0,0,0.75)",
          ["--accent" as string]: candidate.accent_color,
        }}
      >
        <motion.div
          key="modal-panel"
          initial={{ y: 40, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: 40, opacity: 0 }}
          transition={{ type: "spring", stiffness: 300, damping: 30 }}
          className="w-full max-w-xl"
        >
          {step === "otp_request" && (
            <div className="rounded-2xl border border-white/10 bg-surface p-6">
              <div className="mb-4 flex items-center gap-3">
                <span className="text-2xl">🛡️</span>
                <h3 className="text-xl font-semibold">Verify Your Identity</h3>
              </div>
              <p className="mb-5 text-sm text-textSecondary">
                We'll send a one-time passcode to your registered email address to confirm your identity before voting.
              </p>
              <div className="mb-4 rounded-xl border border-white/10 bg-elevated p-4">
                <p className="text-xs uppercase tracking-widest text-textSecondary">Voting for</p>
                <p className="mt-1 text-lg font-semibold">{candidate.full_name}</p>
                <p className="text-sm text-textSecondary">{candidate.position} · {electionTitle}</p>
              </div>
              <button
                disabled={sending}
                className="w-full rounded-xl bg-[var(--accent)] px-4 py-3 font-semibold transition hover:brightness-110 disabled:opacity-50"
                onClick={handleSendOtp}
              >
                {sending ? "Sending…" : "Send OTP to Registered Email"}
              </button>
            </div>
          )}

          {step === "otp_verify" && (
            <OTPStep onVerify={handleOtpVerify} />
          )}

          {step === "face_capture" && (
            <FaceStep onVerify={handleFaceVerify} />
          )}

          {step === "confirm" && (
            <ConfirmStep
              candidate={candidate}
              electionTitle={electionTitle}
              onSubmit={handleSubmitVote}
            />
          )}

          {step === "success" && (
            <SuccessStep
              txHash={txHash}
              election={electionTitle}
              candidate={candidate.full_name}
              timestamp={time}
            />
          )}

          {step !== "success" && (
            <button
              className="mt-4 w-full text-sm text-textSecondary transition hover:text-textPrimary"
              onClick={onClose}
            >
              Cancel
            </button>
          )}
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}

import Webcam from "react-webcam";
import { useRef, useState } from "react";
import { GlowButton } from "../UI/GlowButton";

interface Props {
  onVerify: (imageBase64: string) => Promise<void> | void;
}

export function FaceStep({ onVerify }: Props) {
  const webcamRef = useRef<Webcam | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleCapture = async () => {
    setError(null);
    const data = webcamRef.current?.getScreenshot();
    if (!data) {
      setError("Camera capture failed. Please allow camera access and retry.");
      return;
    }
    setLoading(true);
    try {
      // Strip the data URL prefix before sending
      await onVerify(data.replace(/^data:image\/\w+;base64,/, ""));
    } catch (err: unknown) {
      const msg =
        err instanceof Error
          ? err.message
          : (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
            "Verification failed. Please try again.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-surface p-6">
      <h3 className="mb-1 text-xl font-semibold">Face Verification</h3>
      <p className="mb-4 text-sm text-textSecondary">Look straight into the camera and stay still.</p>

      {/* Circular webcam frame */}
      <div className="relative mx-auto h-64 w-64 overflow-hidden rounded-full border-2 border-[var(--accent)]">
        <Webcam
          ref={webcamRef}
          screenshotFormat="image/jpeg"
          videoConstraints={{ facingMode: "user" }}
          className="h-full w-full object-cover"
        />
        {/* Scanning line */}
        <div className="scan-line" />
      </div>

      {/* Status */}
      {error ? (
        <p className="mt-3 text-center text-sm text-red-400">{error}</p>
      ) : loading ? (
        <p className="mt-3 text-center text-sm text-[var(--accent)]">Verifying…</p>
      ) : (
        <p className="mt-3 text-center text-sm text-textSecondary">Position your face in the circle above</p>
      )}

      <GlowButton className="mt-5 w-full" onClick={handleCapture} disabled={loading}>
        {loading ? "Verifying…" : "Capture & Verify"}
      </GlowButton>
    </div>
  );
}

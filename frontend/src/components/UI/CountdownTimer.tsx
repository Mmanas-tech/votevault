import { useCountdown } from "../../hooks/useCountdown";

export function CountdownTimer({ targetIso }: { targetIso: string }) {
  const { hours, minutes, seconds } = useCountdown(targetIso);
  return (
    <div className="font-mono text-sm text-textPrimary">
      {String(hours).padStart(2, "0")}:{String(minutes).padStart(2, "0")}:{String(seconds).padStart(2, "0")}
    </div>
  );
}

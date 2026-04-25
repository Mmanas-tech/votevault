import { Candidate } from "../../types/candidate.types";

interface Props {
  index: number;
  total: number;
  onPrev: () => void;
  onNext: () => void;
  candidates: Candidate[];
}

export function CandidateNav({ index, total, onPrev, onNext, candidates }: Props) {
  return (
    <aside className="flex h-full flex-col items-center justify-center gap-4">
      <button onClick={onPrev} className="text-sm text-textSecondary hover:text-textPrimary">▲ PREV</button>
      <div className="text-8xl font-bold text-[var(--accent)]/20">{String(index + 1).padStart(2, "0")}</div>
      <button onClick={onNext} className="text-sm text-textSecondary hover:text-textPrimary">▼ NEXT</button>
      <div className="mt-4 flex flex-col gap-2">
        {candidates.map((_, i) => (
          <span key={i} className={`h-2 w-2 rounded-full ${i === index ? "bg-[var(--accent)]" : "bg-white/20"}`} />
        ))}
      </div>
    </aside>
  );
}

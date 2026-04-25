import { CountdownTimer } from "../UI/CountdownTimer";
import { GlowButton } from "../UI/GlowButton";
import { Candidate } from "../../types/candidate.types";

interface Props {
  candidate: Candidate;
  electionEnd: string;
  onVote: () => void;
}

export function CandidateOverlay({ candidate, electionEnd, onVote }: Props) {
  return (
    <aside className="flex h-full flex-col justify-center gap-5 px-6">
      <p className="text-[11px] tracking-[0.3em] text-[var(--accent)]">RUNNING FOR</p>
      <h1 className="font-display text-5xl uppercase leading-none md:text-7xl">{candidate.full_name}</h1>
      <span className="w-fit rounded-full bg-[var(--accent)] px-4 py-1 text-xs font-semibold uppercase">{candidate.position}</span>
      <p className="max-w-[300px] text-textSecondary">{candidate.manifesto.slice(0, 180)}...</p>
      <div className="flex flex-col gap-3">
        <GlowButton variant="outline">VIEW PROFILE</GlowButton>
        <GlowButton onClick={onVote}>VOTE NOW</GlowButton>
      </div>
      <div className="pt-3">
        <p className="text-xs uppercase tracking-widest text-textSecondary">Election closes in</p>
        <CountdownTimer targetIso={electionEnd} />
      </div>
    </aside>
  );
}

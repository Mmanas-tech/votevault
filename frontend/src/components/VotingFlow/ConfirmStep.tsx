import { Candidate } from "../../types/candidate.types";
import { GlowButton } from "../UI/GlowButton";
import { useState } from "react";

interface Props {
  candidate: Candidate;
  electionTitle: string;
  onSubmit: () => void;
}

export function ConfirmStep({ candidate, electionTitle, onSubmit }: Props) {
  const [checked, setChecked] = useState(false);

  return (
    <div className="rounded-2xl border border-white/10 bg-surface p-6">
      <h3 className="text-xl font-semibold">Confirm Your Vote</h3>
      <div className="mt-4 flex items-center gap-4">
        <img src={candidate.photo_url} alt={candidate.full_name} className="h-16 w-16 rounded-full object-cover" />
        <div>
          <p>{candidate.full_name}</p>
          <p className="text-sm text-textSecondary">{candidate.position} • {electionTitle}</p>
        </div>
      </div>
      <label className="mt-4 flex gap-2 text-sm text-textSecondary">
        <input type="checkbox" checked={checked} onChange={(e) => setChecked(e.target.checked)} />
        I confirm this is my final vote. I understand this action is irreversible.
      </label>
      <p className="mt-3 text-xs text-amber-300">Your vote is anonymous and encrypted. No one can trace it to you.</p>
      <GlowButton className="mt-5 w-full" disabled={!checked} onClick={onSubmit}>SUBMIT MY VOTE</GlowButton>
    </div>
  );
}

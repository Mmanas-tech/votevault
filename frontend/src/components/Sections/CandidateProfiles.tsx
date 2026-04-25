import { Candidate } from "../../types/candidate.types";
import { GlowButton } from "../UI/GlowButton";

export function CandidateProfiles({ candidates, onVote }: { candidates: Candidate[]; onVote: (id: string) => void }) {
  return (
    <section className="mx-auto max-w-7xl px-6 py-16">
      <div className="mb-8 flex items-end justify-between">
        <h2 className="font-display text-3xl">Candidate Profiles</h2>
      </div>
      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {candidates.map((c) => (
          <article key={c._id} className="group overflow-hidden rounded-2xl border border-white/10 bg-surface transition hover:-translate-y-2 hover:border-[var(--accent)]/70">
            <img src={c.photo_url} alt={c.full_name} className="h-56 w-full object-cover" />
            <div className="h-1" style={{ background: c.accent_color }} />
            <div className="p-4">
              <h3 className="text-xl font-semibold">{c.full_name}</h3>
              <p className="text-sm text-textSecondary">{c.position}</p>
              <p className="mt-2 text-sm text-textSecondary">Manifesto strength: {c.manifesto_score.toFixed(1)} / 5.0</p>
              <div className="mt-3 flex flex-wrap gap-2">
                {c.manifesto.split(".").slice(0, 3).map((promise) => (
                  <span key={promise} className="rounded-full border border-white/20 px-2 py-1 text-xs text-textSecondary">{promise.trim()}</span>
                ))}
              </div>
              <div className="mt-4 flex gap-3">
                <GlowButton variant="outline" className="flex-1">View Full Profile</GlowButton>
                <GlowButton className="flex-1" onClick={() => onVote(c._id)}>Vote</GlowButton>
              </div>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

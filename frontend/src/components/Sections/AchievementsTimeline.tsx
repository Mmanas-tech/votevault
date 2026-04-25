import { Achievement } from "../../types/candidate.types";

export function AchievementsTimeline({ achievements }: { achievements: Achievement[] }) {
  return (
    <section className="mx-auto max-w-6xl px-6 py-16">
      <h2 className="mb-8 font-display text-3xl">Achievements Timeline</h2>
      <div className="relative grid gap-4 before:absolute before:left-4 before:top-0 before:h-full before:w-px before:bg-white/20 md:before:left-1/2">
        {achievements.map((a, i) => (
          <div key={`${a.year}-${a.title}`} className={`rounded-xl border border-white/10 bg-surface p-4 md:w-[48%] ${i % 2 === 0 ? "md:justify-self-start" : "md:justify-self-end"}`}>
            <p className="text-xs uppercase tracking-widest text-[var(--accent)]">{a.year}</p>
            <p className="mt-1 font-semibold">{a.title}</p>
            <p className="text-sm text-textSecondary">{a.institution}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

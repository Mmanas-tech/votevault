import { useState } from "react";
import { CandidateForm } from "../../components/Admin/CandidateForm";

export default function CandidateManager() {
  const [candidates, setCandidates] = useState<Array<{ full_name: string; position: string; manifesto: string }>>([]);

  return (
    <main className="mx-auto max-w-7xl px-6 py-24">
      <h1 className="mb-6 text-3xl font-semibold">Candidate Manager</h1>
      <CandidateForm onSubmit={(data) => setCandidates((prev) => [data, ...prev])} />
      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {candidates.map((c) => (
          <div key={`${c.full_name}-${c.position}`} className="rounded-xl border border-white/10 bg-surface p-4">
            <p className="font-semibold">{c.full_name}</p>
            <p className="text-sm text-textSecondary">{c.position}</p>
            <p className="mt-2 text-sm text-textSecondary">{c.manifesto}</p>
          </div>
        ))}
      </div>
    </main>
  );
}

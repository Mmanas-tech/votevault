import { useQuery } from "@tanstack/react-query";
import { electionsApi } from "../api/elections.api";
import { LiveStats } from "../components/Sections/LiveStats";
import { Election } from "../types/election.types";

export default function Results() {
  const { data: elections = [] } = useQuery<Election[]>({
    queryKey: ["elections"],
    queryFn: async () => (await electionsApi.list()).data,
  });

  // Find active or most recent election
  const election: Election | undefined =
    elections.find((e) => e.status === "active") ??
    elections.find((e) => e.status === "results_published") ??
    elections[0];

  return (
    <main className="min-h-screen pt-20">
      <div className="mx-auto max-w-7xl px-6 py-8">
        <h1 className="mb-2 font-display text-4xl font-bold">Election Results</h1>
        {election ? (
          <p className="mb-8 text-textSecondary">{election.title}</p>
        ) : (
          <p className="mb-8 text-textSecondary">No active elections found.</p>
        )}
      </div>
      <LiveStats
        electionId={election?._id ?? "election-2025"}
        electionEnd={election?.end_time}
      />
    </main>
  );
}

import { useQuery } from "@tanstack/react-query";
import { adminApi } from "../../api/admin.api";
import { StatCard } from "../../components/UI/StatCard";

export default function AdminDashboard() {
  const { data } = useQuery({ queryKey: ["admin-stats"], queryFn: async () => (await adminApi.stats()).data });
  return (
    <main className="mx-auto max-w-7xl px-6 py-24">
      <h1 className="mb-6 text-3xl font-semibold">Admin Dashboard</h1>
      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Voters" value={data?.voters ?? 0} />
        <StatCard label="Votes" value={data?.votes ?? 0} />
        <StatCard label="Elections" value={data?.elections ?? 0} />
      </div>
    </main>
  );
}

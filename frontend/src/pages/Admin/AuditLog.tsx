import { useQuery } from "@tanstack/react-query";
import { adminApi } from "../../api/admin.api";
import { FraudAlerts } from "../../components/Admin/FraudAlerts";

export default function AuditLog() {
  const { data } = useQuery({ queryKey: ["fraud-events"], queryFn: async () => (await adminApi.fraudEvents()).data });

  return (
    <main className="mx-auto max-w-7xl px-6 py-24">
      <h1 className="mb-6 text-3xl font-semibold">Audit Log</h1>
      <FraudAlerts events={data ?? []} />
    </main>
  );
}

import { useState } from "react";
import { ElectionForm } from "../../components/Admin/ElectionForm";

export default function ElectionManager() {
  const [items, setItems] = useState<Array<{ title: string; description: string }>>([]);

  return (
    <main className="mx-auto max-w-7xl px-6 py-24">
      <h1 className="mb-6 text-3xl font-semibold">Election Manager</h1>
      <ElectionForm onSubmit={(data) => setItems((prev) => [data, ...prev])} />
      <div className="mt-6 space-y-3">
        {items.map((item) => (
          <div key={item.title} className="rounded-xl border border-white/10 bg-surface p-4">
            <p className="font-semibold">{item.title}</p>
            <p className="text-sm text-textSecondary">{item.description}</p>
          </div>
        ))}
      </div>
    </main>
  );
}

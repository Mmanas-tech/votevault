export function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-surface p-4">
      <p className="text-xs uppercase tracking-[0.15em] text-textSecondary">{label}</p>
      <p className="mt-2 text-2xl font-semibold text-textPrimary">{value}</p>
    </div>
  );
}

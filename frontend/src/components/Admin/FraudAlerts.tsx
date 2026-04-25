interface FraudEvent {
  _id: string;
  severity: "low" | "medium" | "high" | "critical";
  event_type: string;
  action_taken: string;
}

export function FraudAlerts({ events }: { events: FraudEvent[] }) {
  return (
    <div className="space-y-2">
      {events.map((e) => (
        <div key={e._id} className="rounded-xl border border-red-500/40 bg-red-950/30 p-3">
          <p className="text-sm font-semibold uppercase text-red-300">{e.severity} • {e.event_type}</p>
          <p className="text-xs text-red-100/80">Action: {e.action_taken}</p>
        </div>
      ))}
    </div>
  );
}

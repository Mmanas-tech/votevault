import { useEffect, useState } from "react";
import { Bar, BarChart, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useSocket } from "../../hooks/useSocket";
import { StatCard } from "../UI/StatCard";
import { useCountdown } from "../../hooks/useCountdown";
import { votesApi } from "../../api/votes.api";

interface CandidatePct {
  id: string;
  name: string;
  percentage: number;
}

const COLORS = ["#6C63FF", "#00D4AA", "#FF6B35", "#E040FB", "#29B6F6"];

interface Props {
  electionId: string;
  electionEnd?: string;
}

export function LiveStats({ electionId, electionEnd }: Props) {
  const [data, setData] = useState<CandidatePct[]>([]);
  const [turnout, setTurnout] = useState(0);
  const [totalVotes, setTotalVotes] = useState(0);
  const [totalRegistered] = useState(1000);
  const { socketRef, isConnected } = useSocket(electionId);
  const countdown = useCountdown(electionEnd ?? new Date(Date.now() + 3_600_000).toISOString());

  // Poll initial results on mount
  useEffect(() => {
    votesApi
      .results(electionId)
      .then((res) => {
        const d = res.data;
        if (d.candidates) setData(d.candidates);
      })
      .catch(() => {
        // Backend not available yet — keep empty state
      });
  }, [electionId]);

  // Real-time updates from socket
  useEffect(() => {
    const socket = socketRef.current;
    if (!socket) return;

    const handler = (payload: {
      turnout_pct: number;
      total_votes: number;
      candidates_pct: CandidatePct[];
    }) => {
      setTurnout(payload.turnout_pct);
      setTotalVotes(payload.total_votes);
      setData(payload.candidates_pct);
    };

    socket.on("vote_update", handler);
    return () => {
      socket.off("vote_update", handler);
    };
  }, [socketRef, isConnected]);

  const timeRemaining = countdown.isDone
    ? "Closed"
    : `${String(countdown.hours).padStart(2, "0")}:${String(countdown.minutes).padStart(2, "0")}:${String(countdown.seconds).padStart(2, "0")}`;

  return (
    <section className="mx-auto max-w-7xl px-6 py-16">
      {/* Header */}
      <div className="mb-8 flex items-center gap-4">
        <h2 className="font-display text-3xl font-bold text-textPrimary">Live Election Dashboard</h2>
        <span className="flex items-center gap-2 rounded-full bg-red-500/20 px-3 py-1 text-xs font-semibold text-red-400">
          <span className="h-2 w-2 animate-pulse rounded-full bg-red-500" />
          LIVE
        </span>
      </div>

      {/* Stats row */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Total Registered Voters" value={totalRegistered.toLocaleString()} />
        <StatCard label="Votes Cast" value={totalVotes.toLocaleString()} />
        <StatCard label="Turnout %" value={`${turnout.toFixed(1)}%`} />
        <StatCard label="Time Remaining" value={timeRemaining} />
      </div>

      {/* Charts */}
      {data.length > 0 ? (
        <div className="mt-8 grid gap-6 lg:grid-cols-2">
          {/* Bar chart */}
          <div className="rounded-2xl border border-white/10 bg-surface p-6">
            <h3 className="mb-4 text-sm uppercase tracking-widest text-textSecondary">Vote Distribution</h3>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={data} layout="vertical" barCategoryGap="20%">
                <XAxis type="number" domain={[0, 100]} tick={{ fill: "#8888AA", fontSize: 12 }} unit="%" />
                <YAxis dataKey="name" type="category" tick={{ fill: "#8888AA", fontSize: 12 }} width={100} />
                <Tooltip
                  cursor={{ fill: "rgba(255,255,255,0.05)" }}
                  contentStyle={{ background: "#1C1C28", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 8 }}
                  formatter={(val: number) => [`${val.toFixed(1)}%`, "Votes"]}
                />
                <Bar dataKey="percentage" radius={[0, 8, 8, 0]}>
                  {data.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Donut chart */}
          <div className="rounded-2xl border border-white/10 bg-surface p-6">
            <h3 className="mb-4 text-sm uppercase tracking-widest text-textSecondary">Turnout by Candidate</h3>
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie
                  data={data}
                  dataKey="percentage"
                  nameKey="name"
                  innerRadius={65}
                  outerRadius={100}
                  paddingAngle={3}
                >
                  {data.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background: "#1C1C28", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 8 }}
                  formatter={(val: number) => [`${val.toFixed(1)}%`]}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      ) : (
        <div className="mt-8 flex h-48 items-center justify-center rounded-2xl border border-white/10 bg-surface text-textSecondary">
          No vote data yet — cast the first vote!
        </div>
      )}
    </section>
  );
}

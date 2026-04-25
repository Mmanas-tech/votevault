import { useState } from "react";
import { useSocket } from "../../hooks/useSocket";

interface Question {
  id: string;
  text: string;
  upvotes: number;
}

export function DebateQA({ electionId }: { electionId: string }) {
  const [questions, setQuestions] = useState<Question[]>([]);
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const { socketRef } = useSocket(electionId);

  const handlePost = () => {
    const trimmed = text.trim();
    if (!trimmed) {
      setError("Please enter a question.");
      return;
    }
    if (trimmed.length < 10) {
      setError("Question must be at least 10 characters.");
      return;
    }
    setError("");
    const q: Question = { id: crypto.randomUUID(), text: trimmed, upvotes: 0 };
    setQuestions((prev) => [q, ...prev]);
    socketRef.current?.emit("qa_new_question", q);
    setText("");
  };

  return (
    <section className="mx-auto grid max-w-7xl gap-8 px-6 py-16 lg:grid-cols-2">
      {/* Debate video */}
      <div className="flex flex-col gap-3">
        <h2 className="font-display text-3xl font-bold">Debate Recordings</h2>
        <iframe
          title="debate"
          src="https://www.youtube.com/embed/dQw4w9WgXcQ"
          className="h-72 w-full rounded-2xl border border-white/10"
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
          allowFullScreen
        />
        <p className="text-sm text-textSecondary">
          Watch the recorded candidate debates before casting your vote.
        </p>
      </div>

      {/* Q&A panel */}
      <div className="flex flex-col rounded-2xl border border-white/10 bg-surface p-5">
        <h3 className="mb-4 text-xl font-semibold">Student Q&amp;A</h3>

        {/* Input */}
        <div className="flex gap-2">
          <input
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handlePost()}
            placeholder="Ask the candidates a question…"
            className="flex-1 rounded-lg border border-white/20 bg-bg px-3 py-2 text-sm text-textPrimary placeholder-textSecondary focus:border-[var(--accent)] focus:outline-none"
          />
          <button
            onClick={handlePost}
            className="rounded-lg bg-[var(--accent)] px-4 py-2 text-sm font-semibold transition hover:brightness-110"
          >
            Post
          </button>
        </div>
        {error && <p className="mt-1 text-xs text-red-400">{error}</p>}

        {/* Questions list */}
        <div className="mt-4 flex-1 space-y-2 overflow-y-auto">
          {questions.length === 0 ? (
            <p className="py-8 text-center text-sm text-textSecondary">
              Be the first to ask a question!
            </p>
          ) : (
            questions.map((q) => (
              <div key={q.id} className="rounded-lg border border-white/10 bg-elevated p-3">
                <p className="text-sm text-textPrimary">{q.text}</p>
                <button
                  className="mt-2 flex items-center gap-1 text-xs text-textSecondary transition hover:text-[var(--accent)]"
                  onClick={() =>
                    setQuestions((prev) =>
                      prev.map((item) =>
                        item.id === q.id ? { ...item, upvotes: item.upvotes + 1 } : item
                      )
                    )
                  }
                >
                  ▲ {q.upvotes} upvote{q.upvotes !== 1 ? "s" : ""}
                </button>
              </div>
            ))
          )}
        </div>
      </div>
    </section>
  );
}

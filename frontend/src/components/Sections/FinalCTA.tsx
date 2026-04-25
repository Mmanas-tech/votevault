import { Link } from "react-router-dom";

export function FinalCTA() {
  return (
    <section className="mx-auto max-w-6xl px-6 py-16">
      <div className="rounded-3xl border border-white/10 bg-gradient-to-r from-[#12121A] via-[#1C1C28] to-[#12121A] p-10 text-center">
        <h2 className="font-display text-4xl">Ready To Cast Your Vote?</h2>
        <p className="mt-2 text-textSecondary">Secure. Anonymous. Immutable.</p>
        <Link to="/vote" className="mt-5 inline-block rounded-xl bg-[var(--accent)] px-6 py-3 font-semibold">Start Voting</Link>
      </div>
    </section>
  );
}

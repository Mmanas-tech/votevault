const FAQS = [
  {
    q: "Is my vote anonymous?",
    a: "Yes. Your vote is encrypted end-to-end and stored without linking to your identity. Only the election authority's private key can decrypt results after election ends."
  },
  {
    q: "How is fraud prevented?",
    a: "Multi-factor authentication with Student ID, OTP, and face recognition ensures only eligible students vote. Each vote hash is anchored on blockchain to prevent tampering."
  },
  { q: "Can I change my vote?", a: "No. Once submitted, votes are final and immutable on the blockchain." },
  { q: "What if I lose my OTP?", a: "Contact your institution admin to reset your OTP secret before the election closes." },
  { q: "Can I vote off campus?", a: "Yes, if your institution allows remote voting and your identity checks pass." },
  { q: "What browsers are supported?", a: "Latest Chrome, Edge, Firefox, and Safari." },
  { q: "Why do I need camera access?", a: "Face verification is required to protect election integrity." },
  { q: "Can administrators see who I voted for?", a: "No. Vote payloads are anonymized and encrypted before storage." }
];

export function FAQ() {
  return (
    <section className="mx-auto max-w-5xl px-6 py-16">
      <h2 className="mb-8 font-display text-3xl">FAQ</h2>
      <div className="space-y-3">
        {FAQS.map((item) => (
          <details key={item.q} className="rounded-xl border border-white/10 bg-surface p-4">
            <summary className="cursor-pointer font-medium">{item.q}</summary>
            <p className="mt-2 text-sm text-textSecondary">{item.a}</p>
          </details>
        ))}
      </div>
    </section>
  );
}

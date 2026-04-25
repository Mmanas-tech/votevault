import { useEffect, useMemo, useRef, useState } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { Candidate } from "../../types/candidate.types";
import { CandidateNav } from "./CandidateNav";
import { CandidateOverlay } from "./CandidateOverlay";
import { HeroBackground } from "./HeroBackground";

gsap.registerPlugin(ScrollTrigger);

interface Props {
  candidates: Candidate[];
  electionEnd: string;
  onVote: (candidateId: string) => void;
}

export function HeroSection({ candidates, electionEnd, onVote }: Props) {
  const [index, setIndex] = useState(0);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const trigger = ScrollTrigger.create({ trigger: containerRef.current, pin: true, start: "top top", end: "+=1400" });
    return () => trigger.kill();
  }, []);

  useEffect(() => {
    gsap.fromTo(
      ".candidate-anim",
      { x: -40, opacity: 0 },
      { x: 0, opacity: 1, duration: 0.4, stagger: 0.05, ease: "power2.out" }
    );
  }, [index]);

  const candidate = useMemo(() => candidates[index], [candidates, index]);
  if (!candidate) return null;

  return (
    <section
      ref={containerRef}
      className="relative grid min-h-screen grid-cols-1 md:grid-cols-[340px_1fr_140px]"
      style={{ ["--accent" as string]: candidate.accent_color }}
    >
      <HeroBackground />
      <div className="candidate-anim"><CandidateOverlay candidate={candidate} electionEnd={electionEnd} onVote={() => onVote(candidate._id)} /></div>
      <div className="candidate-anim" />
      <div className="candidate-anim">
        <CandidateNav
          index={index}
          total={candidates.length}
          candidates={candidates}
          onPrev={() => setIndex((p) => (p - 1 + candidates.length) % candidates.length)}
          onNext={() => setIndex((p) => (p + 1) % candidates.length)}
        />
      </div>
    </section>
  );
}

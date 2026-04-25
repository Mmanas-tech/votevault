import { useMemo, useState } from "react";
import { HeroSection } from "../components/Hero/HeroSection";
import { CandidateProfiles } from "../components/Sections/CandidateProfiles";
import { AchievementsTimeline } from "../components/Sections/AchievementsTimeline";
import { DebateQA } from "../components/Sections/DebateQA";
import { LiveStats } from "../components/Sections/LiveStats";
import { FAQ } from "../components/Sections/FAQ";
import { FinalCTA } from "../components/Sections/FinalCTA";
import { VotingModal } from "../components/VotingFlow/VotingModal";
import { CANDIDATE_COLORS } from "../utils/constants";

const ELECTION_END = new Date(Date.now() + 3 * 24 * 3_600_000).toISOString();
const ELECTION_ID = "election-2025";
const ELECTION_TITLE = "Greenfield University Student Council Elections 2025";

const mockCandidates = Array.from({ length: 5 }).map((_, i) => ({
  _id: `cand-${i + 1}`,
  election_id: ELECTION_ID,
  user_id: `user-${i + 1}`,
  position: ["PRESIDENT", "VICE PRESIDENT", "SECRETARY", "TREASURER", "CULTURAL HEAD"][i],
  full_name: ["Kai Morgan", "Nora Patel", "Leo Alvarez", "Iris Zhang", "Ethan Brooks"][i],
  photo_url: `https://picsum.photos/seed/candidate${i + 1}/640/720`,
  manifesto:
    "Campus transit modernisation. Mental health initiatives. Green energy across hostels. Student welfare first.",
  manifesto_score: 4.3 + i * 0.1,
  achievements: [
    { year: 2022, title: "Led campus sustainability drive", institution: "Greenfield University", icon: "leaf" },
    { year: 2023, title: "Student senate excellence award", institution: "Student Council", icon: "trophy" },
  ],
  frame_start: i * 24 + 1,
  frame_end: i * 24 + 24,
  accent_color: CANDIDATE_COLORS[i],
}));

export default function Landing() {
  const [open, setOpen] = useState(false);
  const [selectedId, setSelectedId] = useState<string>(mockCandidates[0]._id);

  const selectedCandidate = useMemo(
    () => mockCandidates.find((c) => c._id === selectedId) ?? mockCandidates[0],
    [selectedId]
  );

  const openVote = (id: string) => {
    setSelectedId(id);
    setOpen(true);
  };

  return (
    <main style={{ ["--accent" as string]: selectedCandidate.accent_color }}>
      <HeroSection
        candidates={mockCandidates}
        electionEnd={ELECTION_END}
        onVote={openVote}
      />

      <CandidateProfiles
        candidates={mockCandidates}
        onVote={openVote}
      />

      <AchievementsTimeline achievements={selectedCandidate.achievements} />

      <DebateQA electionId={ELECTION_ID} />

      <LiveStats electionId={ELECTION_ID} electionEnd={ELECTION_END} />

      <FAQ />

      <FinalCTA />

      <VotingModal
        open={open}
        onClose={() => setOpen(false)}
        candidate={selectedCandidate}
        electionId={ELECTION_ID}
        electionTitle={ELECTION_TITLE}
      />
    </main>
  );
}

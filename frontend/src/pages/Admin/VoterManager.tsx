import { VoterTable } from "../../components/Admin/VoterTable";

const mockVoters = [
  { _id: "1", full_name: "Aiden Cole", student_id: "GFU-25-0001", department: "Engineering", year: 3, is_blocked: false },
  { _id: "2", full_name: "Mia Harper", student_id: "GFU-25-0002", department: "Business", year: 2, is_blocked: false }
];

export default function VoterManager() {
  return (
    <main className="mx-auto max-w-7xl px-6 py-24">
      <h1 className="mb-6 text-3xl font-semibold">Voter Manager</h1>
      <VoterTable voters={mockVoters} />
    </main>
  );
}

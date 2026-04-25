interface Voter {
  _id: string;
  full_name: string;
  student_id: string;
  department: string;
  year: number;
  is_blocked: boolean;
}

export function VoterTable({ voters }: { voters: Voter[] }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-white/10 bg-surface">
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-white/10 text-textSecondary">
            <th className="p-3">Name</th>
            <th className="p-3">Student ID</th>
            <th className="p-3">Department</th>
            <th className="p-3">Year</th>
            <th className="p-3">Blocked?</th>
          </tr>
        </thead>
        <tbody>
          {voters.map((v) => (
            <tr key={v._id} className="border-b border-white/5">
              <td className="p-3">{v.full_name}</td>
              <td className="p-3">{v.student_id}</td>
              <td className="p-3">{v.department}</td>
              <td className="p-3">{v.year}</td>
              <td className="p-3">{v.is_blocked ? "Yes" : "No"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

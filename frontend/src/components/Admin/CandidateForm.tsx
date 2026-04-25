import { useForm } from "react-hook-form";

interface FormData {
  full_name: string;
  position: string;
  manifesto: string;
}

export function CandidateForm({ onSubmit }: { onSubmit: (data: FormData) => void }) {
  const { register, handleSubmit } = useForm<FormData>();
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-3 rounded-xl border border-white/10 bg-surface p-4">
      <input {...register("full_name", { required: true })} placeholder="Candidate name" className="w-full rounded bg-bg p-2" />
      <input {...register("position", { required: true })} placeholder="Position" className="w-full rounded bg-bg p-2" />
      <textarea {...register("manifesto", { required: true })} placeholder="Manifesto" className="w-full rounded bg-bg p-2" />
      <button className="rounded bg-[var(--accent)] px-4 py-2 font-semibold">Save Candidate</button>
    </form>
  );
}

import { useForm } from "react-hook-form";

interface FormData {
  title: string;
  description: string;
}

export function ElectionForm({ onSubmit }: { onSubmit: (data: FormData) => void }) {
  const { register, handleSubmit } = useForm<FormData>();

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-3 rounded-xl border border-white/10 bg-surface p-4">
      <input {...register("title", { required: true })} placeholder="Election title" className="w-full rounded bg-bg p-2" />
      <textarea {...register("description", { required: true })} placeholder="Description" className="w-full rounded bg-bg p-2" />
      <button className="rounded bg-[var(--accent)] px-4 py-2 font-semibold">Create Election</button>
    </form>
  );
}

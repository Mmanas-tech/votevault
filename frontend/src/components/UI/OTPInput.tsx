import { ChangeEvent, useRef } from "react";

interface Props {
  value: string[];
  onChange: (index: number, value: string) => void;
}

export function OTPInput({ value, onChange }: Props) {
  const refs = useRef<Array<HTMLInputElement | null>>([]);

  const handleChange = (index: number, e: ChangeEvent<HTMLInputElement>) => {
    const v = e.target.value.replace(/\D/g, "").slice(-1);
    onChange(index, v);
    if (v && refs.current[index + 1]) refs.current[index + 1]?.focus();
  };

  return (
    <div className="flex gap-2">
      {value.map((digit, i) => (
        <input
          key={i}
          ref={(el) => (refs.current[i] = el)}
          value={digit}
          onChange={(e) => handleChange(i, e)}
          className="h-12 w-12 rounded-lg border border-white/20 bg-surface text-center text-xl"
          maxLength={1}
          inputMode="numeric"
        />
      ))}
    </div>
  );
}

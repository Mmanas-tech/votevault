import { ButtonHTMLAttributes } from "react";
import { cn } from "../../utils/cn";

type Props = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "solid" | "outline" };

export function GlowButton({ className, variant = "solid", ...props }: Props) {
  return (
    <button
      className={cn(
        "rounded-xl px-5 py-3 text-sm font-semibold transition duration-300",
        variant === "solid"
          ? "bg-[var(--accent)] text-white shadow-glow hover:brightness-110"
          : "border border-[var(--accent)] text-[var(--accent)] hover:bg-[var(--accent)] hover:text-white",
        className
      )}
      {...props}
    />
  );
}

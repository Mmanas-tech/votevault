import { useState } from "react";

export const useOTP = (length = 6) => {
  const [digits, setDigits] = useState<string[]>(Array(length).fill(""));

  const setDigit = (index: number, value: string) => {
    if (!/^[0-9]?$/.test(value)) return;
    setDigits((prev) => {
      const next = [...prev];
      next[index] = value;
      return next;
    });
  };

  return {
    digits,
    value: digits.join(""),
    isComplete: digits.every(Boolean),
    setDigit,
    clear: () => setDigits(Array(length).fill(""))
  };
};

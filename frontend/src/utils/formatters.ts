import { formatDistanceToNowStrict } from "date-fns";

export const fmtPercent = (value: number) => `${value.toFixed(2)}%`;
export const fmtCountdown = (target: string) => formatDistanceToNowStrict(new Date(target), { addSuffix: true });

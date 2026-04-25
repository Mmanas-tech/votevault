import { useEffect } from "react";
import confetti from "canvas-confetti";
import { jsPDF } from "jspdf";
import { GlowButton } from "../UI/GlowButton";

interface Props {
  txHash: string;
  election: string;
  candidate: string;
  timestamp: string;
}

export function SuccessStep({ txHash, election, candidate, timestamp }: Props) {
  useEffect(() => {
    confetti({ particleCount: 180, spread: 120, origin: { y: 0.6 } });
  }, []);

  const download = () => {
    const pdf = new jsPDF();
    pdf.setFontSize(16);
    pdf.text("VoteVault Receipt", 20, 20);
    pdf.setFontSize(12);
    pdf.text(`Transaction: ${txHash}`, 20, 35);
    pdf.text(`Election: ${election}`, 20, 45);
    pdf.text(`Candidate: ${candidate}`, 20, 55);
    pdf.text(`Timestamp: ${timestamp}`, 20, 65);
    pdf.save("vote-receipt.pdf");
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-surface p-6 text-center">
      <div className="mx-auto h-20 w-20 rounded-full border-2 border-[var(--accent)]" />
      <h3 className="mt-4 text-2xl font-semibold">Your Vote Has Been Cast</h3>
      <p className="mt-2 text-sm text-textSecondary">Transaction ID: {txHash}</p>
      <div className="mt-4 rounded-xl border border-white/10 bg-elevated p-4 text-left text-sm">
        <p>Election: {election}</p>
        <p>Candidate: {candidate}</p>
        <p>Timestamp: {timestamp}</p>
      </div>
      <GlowButton className="mt-5" onClick={download}>Download Receipt as PDF</GlowButton>
    </div>
  );
}

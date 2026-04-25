export interface VoteSubmitPayload {
  election_id: string;
  candidate_id: string;
  biometric_token: string;
}

export interface VoteReceipt {
  tx_hash: string;
  timestamp: string;
  receipt_id: string;
}

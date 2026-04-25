export type ElectionStatus = "draft" | "active" | "closed" | "results_published";

export interface Election {
  _id: string;
  title: string;
  description: string;
  institution: string;
  positions: string[];
  start_time: string;
  end_time: string;
  status: ElectionStatus;
  eligible_departments: string[];
  total_registered: number;
}

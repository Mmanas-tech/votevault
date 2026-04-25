export interface Achievement {
  year: number;
  title: string;
  institution: string;
  icon: string;
}

export interface Candidate {
  _id: string;
  election_id: string;
  user_id: string;
  position: string;
  full_name: string;
  photo_url: string;
  manifesto: string;
  manifesto_score: number;
  achievements: Achievement[];
  frame_start: number;
  frame_end: number;
  accent_color: string;
}

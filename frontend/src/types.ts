export type TaskStatus =
  | "queued"
  | "extracting_audio"
  | "transcribing"
  | "summarizing"
  | "completed"
  | "failed";

export type Task = {
  id: string;
  original_filename: string;
  status: TaskStatus;
  progress: number;
  created_at: string;
  updated_at: string;
  error: string | null;
};

export type TranscriptSegment = {
  start: number;
  end: number;
  text: string;
};

export type Transcript = {
  language?: string;
  duration?: number;
  text: string;
  segments: TranscriptSegment[];
};

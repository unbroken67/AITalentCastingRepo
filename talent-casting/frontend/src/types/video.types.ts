// TypeScript type definitions for Video Analysis

export interface VideoMetadata {
  duration: number;
  quality: string;
  upload_date: string;
}

export interface PerformanceScore {
  score: number;
  reasoning: string;
  key_moments?: Array<{ timestamp: string; note: string }>;
}

export interface PerformanceScores {
  delivery: PerformanceScore;
  emotion: PerformanceScore;
  technical: PerformanceScore;
  character_fit: PerformanceScore;
}

export interface VideoAnalysis {
  audition_id: string;
  candidate_id: string;
  candidate_name: string;
  role_id: string;
  role_name: string;
  video_metadata: VideoMetadata;
  performance_scores: PerformanceScores;
  overall_score: number;
  recommendation: 'strong_yes' | 'yes' | 'maybe' | 'no';
  standout_qualities: string[];
  development_areas: string[];
  director_notes: string;
}

// TypeScript type definitions for Reports

import type { Role } from './script.types';
import type { MatchedCandidate, VideoAnalysis } from './talent.types';

export interface DiversityMetrics {
  gender_distribution: Record<string, number>;
  age_distribution: Record<string, number>;
  ethnicity_distribution: Record<string, number>;
  diversity_score: number;
}

export interface RoleReport {
  role: Role;
  shortlisted_candidates: MatchedCandidate[];
  total_matches: number;
  avg_match_score: number;
}

export interface CastingReport {
  report_id: string;
  project_id: string;
  project_name: string;
  roles: RoleReport[];
  diversity_metrics: DiversityMetrics;
  total_candidates_reviewed: number;
  overlooked_talent_discovered: number;
  generated_at: string;
  summary: string;
}

export interface DashboardStats {
  total_projects: number;
  total_candidates: number;
  total_scripts: number;
  total_matches: number;
  diversity_metrics: DiversityMetrics;
}

// Video Analysis Report Types
export interface ProjectVideoAnalysisResult {
  candidate_id: string;
  candidate_name: string;
  role_name: string;
  role_id: string;
  match_score: number;
  overall_score: number | null;
  recommendation: string;
  analysis: VideoAnalysis | null;
  analyzed_at: string | null;
}

export interface ProjectVideoAnalysis {
  project_id: string;
  project_name: string;
  total_shortlisted: number;
  analyzed: number;
  pending_analysis: number;
  results: ProjectVideoAnalysisResult[];
}

export interface CandidateVideoAnalysis {
  candidate_id: string;
  candidate_name: string;
  role_name: string;
  role_id: string;
  has_video: boolean;
  match_score: number;
  overall_score?: number;
  recommendation?: string;
  analysis?: VideoAnalysis;
  analyzed_at?: string;
  video_filename?: string;
  message?: string;
}

// Complete Project Report Types
export interface CompleteProjectCandidate {
  id: string;
  talent_id: string;
  talent_name: string;
  match_score: number | null;
  ranking: number | null;
  match_reasoning: string;
  is_shortlisted: boolean;
  profile_data: Record<string, unknown> | null;
  video_analysis: {
    id: string;
    filename: string;
    file_path: string;
    overall_score: number | null;
    recommendation: string;
    analysis_results: Record<string, unknown>;
    analyzed_at: string | null;
  } | null;
  created_at: string | null;
}

export interface CompleteProjectRole {
  id: string;
  character_name: string;
  importance: string;
  requirements: Record<string, unknown>;
  candidates: CompleteProjectCandidate[];
  total_candidates: number;
  shortlisted_count: number;
  analyzed_count: number;
}

export interface CompleteProjectReport {
  project: {
    id: string;
    name: string;
    genre: string;
    status: string;
    created_at: string | null;
    updated_at: string | null;
  };
  script: {
    id: string;
    filename: string;
    analysis_data: Record<string, unknown>;
    created_at: string | null;
  };
  roles: CompleteProjectRole[];
  summary: {
    total_roles: number;
    total_candidates: number;
    total_shortlisted: number;
    total_analyzed: number;
    completion_rate: number;
  };
}

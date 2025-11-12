// TypeScript type definitions for Talent

export interface TalentDemographics {
  age: number;
  gender: string;
  ethnicity: string;
  location?: string;
}

export interface TalentExperience {
  years: number;
  notable_work?: string;
  genres?: string[];
}

export interface PhysicalAttributes {
  height?: string;
  build?: string;
  distinctive_features?: string[];
}

export interface TalentProfile {
  talent_id: string;
  name: string;
  demographics: TalentDemographics;
  skills: string[];
  experience: TalentExperience;
  physical_attributes: PhysicalAttributes;
  headshot_url?: string;
}

export interface MatchedCandidate {
  talent_id: string;
  talent_name: string;
  profile: TalentProfile;
  match_score: number;
  similarity_score: number;
  llm_score?: number;
  reasoning: string;
  is_overlooked?: boolean;
  is_shortlisted?: boolean;
}

export interface TalentMatch {
  role_id: string;
  role_name: string;
  candidates: MatchedCandidate[];
}

export interface TalentSearchFilters {
  age_min?: number;
  age_max?: number;
  gender?: string;
  skills?: string[];
  location?: string;
}

// Video Analysis Types
export interface VideoAnalysisDimension {
  score: number;
  reasoning: string;
  key_moments?: string[];
}

export interface VideoAnalysis {
  acting_skills: VideoAnalysisDimension;
  emotional_range: VideoAnalysisDimension;
  technical_skills: VideoAnalysisDimension;
  character_fit: VideoAnalysisDimension;
  presence_charisma: VideoAnalysisDimension;
}

export interface VideoAnalysisResult {
  candidate_id: string;
  candidate_name: string;
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  overall_score?: number;
  recommendation?: string;
  analysis?: VideoAnalysis;
  analysis_results?: {
    director_notes?: string;
    performance_analysis?: {
      acting_skills?: VideoAnalysisDimension & { strengths?: string[]; improvements?: string[] };
      emotional_range?: VideoAnalysisDimension & { emotions_demonstrated?: string[] };
      technical_skills?: VideoAnalysisDimension;
      character_fit?: VideoAnalysisDimension & { match_points?: string[] };
      presence_charisma?: VideoAnalysisDimension;
      standout_qualities?: string[];
      development_areas?: string[];
      overall_assessment?: string;
    };
  };
  error?: string;
  message?: string;
}

export interface VideoAnalysisTask {
  task_id: string;
  status: 'in_progress' | 'completed' | 'failed';
  progress: number;
  total: number;
  results: VideoAnalysisResult[];
}

export interface VideoAnalysisStartResponse {
  task_id: string;
  status_url: string;
  success: boolean;
  message: string;
}

export interface ProjectVideoAnalysisResponse {
  project_id: string;
  project_name: string;
  total_shortlisted: number;
  analyzed: number;
  pending_analysis: number;
  results: VideoAnalysisResult[];
}

export interface CandidateVideoAnalysisResponse {
  candidate_id: string;
  candidate_name: string;
  role_name: string;
  role_id: string;
  has_video: boolean;
  match_score?: number;
  overall_score?: number;
  recommendation?: string;
  analysis?: VideoAnalysis | Record<string, unknown>;
  analyzed_at?: string;
  video_filename?: string;
  message?: string;
}

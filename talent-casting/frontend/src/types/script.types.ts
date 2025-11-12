// TypeScript type definitions for Script Analysis

export interface Demographics {
  age_range?: string;
  gender?: string;
  ethnicity?: string;
}

export interface Role {
  id?: string;
  character_name: string;
  importance: 'lead' | 'supporting' | 'minor';
  demographics: Demographics;
  physical_requirements: string[];
  skills_required: string[];
  personality_traits: string[];
  emotional_range: string[];
  character_arc?: string;
  key_scenes?: string[];
  embedding?: number[];
}

export interface ScriptAnalysis {
  script_id: string;
  project_id: string;
  project_name: string;
  genre: string;
  roles: Role[];
  analysis_summary: string;
  filename: string;
  script_content?: string;  // Full script content for display
}

export interface Project {
  id: string;
  name: string;
  genre: string;
  status: string;
  created_at: string;
}

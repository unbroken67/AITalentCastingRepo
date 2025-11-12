// Talent Matching Service
import { api } from './api';
import type { 
  TalentMatch, 
  TalentProfile, 
  TalentSearchFilters,
  VideoAnalysisStartResponse,
  VideoAnalysisTask,
  ProjectVideoAnalysisResponse,
  CandidateVideoAnalysisResponse,
} from '../types/talent.types';

export const talentService = {
  /**
   * Match talent to roles from a script
   */
  matchTalent: async (scriptId: string, roleIds: string[]): Promise<TalentMatch[]> => {
    const response = await api.post('/talent/match', {
      script_id: scriptId,
      role_ids: roleIds,
    });
    return response.data.matches;
  },

  /**
   * Search talent database
   */
  searchTalent: async (query: string, filters?: TalentSearchFilters): Promise<TalentProfile[]> => {
    const response = await api.get('/talent/search', {
      params: { query, ...filters },
    });
    return response.data.candidates;
  },

  /**
   * Get talent profile by ID
   */
  getTalentProfile: async (talentId: string): Promise<TalentProfile> => {
    const response = await api.get(`/talent/${talentId}`);
    return response.data;
  },

  /**
   * Get all talent profiles
   */
  getAllTalent: async (): Promise<TalentProfile[]> => {
    const response = await api.get('/talent/all');
    return response.data.candidates;
  },

  /**
   * Shortlist a candidate
   */
  shortlistCandidate: async (candidateId: string, isShortlisted: boolean): Promise<void> => {
    await api.patch(`/talent/candidates/${candidateId}/shortlist`, {
      is_shortlisted: isShortlisted,
    });
  },

  /**
   * Start video analysis for shortlisted candidates
   */
  analyzeShortlistedVideos: async (
    candidateIds: string[],
    roleId: string,
    roleName: string,
    roleRequirements: string
  ): Promise<VideoAnalysisStartResponse> => {
    const response = await api.post('/videos/analyze-shortlist', {
      candidate_ids: candidateIds,
      role_id: roleId,
      role_name: roleName,
      role_requirements: roleRequirements,
    });
    return response.data;
  },

  /**
   * Get video analysis status
   */
  getAnalysisStatus: async (taskId: string): Promise<VideoAnalysisTask> => {
    const response = await api.get(`/videos/analysis-status/${taskId}`);
    return response.data;
  },

  /**
   * Get video analysis results
   */
  getAnalysisResults: async (taskId: string): Promise<VideoAnalysisTask> => {
    const response = await api.get(`/videos/analysis-results/${taskId}`);
    return response.data;
  },

  /**
   * Get saved video analysis for a project from database
   */
  getProjectVideoAnalysis: async (projectId: string): Promise<ProjectVideoAnalysisResponse> => {
    const response = await api.get(`/reports/video-analysis/${projectId}`);
    return response.data;
  },

  /**
   * Get video analysis for a specific candidate
   */
  getCandidateVideoAnalysis: async (candidateId: string): Promise<CandidateVideoAnalysisResponse> => {
    const response = await api.get(`/reports/candidate-video/${candidateId}`);
    return response.data;
  },
};

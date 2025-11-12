// Reporting Service
import { api } from './api';
import type { 
  CastingReport, 
  DashboardStats, 
  ProjectVideoAnalysis,
  CandidateVideoAnalysis,
  CompleteProjectReport
} from '../types/report.types';

export const reportService = {
  /**
   * Generate a casting report
   */
  generateReport: async (scriptId: string, includeVideos: boolean = false): Promise<CastingReport> => {
    const response = await api.post('/reports/generate', {
      script_id: scriptId,
      include_videos: includeVideos,
    });
    return response.data;
  },

  /**
   * Get report by ID
   */
  getReport: async (reportId: string): Promise<CastingReport> => {
    const response = await api.get(`/reports/${reportId}`);
    return response.data;
  },

  /**
   * Get all reports
   */
  getAllReports: async (): Promise<CastingReport[]> => {
    const response = await api.get('/reports/');
    return response.data;
  },

  /**
   * Get dashboard statistics
   */
  getDashboardStats: async (): Promise<DashboardStats> => {
    const response = await api.get('/dashboard/stats');
    return response.data;
  },

  /**
   * Get video analysis for a project
   */
  getProjectVideoAnalysis: async (projectId: string): Promise<ProjectVideoAnalysis> => {
    const response = await api.get(`/reports/video-analysis/${projectId}`);
    return response.data;
  },

  /**
   * Get video analysis for a candidate
   */
  getCandidateVideoAnalysis: async (candidateId: string): Promise<CandidateVideoAnalysis> => {
    const response = await api.get(`/reports/candidate-video/${candidateId}`);
    return response.data;
  },

  /**
   * Get complete project report with script, candidates, and video analysis
   */
  getCompleteProjectReport: async (projectId: string): Promise<CompleteProjectReport> => {
    const response = await api.get(`/reports/project-complete/${projectId}`);
    return response.data;
  },
};

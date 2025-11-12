// Video Analysis Service
import { api } from './api';
import type { VideoAnalysis } from '../types/video.types';

export const videoService = {
  /**
   * Upload and analyze an audition video
   */
  uploadVideo: async (
    file: File,
    candidateId: string,
    roleId: string
  ): Promise<{ audition_id: string; processing_status: string }> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('candidate_id', candidateId);
    formData.append('role_id', roleId);

    const response = await api.post('/videos/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },

  /**
   * Get video analysis results
   */
  getAnalysis: async (auditionId: string): Promise<VideoAnalysis> => {
    const response = await api.get(`/videos/${auditionId}/analysis`);
    return response.data;
  },

  /**
   * Get all video analyses for a role
   */
  getAnalysesByRole: async (roleId: string): Promise<VideoAnalysis[]> => {
    const response = await api.get(`/videos/role/${roleId}`);
    return response.data;
  },
};

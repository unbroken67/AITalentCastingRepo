// Script Analysis Service
import { api } from './api';
import type { ScriptAnalysis, Project } from '../types/script.types';

export const scriptService = {
  /**
   * Upload and analyze a casting script
   */
  analyzeScript: async (file: File, projectName: string): Promise<ScriptAnalysis> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('project_name', projectName);

    const response = await api.post('/scripts/analyze', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },

  /**
   * Get script details by ID
   */
  getScript: async (scriptId: string): Promise<ScriptAnalysis> => {
    const response = await api.get(`/scripts/${scriptId}`);
    return response.data;
  },

  /**
   * Get all projects
   */
  getProjects: async (): Promise<Project[]> => {
    const response = await api.get('/scripts/projects');
    return response.data;
  },

  /**
   * Get project by ID
   */
  getProject: async (projectId: string): Promise<Project> => {
    const response = await api.get(`/scripts/projects/${projectId}`);
    return response.data;
  },
};

import { apiClient } from './api';
import axios from 'axios';

// Fast API URL
export const aiClient = axios.create({ baseURL: '/ai' });

export const APIService = {
  // Django APIs
  getDashboardStats: () => apiClient.get('/v1/dashboard/stats/'),
  getReconciliationData: (params: any) => apiClient.get('/v1/reconciliation/', { params }),
  getFraudAlerts: () => apiClient.get('/v1/fraud/'),
  uploadFile: (file: File, fileType: string, onUploadProgress: (e: any) => void) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('file_type', fileType);
    return apiClient.post('/v1/files/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress
    });
  },
  pollFileStatus: (fileId: string) => apiClient.get(`/v1/files/${fileId}/status/`),

  // FastAPI AI APIs
  getAiExplainability: (matchId: string) => aiClient.get(`/api/v1/explain/${matchId}`),
};

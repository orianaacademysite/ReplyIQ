import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

// Add JWT token to all requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('replyiq_token');
  console.log(`[API] Request: ${config.method.toUpperCase()} ${config.url}`, token ? '(w/ Token)' : '(No Token)');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 errors
api.interceptors.response.use(
  (response) => {
    console.log(`[API] Response: ${response.config.method.toUpperCase()} ${response.config.url} - ${response.status}`);
    return response;
  },
  (error) => {
    console.error(`[API] Error: ${error.config?.method?.toUpperCase()} ${error.config?.url} - ${error.response?.status || error.message}`);
    if (error.response?.status === 401) {
      localStorage.removeItem('replyiq_token');
      localStorage.removeItem('replyiq_user');
      
      // Do not redirect if we are already on auth pages (login/signup)
      // Otherwise it forces a page refresh and clears the UI error message.
      if (window.location.pathname !== '/login' && window.location.pathname !== '/signup') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// Auth
export const authAPI = {
  signup: (data) => api.post('/auth/signup', data),
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
};

// Emails
export const emailAPI = {
  getAll: (params) => api.get('/emails', { params }),
  getStats: () => api.get('/emails/stats'),
  getById: (id) => api.get(`/emails/${id}`),
  regenerateReply: (id) => api.post(`/emails/${id}/regenerate`),
  sendReply: (id, data) => api.post(`/emails/${id}/send`, data),
  updateDraft: (id, data) => api.put(`/emails/${id}/draft`, data),
  refreshEmails: () => api.post('/emails/refresh'),
  syncEmails: () => api.post('/emails/sync'),
};

// Integrations
export const integrationAPI = {
  getAll: () => api.get('/integrations'),
  connectGmail: (data) => api.post('/integrations/gmail/connect', data),
  connectZoho: (data) => api.post('/integrations/zoho/connect', data),
  disconnect: (id) => api.delete(`/integrations/${id}`),
};

// Knowledge Base
export const knowledgeAPI = {
  get: () => api.get('/knowledge'),
  save: (data) => api.post('/knowledge', data),
  addFaq: (data) => api.post('/knowledge/faqs', data),
  updateFaq: (id, data) => api.put(`/knowledge/faqs/${id}`, data),
  deleteFaq: (id) => api.delete(`/knowledge/faqs/${id}`),
  getPriorityKeywords: () => api.get('/knowledge/priority-keywords'),
  addPriorityKeyword: (data) => api.post('/knowledge/priority-keywords', data),
  deletePriorityKeyword: (id) => api.delete(`/knowledge/priority-keywords/${id}`),
  getAutoReplyRules: () => api.get('/knowledge/auto-reply-rules'),
  addAutoReplyRule: (data) => api.post('/knowledge/auto-reply-rules', data),
  deleteAutoReplyRule: (id) => api.delete(`/knowledge/auto-reply-rules/${id}`),
};

// User
export const userAPI = {
  getAIKeys: () => api.get('/users/me/ai-keys'),
  updateAIKeys: (data) => api.put('/users/me/ai-keys', data),
};

// System
export const systemAPI = {
  getStatus: () => api.get('/system/status'),
  getAIStatus: () => api.get('/system/ai/status'),
};

export default api;

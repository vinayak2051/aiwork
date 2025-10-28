/**
 * API Client for backend communication
 */

import axios, { AxiosInstance, AxiosError } from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class APIClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config) => {
        const token = this.getToken();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          this.clearToken();
          if (typeof window !== 'undefined') {
            window.location.href = '/login';
          }
        }
        return Promise.reject(error);
      }
    );
  }

  private getToken(): string | null {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('token');
    }
    return null;
  }

  private clearToken(): void {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
    }
  }

  // Authentication
  async login(username: string, password: string) {
    const response = await this.client.post('/api/v1/auth/login', { username, password });
    return response.data;
  }

  async register(data: { email: string; username: string; password: string; full_name?: string }) {
    const response = await this.client.post('/api/v1/auth/register', data);
    return response.data;
  }

  // Users
  async getCurrentUser() {
    const response = await this.client.get('/api/v1/users/me');
    return response.data;
  }

  async listUsers(skip = 0, limit = 100) {
    const response = await this.client.get('/api/v1/users/', { params: { skip, limit } });
    return response.data;
  }

  async createUser(data: { email: string; username: string; password: string; full_name?: string }) {
    const response = await this.client.post('/api/v1/users/', data);
    return response.data;
  }

  async updateUser(userId: number, data: any) {
    const response = await this.client.put(`/api/v1/users/${userId}`, data);
    return response.data;
  }

  async deleteUser(userId: number) {
    const response = await this.client.delete(`/api/v1/users/${userId}`);
    return response.data;
  }

  async toggleUserSuperuser(userId: number) {
    const response = await this.client.post(`/api/v1/users/${userId}/toggle-superuser`);
    return response.data;
  }

  async toggleUserActive(userId: number) {
    const response = await this.client.post(`/api/v1/users/${userId}/toggle-active`);
    return response.data;
  }

  // Agents
  async listAgents() {
    const response = await this.client.get('/api/v1/agents/');
    return response.data;
  }

  async getAgentInfo(agentType: string) {
    const response = await this.client.get(`/api/v1/agents/${agentType}`);
    return response.data;
  }

  async executeAgent(agentType: string, inputData: any, priority = 'medium') {
    const response = await this.client.post('/api/v1/agents/execute', {
      agent_type: agentType,
      input_data: inputData,
      priority,
    });
    return response.data;
  }

  async executeAgentSync(agentType: string, inputData: any, priority = 'medium') {
    const response = await this.client.post('/api/v1/agents/execute-sync', {
      agent_type: agentType,
      input_data: inputData,
      priority,
    });
    return response.data;
  }

  // Leads
  async listLeads(skip = 0, limit = 100, status?: string) {
    const response = await this.client.get('/api/v1/leads/', { params: { skip, limit, status } });
    return response.data;
  }

  async getLead(leadId: number) {
    const response = await this.client.get(`/api/v1/leads/${leadId}`);
    return response.data;
  }

  async createLead(data: any) {
    const response = await this.client.post('/api/v1/leads/', data);
    return response.data;
  }

  async updateLead(leadId: number, data: any) {
    const response = await this.client.put(`/api/v1/leads/${leadId}`, data);
    return response.data;
  }

  async deleteLead(leadId: number) {
    const response = await this.client.delete(`/api/v1/leads/${leadId}`);
    return response.data;
  }

  async enrichLead(leadId: number) {
    const response = await this.client.post('/api/v1/leads/enrich', { lead_id: leadId });
    return response.data;
  }

  // Campaigns
  async listCampaigns(skip = 0, limit = 100, status?: string) {
    const response = await this.client.get('/api/v1/campaigns/', { params: { skip, limit, status } });
    return response.data;
  }

  async getCampaign(campaignId: number) {
    const response = await this.client.get(`/api/v1/campaigns/${campaignId}`);
    return response.data;
  }

  async createCampaign(data: any) {
    const response = await this.client.post('/api/v1/campaigns/', data);
    return response.data;
  }

  async updateCampaign(campaignId: number, data: any) {
    const response = await this.client.put(`/api/v1/campaigns/${campaignId}`, data);
    return response.data;
  }

  async deleteCampaign(campaignId: number) {
    const response = await this.client.delete(`/api/v1/campaigns/${campaignId}`);
    return response.data;
  }

  async startCampaign(campaignId: number) {
    const response = await this.client.post(`/api/v1/campaigns/${campaignId}/start`);
    return response.data;
  }

  async pauseCampaign(campaignId: number) {
    const response = await this.client.post(`/api/v1/campaigns/${campaignId}/pause`);
    return response.data;
  }

  // Tasks
  async listTasks(skip = 0, limit = 100, status?: string, agentType?: string) {
    const response = await this.client.get('/api/v1/tasks/', {
      params: { skip, limit, status, agent_type: agentType },
    });
    return response.data;
  }

  async getTask(taskId: number) {
    const response = await this.client.get(`/api/v1/tasks/${taskId}`);
    return response.data;
  }

  async deleteTask(taskId: number) {
    const response = await this.client.delete(`/api/v1/tasks/${taskId}`);
    return response.data;
  }

  async cancelTask(taskId: number) {
    const response = await this.client.post(`/api/v1/tasks/${taskId}/cancel`);
    return response.data;
  }

  async getTaskStats() {
    const response = await this.client.get('/api/v1/tasks/stats/summary');
    return response.data;
  }
}

export const api = new APIClient();

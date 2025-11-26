/**
 * API client for SEO Writer backend
 */
import axios, { AxiosInstance } from 'axios';
import type {
  JobCreateRequest,
  JobRevisionRequest,
  JobStatusResponse,
  JobResultResponse,
  JobListResponse,
  IterationSummary,
} from '../types/api';

class APIClient {
  private client: AxiosInstance;

  constructor(baseURL: string = 'http://localhost:8000') {
    this.client = axios.create({
      baseURL,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  // Health check
  async healthCheck(): Promise<{ status: string; service: string; version: string }> {
    const response = await this.client.get('/health');
    return response.data;
  }

  // Create new job
  async createJob(request: JobCreateRequest): Promise<JobStatusResponse> {
    const response = await this.client.post('/jobs', request);
    return response.data;
  }

  // Create revision
  async createRevision(request: JobRevisionRequest): Promise<JobStatusResponse> {
    const response = await this.client.post('/jobs/revisions', request);
    return response.data;
  }

  // Get job status by job ID
  async getJobStatus(jobId: string): Promise<JobStatusResponse> {
    const response = await this.client.get(`/jobs/${jobId}/status`);
    return response.data;
  }

  // Get job status by task ID
  async getJobStatusByTaskId(taskId: string): Promise<JobStatusResponse> {
    const response = await this.client.get(`/jobs/task/${taskId}/status`);
    return response.data;
  }

  // Get job result
  async getJobResult(jobId: string): Promise<JobResultResponse> {
    const response = await this.client.get(`/jobs/${jobId}/result`);
    return response.data;
  }

  // Retry failed job
  async retryJob(jobId: string): Promise<JobStatusResponse> {
    const response = await this.client.post(`/jobs/${jobId}/retry`);
    return response.data;
  }

  // List jobs
  async listJobs(
    page: number = 1,
    pageSize: number = 50,
    status?: string
  ): Promise<JobListResponse> {
    const params: any = { page, page_size: pageSize };
    if (status) params.status = status;

    const response = await this.client.get('/jobs', { params });
    return response.data;
  }

  // Get all iterations for a job
  async getJobIterations(taskId: string): Promise<IterationSummary[]> {
    const response = await this.client.get(`/jobs/task/${taskId}/iterations`);
    return response.data;
  }

  // Get result for a specific iteration
  async getIterationResult(taskId: string, iterationId: string): Promise<JobResultResponse> {
    const response = await this.client.get(`/jobs/task/${taskId}/iteration/${iterationId}/result`);
    return response.data;
  }
}

export const apiClient = new APIClient(import.meta.env.VITE_API_URL);
export default apiClient;

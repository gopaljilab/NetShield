import {
  HealthResponse,
  ModelsListResponse,
  StatisticsResponse,
  PredictionResponse,
  BatchPredictionResponse,
  RecentPredictionsResponse,
} from '../types/api';
import { NetworkFlowRecord } from '../types/flow';

// Default backend API URL with fallback order: localStorage -> env -> default
const DEFAULT_API_URL = import.meta.env.VITE_API_URL || '';

class NetShieldApiClient {
  private baseUrl: string;

  constructor() {
    const stored = localStorage.getItem('netshield_api_url');
    this.baseUrl = stored || DEFAULT_API_URL;
  }

  public getBaseUrl(): string {
    return this.baseUrl;
  }

  public setBaseUrl(url: string): void {
    // Strip trailing slash if present
    this.baseUrl = url.replace(/\/+$/, '');
    localStorage.setItem('netshield_api_url', this.baseUrl);
  }

  public resetBaseUrl(): void {
    this.baseUrl = DEFAULT_API_URL;
    localStorage.removeItem('netshield_api_url');
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    const headers = {
      'Content-Type': 'application/json',
      Accept: 'application/json',
      ...options.headers,
    };

    try {
      const response = await fetch(url, { ...options, headers });

      if (!response.ok) {
        let errorMessage = `HTTP error ${response.status}: ${response.statusText}`;
        try {
          const errorJson = await response.json();
          if (errorJson.detail) {
            if (Array.isArray(errorJson.detail)) {
              // Pydantic validation error array
              const fieldErrors = errorJson.detail
                .map((d: { field?: string; message?: string; loc?: string[]; msg?: string }) => {
                  const field = d.field || (d.loc ? d.loc.join('.') : 'field');
                  const msg = d.message || d.msg || 'Invalid value';
                  return `${field}: ${msg}`;
                })
                .join('; ');
              errorMessage = `Validation failed: ${fieldErrors}`;
            } else {
              errorMessage = String(errorJson.detail);
            }
          } else if (errorJson.error) {
            errorMessage = errorJson.error;
          }
        } catch {
          // If response body is not JSON, use default status text
        }
        throw new Error(errorMessage);
      }

      return (await response.json()) as T;
    } catch (err: unknown) {
      if (err instanceof Error) {
        throw err;
      }
      throw new Error('An unknown network error occurred while communicating with NetShield backend.');
    }
  }

  // Health and Readiness
  public async getHealth(): Promise<HealthResponse> {
    return this.request<HealthResponse>('/api/v1/health');
  }

  // Models Discovery
  public async getModels(): Promise<ModelsListResponse> {
    return this.request<ModelsListResponse>('/api/v1/models');
  }

  // Cumulative Runtime Telemetry
  public async getStatistics(): Promise<StatisticsResponse> {
    return this.request<StatisticsResponse>('/api/v1/statistics');
  }

  // Recent Server-Recorded Flow Predictions (Live Capture + API)
  public async getRecentPredictions(limit = 100): Promise<RecentPredictionsResponse> {
    return this.request<RecentPredictionsResponse>(`/api/v1/predictions/recent?limit=${limit}`);
  }

  // Single Flow Classification
  public async predict(
    flow: NetworkFlowRecord,
    modelName?: string,
    source?: string
  ): Promise<PredictionResponse> {
    const params = new URLSearchParams();
    if (modelName) params.set('model_name', modelName);
    if (source) params.set('source', source);
    const query = params.toString() ? `?${params.toString()}` : '';
    return this.request<PredictionResponse>(`/api/v1/predict${query}`, {
      method: 'POST',
      body: JSON.stringify(flow),
    });
  }

  // Batch Flows Classification
  public async predictBatch(
    flows: NetworkFlowRecord[],
    modelName?: string,
    source?: string
  ): Promise<BatchPredictionResponse> {
    const params = new URLSearchParams();
    if (modelName) params.set('model_name', modelName);
    if (source) params.set('source', source);
    const query = params.toString() ? `?${params.toString()}` : '';
    return this.request<BatchPredictionResponse>(`/api/v1/predict/batch${query}`, {
      method: 'POST',
      body: JSON.stringify({ flows, model_name: modelName }),
    });
  }

  // Latency & Connection Ping
  public async ping(): Promise<{ latencyMs: number; healthy: boolean }> {
    const start = performance.now();
    try {
      const health = await this.getHealth();
      const latencyMs = Math.round(performance.now() - start);
      return { latencyMs, healthy: health.status === 'healthy' };
    } catch {
      return { latencyMs: -1, healthy: false };
    }
  }
}

export const apiClient = new NetShieldApiClient();

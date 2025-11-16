import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';
const API_KEY = import.meta.env.VITE_API_KEY || 'dev-key-12345';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'X-API-Key': API_KEY,
  },
});

export interface LogEntry {
  id: string;
  timestamp_utc: string;
  app_name: string;
  environment: string;
  model_name: string;
  provider_name: string;
  status: string;
  latency_ms: number;
  input_tokens?: number;
  output_tokens?: number;
  total_tokens?: number;
  estimated_cost_usd?: number;
  request_content_preview?: string;
  response_content_preview?: string;
  error_message?: string;
  tags?: string[];
}

export interface LogsResponse {
  logs: LogEntry[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface MetricsOverview {
  total_requests: number;
  success_count: number;
  error_count: number;
  success_rate: number;
  avg_latency_ms: number;
  p95_latency_ms?: number;
  total_cost_usd: number;
  total_input_tokens: number;
  total_output_tokens: number;
  by_provider: Array<{
    provider_name: string;
    request_count: number;
    total_cost: number;
  }>;
  by_model: Array<{
    model_name: string;
    request_count: number;
    total_cost: number;
    avg_latency_ms: number;
  }>;
}

export interface AppMetrics {
  app_name: string;
  total_requests: number;
  error_count: number;
  error_rate: number;
  total_input_tokens: number;
  total_output_tokens: number;
  total_cost_usd: number;
  avg_latency_ms: number;
}

export interface LogFilters {
  app_name?: string;
  environment?: string;
  status?: string;
  provider_name?: string;
  tag?: string;
  date_from?: string;
  date_to?: string;
  page?: number;
  page_size?: number;
}

export const fetchLogs = async (filters: LogFilters = {}): Promise<LogsResponse> => {
  const response = await api.get<LogsResponse>('/v1/logs', { params: filters });
  return response.data;
};

export const fetchMetricsOverview = async (
  dateFrom?: string,
  dateTo?: string,
  appName?: string
): Promise<MetricsOverview> => {
  const response = await api.get<MetricsOverview>('/v1/metrics/overview', {
    params: {
      date_from: dateFrom,
      date_to: dateTo,
      app_name: appName,
    },
  });
  return response.data;
};

export const fetchAppMetrics = async (
  dateFrom?: string,
  dateTo?: string
): Promise<{ apps: AppMetrics[]; total_apps: number }> => {
  const response = await api.get('/v1/metrics/apps', {
    params: {
      date_from: dateFrom,
      date_to: dateTo,
    },
  });
  return response.data;
};

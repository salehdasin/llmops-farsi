/**
 * Type definitions for LLMOps Farsi Node.js client
 */

export enum Environment {
  DEV = 'dev',
  STAGING = 'staging',
  PRODUCTION = 'production',
}

export enum LogStatus {
  SUCCESS = 'success',
  ERROR = 'error',
  TIMEOUT = 'timeout',
  CANCELLED = 'cancelled',
  RATE_LIMITED = 'rate_limited',
}

export enum RequestRole {
  USER = 'user',
  SYSTEM = 'system',
  ASSISTANT = 'assistant',
  TOOL = 'tool',
  FUNCTION = 'function',
}

export interface LogEntry {
  // Core Identity
  id?: string;
  timestamp_utc?: string;

  // Application Context (required)
  app_name: string;
  environment: Environment;
  model_name: string;
  provider_name: string;
  latency_ms: number;
  status: LogStatus;

  // Application Context (optional)
  app_version?: string;

  // User & Session
  user_id?: string;
  session_id?: string;
  request_id?: string;

  // Request Details
  request_role?: RequestRole;
  request_content_preview?: string;
  request_full_content?: string;
  request_content_length?: number;
  request_language?: string;

  // Response Details
  response_content_preview?: string;
  response_full_content?: string;
  response_content_length?: number;

  // Token Usage
  input_tokens?: number;
  output_tokens?: number;

  // Model Parameters
  model_version?: string;
  temperature?: number;
  max_tokens?: number;

  // Performance
  time_to_first_token_ms?: number;
  estimated_cost_usd?: number;

  // Errors
  error_type?: string;
  error_message?: string;
  http_status_code?: number;

  // Metadata
  tags?: string[];
  meta?: Record<string, any>;
}

export interface BatchLogRequest {
  logs: LogEntry[];
}

export interface BatchLogResponse {
  created: number;
  ids: string[];
  message: string;
}

export interface LLMLoggerConfig {
  api_url: string;
  api_key: string;
  app_name: string;
  environment: Environment | string;
  app_version?: string;
  batch_size?: number;
  flush_interval?: number;
  max_retries?: number;
  timeout?: number;
}

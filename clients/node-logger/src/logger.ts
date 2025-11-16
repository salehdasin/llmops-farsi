/**
 * LLMOps Farsi Logger - Node.js/TypeScript client
 */
import axios, { AxiosInstance, AxiosError } from 'axios';
import { v4 as uuidv4 } from 'uuid';
import {
  LogEntry,
  BatchLogRequest,
  BatchLogResponse,
  LLMLoggerConfig,
  Environment,
} from './types';

// Install uuid: npm install uuid @types/uuid
// For now, we'll use a simple random ID generator if uuid is not available
function generateId(): string {
  try {
    return uuidv4();
  } catch {
    return `${Date.now()}-${Math.random().toString(36).substring(2, 15)}`;
  }
}

export class LLMLogger {
  private apiUrl: string;
  private apiKey: string;
  private appName: string;
  private environment: Environment;
  private appVersion?: string;
  private batchSize: number;
  private flushInterval: number;
  private maxRetries: number;
  private timeout: number;

  private queue: LogEntry[] = [];
  private flushTimer?: NodeJS.Timeout;
  private client: AxiosInstance;

  constructor(config: LLMLoggerConfig) {
    this.apiUrl = config.api_url.replace(/\/$/, '');
    this.apiKey = config.api_key;
    this.appName = config.app_name;
    this.environment =
      typeof config.environment === 'string'
        ? (config.environment as Environment)
        : config.environment;
    this.appVersion = config.app_version;
    this.batchSize = config.batch_size ?? 10;
    this.flushInterval = (config.flush_interval ?? 5) * 1000; // Convert to ms
    this.maxRetries = config.max_retries ?? 3;
    this.timeout = (config.timeout ?? 10) * 1000; // Convert to ms

    // Create axios client
    this.client = axios.create({
      baseURL: this.apiUrl,
      headers: {
        'X-API-Key': this.apiKey,
        'Content-Type': 'application/json',
      },
      timeout: this.timeout,
    });

    // Start auto-flush timer
    this.startAutoFlush();
  }

  /**
   * Log an LLM interaction
   */
  public log(entry: Partial<LogEntry>): void {
    // Set defaults
    const logEntry: LogEntry = {
      id: entry.id || generateId(),
      timestamp_utc: entry.timestamp_utc || new Date().toISOString(),
      app_name: entry.app_name || this.appName,
      environment: entry.environment || this.environment,
      app_version: entry.app_version || this.appVersion,
      model_name: entry.model_name!,
      provider_name: entry.provider_name!,
      latency_ms: entry.latency_ms!,
      status: entry.status!,
      ...entry,
    };

    this.queue.push(logEntry);

    // Auto-flush if batch size reached
    if (this.queue.length >= this.batchSize) {
      this.flush();
    }
  }

  /**
   * Immediately send all queued logs
   */
  public async flush(): Promise<boolean> {
    if (this.queue.length === 0) {
      return true;
    }

    const logs = [...this.queue];
    this.queue = [];

    return this.sendBatch(logs);
  }

  /**
   * Send a batch of logs with retry logic
   */
  private async sendBatch(logs: LogEntry[]): Promise<boolean> {
    const payload: BatchLogRequest = { logs };

    for (let attempt = 0; attempt < this.maxRetries; attempt++) {
      try {
        const response = await this.client.post<BatchLogResponse>('/v1/logs', payload);

        if (response.status >= 200 && response.status < 300) {
          console.debug(`[LLMOps Farsi] Successfully sent ${logs.length} logs`);
          return true;
        }
      } catch (error) {
        const axiosError = error as AxiosError;
        console.warn(
          `[LLMOps Farsi] Failed to send logs (attempt ${attempt + 1}/${this.maxRetries}):`,
          axiosError.message
        );

        if (attempt < this.maxRetries - 1) {
          // Exponential backoff
          await this.sleep(Math.pow(2, attempt) * 1000);
        }
      }
    }

    console.error(
      `[LLMOps Farsi] Failed to send ${logs.length} logs after ${this.maxRetries} attempts`
    );
    return false;
  }

  /**
   * Start automatic flushing
   */
  private startAutoFlush(): void {
    this.flushTimer = setInterval(() => {
      if (this.queue.length > 0) {
        this.flush().catch((err) => {
          console.error('[LLMOps Farsi] Error in auto-flush:', err);
        });
      }
    }, this.flushInterval);
  }

  /**
   * Close the logger and flush remaining logs
   */
  public async close(): Promise<void> {
    // Stop auto-flush
    if (this.flushTimer) {
      clearInterval(this.flushTimer);
    }

    // Flush remaining logs
    await this.flush();
  }

  /**
   * Sleep utility
   */
  private sleep(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}

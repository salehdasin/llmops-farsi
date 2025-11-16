import { useEffect, useState } from 'react'
import { fetchLogs, LogEntry, LogFilters } from '../services/api'

export default function LogsView() {
  const [logs, setLogs] = useState<LogEntry[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [filters, setFilters] = useState<LogFilters>({
    page_size: 20,
  })

  useEffect(() => {
    loadLogs()
  }, [page, filters])

  const loadLogs = async () => {
    setLoading(true)
    setError(null)

    try {
      const data = await fetchLogs({ ...filters, page })
      setLogs(data.logs)
      setTotalPages(data.total_pages)
    } catch (err: any) {
      setError(err.message || 'Failed to load logs')
    } finally {
      setLoading(false)
    }
  }

  const handleFilterChange = (key: keyof LogFilters, value: string) => {
    setFilters((prev) => ({
      ...prev,
      [key]: value || undefined,
    }))
    setPage(1)
  }

  const getStatusBadge = (status: string) => {
    const className = status === 'success' ? 'success' : status === 'error' ? 'error' : 'warning'
    return <span className={`badge ${className}`}>{status}</span>
  }

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr)
    return date.toLocaleString()
  }

  if (loading && logs.length === 0) {
    return <div className="loading">Loading logs...</div>
  }

  return (
    <div>
      <div className="card">
        <h2>LLM Interaction Logs</h2>

        <div className="filters">
          <input
            type="text"
            placeholder="App Name"
            value={filters.app_name || ''}
            onChange={(e) => handleFilterChange('app_name', e.target.value)}
          />

          <select
            value={filters.environment || ''}
            onChange={(e) => handleFilterChange('environment', e.target.value)}
          >
            <option value="">All Environments</option>
            <option value="dev">Dev</option>
            <option value="staging">Staging</option>
            <option value="production">Production</option>
          </select>

          <select
            value={filters.status || ''}
            onChange={(e) => handleFilterChange('status', e.target.value)}
          >
            <option value="">All Statuses</option>
            <option value="success">Success</option>
            <option value="error">Error</option>
            <option value="timeout">Timeout</option>
            <option value="rate_limited">Rate Limited</option>
          </select>

          <input
            type="text"
            placeholder="Provider"
            value={filters.provider_name || ''}
            onChange={(e) => handleFilterChange('provider_name', e.target.value)}
          />

          <input
            type="text"
            placeholder="Tag"
            value={filters.tag || ''}
            onChange={(e) => handleFilterChange('tag', e.target.value)}
          />

          <button onClick={() => loadLogs()}>Refresh</button>
        </div>

        {error && <div className="error-message">{error}</div>}

        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>App</th>
              <th>Model</th>
              <th>Provider</th>
              <th>Status</th>
              <th>Latency</th>
              <th>Tokens</th>
              <th>Cost</th>
              <th>Preview</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log) => (
              <tr key={log.id}>
                <td style={{ fontSize: '12px', whiteSpace: 'nowrap' }}>
                  {formatDate(log.timestamp_utc)}
                </td>
                <td>
                  <strong>{log.app_name}</strong>
                  <br />
                  <small style={{ color: '#999' }}>{log.environment}</small>
                </td>
                <td>{log.model_name}</td>
                <td>{log.provider_name}</td>
                <td>{getStatusBadge(log.status)}</td>
                <td>{log.latency_ms}ms</td>
                <td>
                  {log.total_tokens ? (
                    <>
                      {log.total_tokens.toLocaleString()}
                      <br />
                      <small style={{ color: '#999' }}>
                        {log.input_tokens}/{log.output_tokens}
                      </small>
                    </>
                  ) : (
                    'N/A'
                  )}
                </td>
                <td>
                  {log.estimated_cost_usd
                    ? `$${log.estimated_cost_usd.toFixed(6)}`
                    : 'N/A'}
                </td>
                <td style={{ maxWidth: '300px', fontSize: '12px' }}>
                  {log.request_content_preview ? (
                    <div style={{ marginBottom: '4px' }}>
                      <strong>Q:</strong> {log.request_content_preview.substring(0, 100)}
                      {log.request_content_preview.length > 100 && '...'}
                    </div>
                  ) : null}
                  {log.response_content_preview ? (
                    <div style={{ color: '#666' }}>
                      <strong>A:</strong> {log.response_content_preview.substring(0, 100)}
                      {log.response_content_preview.length > 100 && '...'}
                    </div>
                  ) : null}
                  {log.error_message && (
                    <div style={{ color: '#d9534f', marginTop: '4px' }}>
                      <strong>Error:</strong> {log.error_message.substring(0, 100)}
                    </div>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {logs.length === 0 && !loading && (
          <div className="loading">No logs found</div>
        )}

        <div className="pagination">
          <button onClick={() => setPage(1)} disabled={page === 1}>
            First
          </button>
          <button onClick={() => setPage(page - 1)} disabled={page === 1}>
            Previous
          </button>
          <span style={{ padding: '8px 16px', fontSize: '14px' }}>
            Page {page} of {totalPages}
          </span>
          <button onClick={() => setPage(page + 1)} disabled={page === totalPages}>
            Next
          </button>
          <button onClick={() => setPage(totalPages)} disabled={page === totalPages}>
            Last
          </button>
        </div>
      </div>
    </div>
  )
}

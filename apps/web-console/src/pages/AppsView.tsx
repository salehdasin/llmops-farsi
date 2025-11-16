import { useEffect, useState } from 'react'
import { fetchAppMetrics, AppMetrics } from '../services/api'

export default function AppsView() {
  const [apps, setApps] = useState<AppMetrics[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [timeRange, setTimeRange] = useState('7d')

  useEffect(() => {
    loadAppMetrics()
  }, [timeRange])

  const loadAppMetrics = async () => {
    setLoading(true)
    setError(null)

    try {
      const now = new Date()
      let dateFrom: Date

      switch (timeRange) {
        case '24h':
          dateFrom = new Date(now.getTime() - 24 * 60 * 60 * 1000)
          break
        case '7d':
          dateFrom = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
          break
        case '30d':
          dateFrom = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000)
          break
        default:
          dateFrom = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
      }

      const data = await fetchAppMetrics(dateFrom.toISOString(), now.toISOString())
      setApps(data.apps)
    } catch (err: any) {
      setError(err.message || 'Failed to load app metrics')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="loading">Loading app metrics...</div>
  }

  if (error) {
    return <div className="error-message">{error}</div>
  }

  return (
    <div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2>Application Metrics</h2>
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            style={{ padding: '8px 12px', borderRadius: '4px', border: '1px solid #ddd' }}
          >
            <option value="24h">Last 24 Hours</option>
            <option value="7d">Last 7 Days</option>
            <option value="30d">Last 30 Days</option>
          </select>
        </div>
      </div>

      {apps.length === 0 ? (
        <div className="card">
          <div className="loading">No applications found</div>
        </div>
      ) : (
        apps.map((app) => (
          <div key={app.app_name} className="card">
            <h2>{app.app_name}</h2>

            <div className="metrics-grid">
              <div className="metric-card">
                <div className="label">Total Requests</div>
                <div className="value">{app.total_requests.toLocaleString()}</div>
                <div className="subtext">
                  {app.error_count.toLocaleString()} errors
                </div>
              </div>

              <div className="metric-card">
                <div className="label">Error Rate</div>
                <div className="value">{app.error_rate.toFixed(1)}%</div>
                <div className="subtext">
                  {((100 - app.error_rate)).toFixed(1)}% success
                </div>
              </div>

              <div className="metric-card">
                <div className="label">Avg Latency</div>
                <div className="value">{app.avg_latency_ms.toFixed(0)}ms</div>
                <div className="subtext">per request</div>
              </div>

              <div className="metric-card">
                <div className="label">Total Cost</div>
                <div className="value">${app.total_cost_usd.toFixed(2)}</div>
                <div className="subtext">
                  ${(app.total_cost_usd / app.total_requests).toFixed(6)} avg
                </div>
              </div>

              <div className="metric-card">
                <div className="label">Input Tokens</div>
                <div className="value">
                  {(app.total_input_tokens / 1000).toFixed(1)}K
                </div>
                <div className="subtext">
                  {(app.total_input_tokens / app.total_requests).toFixed(0)} avg
                </div>
              </div>

              <div className="metric-card">
                <div className="label">Output Tokens</div>
                <div className="value">
                  {(app.total_output_tokens / 1000).toFixed(1)}K
                </div>
                <div className="subtext">
                  {(app.total_output_tokens / app.total_requests).toFixed(0)} avg
                </div>
              </div>
            </div>
          </div>
        ))
      )}
    </div>
  )
}

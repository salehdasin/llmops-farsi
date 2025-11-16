import { useEffect, useState } from 'react'
import { fetchMetricsOverview, MetricsOverview } from '../services/api'

export default function Dashboard() {
  const [metrics, setMetrics] = useState<MetricsOverview | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [timeRange, setTimeRange] = useState('24h')

  useEffect(() => {
    loadMetrics()
  }, [timeRange])

  const loadMetrics = async () => {
    setLoading(true)
    setError(null)

    try {
      const now = new Date()
      let dateFrom: Date

      switch (timeRange) {
        case '1h':
          dateFrom = new Date(now.getTime() - 60 * 60 * 1000)
          break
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
          dateFrom = new Date(now.getTime() - 24 * 60 * 60 * 1000)
      }

      const data = await fetchMetricsOverview(
        dateFrom.toISOString(),
        now.toISOString()
      )
      setMetrics(data)
    } catch (err: any) {
      setError(err.message || 'Failed to load metrics')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="loading">Loading metrics...</div>
  }

  if (error) {
    return <div className="error-message">{error}</div>
  }

  if (!metrics) {
    return <div className="loading">No data available</div>
  }

  return (
    <div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2>Overview Metrics</h2>
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            style={{ padding: '8px 12px', borderRadius: '4px', border: '1px solid #ddd' }}
          >
            <option value="1h">Last Hour</option>
            <option value="24h">Last 24 Hours</option>
            <option value="7d">Last 7 Days</option>
            <option value="30d">Last 30 Days</option>
          </select>
        </div>
      </div>

      <div className="metrics-grid">
        <div className="metric-card">
          <div className="label">Total Requests</div>
          <div className="value">{metrics.total_requests.toLocaleString()}</div>
          <div className="subtext">
            {metrics.success_count.toLocaleString()} successful
          </div>
        </div>

        <div className="metric-card">
          <div className="label">Success Rate</div>
          <div className="value">{metrics.success_rate.toFixed(1)}%</div>
          <div className="subtext">
            {metrics.error_count.toLocaleString()} errors
          </div>
        </div>

        <div className="metric-card">
          <div className="label">Avg Latency</div>
          <div className="value">{metrics.avg_latency_ms.toFixed(0)}ms</div>
          <div className="subtext">
            p95: {metrics.p95_latency_ms?.toFixed(0) || 'N/A'}ms
          </div>
        </div>

        <div className="metric-card">
          <div className="label">Total Cost</div>
          <div className="value">${metrics.total_cost_usd.toFixed(2)}</div>
          <div className="subtext">
            {(metrics.total_input_tokens + metrics.total_output_tokens).toLocaleString()} tokens
          </div>
        </div>
      </div>

      <div className="card">
        <h2>By Provider</h2>
        <table>
          <thead>
            <tr>
              <th>Provider</th>
              <th>Requests</th>
              <th>Total Cost</th>
              <th>Avg Cost/Request</th>
            </tr>
          </thead>
          <tbody>
            {metrics.by_provider.map((provider) => (
              <tr key={provider.provider_name}>
                <td><strong>{provider.provider_name}</strong></td>
                <td>{provider.request_count.toLocaleString()}</td>
                <td>${provider.total_cost.toFixed(4)}</td>
                <td>${(provider.total_cost / provider.request_count).toFixed(6)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h2>By Model</h2>
        <table>
          <thead>
            <tr>
              <th>Model</th>
              <th>Requests</th>
              <th>Total Cost</th>
              <th>Avg Latency</th>
            </tr>
          </thead>
          <tbody>
            {metrics.by_model.map((model) => (
              <tr key={model.model_name}>
                <td><strong>{model.model_name}</strong></td>
                <td>{model.request_count.toLocaleString()}</td>
                <td>${model.total_cost.toFixed(4)}</td>
                <td>{model.avg_latency_ms.toFixed(0)}ms</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

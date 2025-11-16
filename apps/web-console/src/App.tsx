import { useState } from 'react'
import Dashboard from './pages/Dashboard'
import LogsView from './pages/LogsView'
import AppsView from './pages/AppsView'

type View = 'dashboard' | 'logs' | 'apps'

function App() {
  const [currentView, setCurrentView] = useState<View>('dashboard')

  return (
    <div className="container">
      <div className="header">
        <h1>🚀 LLMOps Farsi</h1>
        <p>Lightweight observability for LLM applications</p>
      </div>

      <nav className="nav">
        <button
          className={currentView === 'dashboard' ? 'active' : ''}
          onClick={() => setCurrentView('dashboard')}
        >
          📊 Dashboard
        </button>
        <button
          className={currentView === 'logs' ? 'active' : ''}
          onClick={() => setCurrentView('logs')}
        >
          📋 Logs
        </button>
        <button
          className={currentView === 'apps' ? 'active' : ''}
          onClick={() => setCurrentView('apps')}
        >
          📱 Apps
        </button>
      </nav>

      {currentView === 'dashboard' && <Dashboard />}
      {currentView === 'logs' && <LogsView />}
      {currentView === 'apps' && <AppsView />}
    </div>
  )
}

export default App

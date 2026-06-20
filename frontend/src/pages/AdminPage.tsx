import { useHealth, useAdminStats } from '../hooks/useAdmin'
import { useNavigate } from 'react-router-dom'

function StatCardSkeleton() {
  return (
    <div className="glass-panel p-4 animate-pulse">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gray-700" />
        <div className="space-y-2">
          <div className="h-3 w-20 bg-gray-700 rounded" />
          <div className="h-5 w-16 bg-gray-700 rounded" />
        </div>
      </div>
    </div>
  )
}

export default function AdminPage() {
  const { data: health, isLoading: healthLoading, isError: healthError } = useHealth()
  const { data: stats, isLoading: statsLoading, isError: statsError } = useAdminStats()
  const navigate = useNavigate()

  if (healthLoading || statsLoading) {
    return (
      <div className="flex-1 h-screen overflow-y-auto p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => <StatCardSkeleton key={i} />)}
        </div>
      </div>
    )
  }

  if (healthError || statsError) {
    return (
      <div className="flex-1 h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 rounded-2xl bg-red-500/20 border border-red-500/30 flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-gray-300 mb-2">Unable to load dashboard</h3>
          <p className="text-sm text-gray-500 mb-4">The backend service may be unavailable.</p>
          <button onClick={() => window.location.reload()} className="btn-primary text-xs">
            Retry
          </button>
        </div>
      </div>
    )
  }

  const statCards = [
    {
      label: 'Total Conversations',
      value: stats?.total_conversations ?? 0,
      icon: 'M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z',
      color: 'text-blue-400 bg-blue-500/10',
    },
    {
      label: 'Active Sessions',
      value: stats?.active_sessions ?? 0,
      icon: 'M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z',
      color: 'text-green-400 bg-green-500/10',
    },
    {
      label: 'LLM Model',
      value: health?.model ?? 'N/A',
      icon: 'M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z',
      color: 'text-purple-400 bg-purple-500/10',
    },
    {
      label: 'System Status',
      value: health?.status ?? 'unknown',
      icon: 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z',
      color: health?.status === 'healthy' ? 'text-emerald-400 bg-emerald-500/10' : 'text-red-400 bg-red-500/10',
    },
  ]

  return (
    <div className="flex-1 h-screen overflow-y-auto">
      <header className="border-b border-gray-800 bg-gray-900/50 px-6 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-gray-100">Admin Dashboard</h2>
            <p className="text-xs text-gray-500">System analytics and monitoring</p>
          </div>
          <button
            onClick={() => navigate('/')}
            className="text-xs text-gray-500 hover:text-gray-300 transition-colors"
          >
            Back to Chat
          </button>
        </div>
      </header>

      <div className="p-6 space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {statCards.map((card) => (
            <div key={card.label} className="glass-panel p-4">
              <div className="flex items-center gap-3">
                <div className={`w-10 h-10 rounded-xl ${card.color} flex items-center justify-center`}>
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d={card.icon} />
                  </svg>
                </div>
                <div>
                  <p className="text-xs text-gray-500">{card.label}</p>
                  <p className="text-lg font-semibold text-gray-100">{card.value}</p>
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="glass-panel p-4">
            <h3 className="text-sm font-semibold text-gray-300 mb-3">Knowledge Bases</h3>
            <div className="space-y-2">
              {(health?.knowledge_bases ?? []).length > 0 ? (
                health?.knowledge_bases.map((kb) => (
                  <div key={kb} className="flex items-center gap-2 p-2 bg-gray-800/50 rounded-lg">
                    <div className="w-2 h-2 rounded-full bg-green-500" />
                    <span className="text-sm text-gray-300 capitalize">{kb}</span>
                  </div>
                ))
              ) : (
                <p className="text-sm text-gray-500">No knowledge bases loaded</p>
              )}
            </div>
          </div>

          <div className="glass-panel p-4">
            <h3 className="text-sm font-semibold text-gray-300 mb-3">Active Sessions</h3>
            <div className="space-y-2">
              {(stats?.sessions ?? []).length > 0 ? (
                stats?.sessions.map((sid) => (
                  <div key={sid} className="flex items-center gap-2 p-2 bg-gray-800/50 rounded-lg">
                    <div className="w-2 h-2 rounded-full bg-green-500" />
                    <span className="text-sm text-gray-300 font-mono text-xs">{sid}</span>
                  </div>
                ))
              ) : (
                <p className="text-sm text-gray-500">No active sessions</p>
              )}
            </div>
          </div>
        </div>

        <div className="glass-panel p-4">
          <h3 className="text-sm font-semibold text-gray-300 mb-3">Quick Actions</h3>
          <div className="flex flex-wrap gap-3">
            <button onClick={() => navigate('/')} className="btn-primary text-xs">
              Open Chat
            </button>
            <button
              onClick={() => window.location.reload()}
              className="px-4 py-2 bg-gray-800 hover:bg-gray-700 text-gray-300 text-xs rounded-xl border border-gray-700 transition-all"
            >
              Refresh Data
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

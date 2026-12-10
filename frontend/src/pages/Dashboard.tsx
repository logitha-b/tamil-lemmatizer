import React, { useEffect, useState } from 'react'
import { getStatistics } from '../services/api'
import { Activity, BookOpen, GitBranch, TrendingUp } from 'lucide-react'

interface Stats {
  total_lemmatizations?: number
  active_rules?: number
  dictionary_entries?: number
  average_confidence?: number
}

const StatCard: React.FC<{ icon: React.ElementType; label: string; value: string | number }> = ({
  icon: Icon,
  label,
  value,
}) => (
  <div className="bg-white rounded-xl shadow-sm p-6 border">
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm text-gray-500 mb-1">{label}</p>
        <p className="text-2xl font-bold text-gray-900">{value}</p>
      </div>
      <div className="w-12 h-12 rounded-full bg-primary-50 flex items-center justify-center">
        <Icon size={24} className="text-primary-600" aria-hidden="true" />
      </div>
    </div>
  </div>
)

export const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<Stats | null>(null)

  useEffect(() => {
    getStatistics().then((s: Stats) => setStats(s)).catch(console.error)
  }, [])

  if (!stats) {
    return (
      <div className="flex items-center justify-center h-64">
        <p className="text-gray-500">Loading...</p>
      </div>
    )
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Dashboard</h1>
      <p className="text-gray-600 mb-8 font-tamil">
        Adaptive Evolutionary Tamil Lemmatization Network
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard
          icon={Activity}
          label="Total Lemmatizations"
          value={(stats.total_lemmatizations ?? 0).toLocaleString()}
        />
        <StatCard
          icon={GitBranch}
          label="Active Rules"
          value={stats.active_rules ?? 0}
        />
        <StatCard
          icon={BookOpen}
          label="Dictionary Entries"
          value={(stats.dictionary_entries ?? 0).toLocaleString()}
        />
        <StatCard
          icon={TrendingUp}
          label="Avg Confidence"
          value={`${Math.round((stats.average_confidence ?? 0) * 100)}%`}
        />
      </div>

      <div className="bg-white rounded-xl shadow-sm border p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">Quick Start</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <a
            href="/lemmatize"
            className="flex items-center gap-3 p-4 border rounded-lg hover:bg-gray-50 transition-colors"
          >
            <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center">
              <Activity size={20} className="text-primary-700" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-800">Lemmatize a Word</h3>
              <p className="text-sm text-gray-600">Get lemma with full explanation</p>
            </div>
          </a>

          <a
            href="/rules"
            className="flex items-center gap-3 p-4 border rounded-lg hover:bg-gray-50 transition-colors"
          >
            <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center">
              <GitBranch size={20} className="text-primary-700" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-800">Manage Rules</h3>
              <p className="text-sm text-gray-600">View and edit transformation rules</p>
            </div>
          </a>
        </div>
      </div>
    </div>
  )
}

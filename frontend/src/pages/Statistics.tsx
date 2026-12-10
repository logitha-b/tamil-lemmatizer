import React, { useEffect, useState } from 'react'
import { getStatistics } from '../services/api'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

interface Stats {
  total_lemmatizations?: number
  average_confidence?: number
  active_rules?: number
  dictionary_entries?: number
}

interface ChartItem {
  name: string
  value: number
}

export const Statistics: React.FC = () => {
  const [stats, setStats] = useState<Stats | null>(null)

  useEffect(() => {
    getStatistics().then((s: Stats) => setStats(s)).catch(console.error)
  }, [])

  if (!stats) return <p className="text-gray-500">Loading statistics...</p>

  const chartData: ChartItem[] = [
    { name: 'Lemmatizations', value: stats.total_lemmatizations ?? 0 },
    { name: 'Active Rules', value: stats.active_rules ?? 0 },
    { name: 'Dictionary (÷100)', value: Math.floor((stats.dictionary_entries ?? 0) / 100) },
  ]

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Statistics</h1>
      <p className="text-gray-600 mb-6">System-wide metrics and performance</p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        <div className="bg-white rounded-xl shadow-sm border p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-1">Total Lemmatizations</h3>
          <p className="text-3xl font-bold text-primary-600">
            {(stats.total_lemmatizations ?? 0).toLocaleString()}
          </p>
        </div>

        <div className="bg-white rounded-xl shadow-sm border p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-1">Average Confidence</h3>
          <p className="text-3xl font-bold text-green-600">
            {Math.round((stats.average_confidence ?? 0) * 100)}%
          </p>
        </div>

        <div className="bg-white rounded-xl shadow-sm border p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-1">Active Rules</h3>
          <p className="text-3xl font-bold text-blue-600">{stats.active_rules ?? 0}</p>
        </div>

        <div className="bg-white rounded-xl shadow-sm border p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-1">Dictionary Entries</h3>
          <p className="text-3xl font-bold text-purple-600">
            {(stats.dictionary_entries ?? 0).toLocaleString()}
          </p>
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-sm border p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Overview</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="value" fill="#0ea5e9" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

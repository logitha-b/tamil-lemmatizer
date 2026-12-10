import React, { useEffect, useState } from 'react'
import { getRules } from '../services/api'
import type { TransformationRule } from '../types'
import { ConfidenceBar } from '../components/ConfidenceBar'
import { CheckCircle, XCircle } from 'lucide-react'

export const Rules: React.FC = () => {
  const [rules, setRules] = useState<TransformationRule[]>([])
  const [loading, setLoading] = useState(true)
  const [typeFilter, setTypeFilter] = useState('')

  useEffect(() => {
    getRules({ active_only: false, limit: 200 })
      .then(setRules)
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const ruleTypes = [...new Set(rules.map((r) => r.rule_type))].sort()
  const filtered = typeFilter ? rules.filter((r) => r.rule_type === typeFilter) : rules

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Rule Explorer</h1>
      <p className="text-gray-600 mb-6">Browse all transformation rules with confidence scores</p>

      <div className="flex items-center gap-4 mb-6">
        <label htmlFor="rule-type-filter" className="text-sm font-medium text-gray-700">
          Filter by type:
        </label>
        <select
          id="rule-type-filter"
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
          className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
        >
          <option value="">All types</option>
          {ruleTypes.map((t) => (
            <option key={t} value={t}>{t}</option>
          ))}
        </select>
        <span className="text-sm text-gray-500">
          Showing {filtered.length} of {rules.length} rules
        </span>
      </div>

      {loading ? (
        <p className="text-gray-500">Loading rules...</p>
      ) : (
        <div className="bg-white rounded-xl shadow-sm border overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Name</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Type</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Pattern</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Replacement</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Confidence</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Success/Fail</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Active</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((rule) => (
                <tr key={rule.id} className="border-b last:border-0 hover:bg-gray-50">
                  <td className="px-4 py-3 font-medium text-gray-800">{rule.rule_name}</td>
                  <td className="px-4 py-3">
                    <span className="bg-blue-50 text-blue-700 text-xs px-2 py-0.5 rounded">
                      {rule.rule_type}
                    </span>
                  </td>
                  <td className="px-4 py-3 font-mono text-xs text-gray-600 font-tamil">{rule.pattern}</td>
                  <td className="px-4 py-3 font-mono text-xs font-tamil">{rule.replacement || '∅'}</td>
                  <td className="px-4 py-3 w-32">
                    <ConfidenceBar value={rule.confidence_score} size="sm" />
                  </td>
                  <td className="px-4 py-3 text-xs text-gray-600">
                    <span className="text-green-600">{rule.success_count}✓</span>
                    {' / '}
                    <span className="text-red-400">{rule.failure_count}✗</span>
                  </td>
                  <td className="px-4 py-3">
                    {rule.active
                      ? <CheckCircle size={16} className="text-green-500" aria-label="Active" />
                      : <XCircle size={16} className="text-gray-300" aria-label="Inactive" />
                    }
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

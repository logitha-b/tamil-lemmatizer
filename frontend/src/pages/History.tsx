import React, { useEffect, useState } from 'react'
import { getHistory } from '../services/api'
import { ConfidenceBar } from '../components/ConfidenceBar'
import { Search } from 'lucide-react'

interface HistoryEntry {
  id: string
  original_word: string
  predicted_lemma: string
  confidence_score: number
  timestamp: string
}

export const History: React.FC = () => {
  const [records, setRecords] = useState<HistoryEntry[]>([])
  const [wordFilter, setWordFilter] = useState('')
  const [loading, setLoading] = useState(true)

  const fetchHistory = (word?: string) => {
    setLoading(true)
    getHistory(word, 100)
      .then((data: HistoryEntry[]) => setRecords(data))
      .catch(console.error)
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchHistory()
  }, [])

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    fetchHistory(wordFilter || undefined)
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Lemmatization History</h1>
      <p className="text-gray-600 mb-6">Browse past predictions</p>

      <form onSubmit={handleSearch} className="flex gap-3 mb-6">
        <input
          type="text"
          value={wordFilter}
          onChange={(e) => setWordFilter(e.target.value)}
          placeholder="Filter by word..."
          className="flex-1 max-w-xs px-4 py-2 border border-gray-300 rounded-lg font-tamil"
          aria-label="Filter history by word"
        />
        <button
          type="submit"
          className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 flex items-center gap-2"
        >
          <Search size={16} />
          Filter
        </button>
        <button
          type="button"
          onClick={() => { setWordFilter(''); fetchHistory() }}
          className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 text-sm"
        >
          Clear
        </button>
      </form>

      {loading ? (
        <p className="text-gray-500">Loading...</p>
      ) : (
        <div className="bg-white rounded-xl shadow-sm border overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Original</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Lemma</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Confidence</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Time</th>
              </tr>
            </thead>
            <tbody>
              {records.map((r) => (
                <tr key={r.id} className="border-b last:border-0 hover:bg-gray-50">
                  <td className="px-4 py-3 font-tamil font-medium">{r.original_word}</td>
                  <td className="px-4 py-3 font-tamil text-primary-700 font-semibold">{r.predicted_lemma}</td>
                  <td className="px-4 py-3 w-36">
                    <ConfidenceBar value={r.confidence_score} size="sm" />
                  </td>
                  <td className="px-4 py-3 text-xs text-gray-500">
                    {new Date(r.timestamp).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {records.length === 0 && (
            <div className="py-12 text-center text-gray-400">No history records found</div>
          )}
        </div>
      )}
    </div>
  )
}

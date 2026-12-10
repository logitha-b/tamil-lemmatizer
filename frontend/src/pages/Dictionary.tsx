import React, { useState } from 'react'
import { verifyWord, searchDictionary } from '../services/api'
import { Search, CheckCircle, XCircle } from 'lucide-react'

interface DictionaryEntry {
  id: string
  lemma: string
  word: string
  part_of_speech: string | null
  meaning: string | null
  source_repository: string | null
  confidence: number
}

interface VerifyResult {
  is_verified: boolean
  match_type: string | null
  matched_lemma: string | null
  confidence: number
}

export const Dictionary: React.FC = () => {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<DictionaryEntry[]>([])
  const [verification, setVerification] = useState<VerifyResult | null>(null)
  const [loading, setLoading] = useState(false)

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!query.trim()) return
    setLoading(true)
    try {
      const [searchResults, verifyResult] = await Promise.all([
        searchDictionary(query.trim()) as Promise<DictionaryEntry[]>,
        verifyWord(query.trim()) as Promise<VerifyResult>,
      ])
      setResults(searchResults)
      setVerification(verifyResult)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Dictionary Explorer</h1>
      <p className="text-gray-600 mb-6">Verify words against the Tamil dictionary</p>

      <form onSubmit={handleSearch} className="flex gap-3 mb-6">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter a Tamil word..."
          className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 font-tamil"
          aria-label="Dictionary search"
        />
        <button
          type="submit"
          disabled={loading}
          className="px-5 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 flex items-center gap-2"
        >
          <Search size={18} />
          Search
        </button>
      </form>

      {verification && (
        <div
          className={`flex items-center gap-3 p-4 rounded-xl mb-6 ${
            verification.is_verified
              ? 'bg-green-50 border border-green-200'
              : 'bg-gray-50 border border-gray-200'
          }`}
        >
          {verification.is_verified
            ? <CheckCircle size={20} className="text-green-600" aria-hidden="true" />
            : <XCircle size={20} className="text-gray-400" aria-hidden="true" />
          }
          <div>
            <span className="font-semibold font-tamil">{query}</span>
            {verification.is_verified ? (
              <span className="text-sm text-green-700 ml-2">
                Verified ({verification.match_type}) — Matched lemma:{' '}
                <strong className="font-tamil">{verification.matched_lemma}</strong>
              </span>
            ) : (
              <span className="text-sm text-gray-600 ml-2">Not found in dictionary</span>
            )}
          </div>
        </div>
      )}

      {results.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm border overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Lemma</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Word</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">POS</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Meaning</th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Source</th>
              </tr>
            </thead>
            <tbody>
              {results.map((entry) => (
                <tr key={entry.id} className="border-b last:border-0 hover:bg-gray-50">
                  <td className="px-4 py-3 font-tamil font-semibold text-primary-700">{entry.lemma}</td>
                  <td className="px-4 py-3 font-tamil">{entry.word}</td>
                  <td className="px-4 py-3">
                    {entry.part_of_speech && (
                      <span className="text-xs bg-blue-50 text-blue-700 px-2 py-0.5 rounded">
                        {entry.part_of_speech}
                      </span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-gray-600 max-w-xs truncate">{entry.meaning ?? '—'}</td>
                  <td className="px-4 py-3 text-xs text-gray-500">{entry.source_repository ?? '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

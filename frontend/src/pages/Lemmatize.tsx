import React, { useState } from 'react'
import { lemmatizeWord } from '../services/api'
import type { LemmatizeResponse } from '../types'
import { CandidateList } from '../components/CandidateList'
import { ExplanationPanel } from '../components/ExplanationPanel'
import { ConfidenceBar } from '../components/ConfidenceBar'
import { Sparkles, Loader2 } from 'lucide-react'

export const Lemmatize: React.FC = () => {
  const [word, setWord] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<LemmatizeResponse | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!word.trim()) return

    setLoading(true)
    try {
      const data = await lemmatizeWord(word.trim(), undefined, true)
      setResult(data)
    } catch (err) {
      console.error(err)
      alert('Lemmatization failed. Check console for details.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-5xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Lemmatize Word</h1>
      <p className="text-gray-600 mb-6">
        Enter a Tamil word to discover its lemma with full transformation details
      </p>

      <form onSubmit={handleSubmit} className="mb-8">
        <div className="flex gap-3">
          <input
            type="text"
            value={word}
            onChange={(e) => setWord(e.target.value)}
            placeholder="Enter a Tamil word (e.g., மரங்கள்)"
            className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent font-tamil text-lg"
            disabled={loading}
            aria-label="Tamil word input"
          />
          <button
            type="submit"
            disabled={loading || !word.trim()}
            className="px-6 py-3 bg-primary-600 text-white rounded-lg font-medium hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
          >
            {loading ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Sparkles size={18} />
                Lemmatize
              </>
            )}
          </button>
        </div>
      </form>

      {result && (
        <div className="space-y-6">
          <div className="bg-gradient-to-r from-primary-50 to-primary-100 rounded-xl p-6 border border-primary-200">
            <div className="flex items-center justify-between mb-3">
              <div>
                <p className="text-sm text-gray-600 mb-1">Lemma</p>
                <p className="text-3xl font-bold font-tamil text-primary-800">{result.lemma}</p>
              </div>
              <div className="text-right">
                <p className="text-xs text-gray-500 mb-1">Execution Time</p>
                <p className="text-sm font-medium text-gray-700">
                  {result.execution_time_ms.toFixed(2)} ms
                </p>
              </div>
            </div>
            <ConfidenceBar value={result.confidence} label="Confidence" />
          </div>

          {result.all_candidates.length > 0 && (
            <div>
              <h3 className="text-lg font-semibold text-gray-800 mb-3">
                Candidates ({result.all_candidates.length})
              </h3>
              <CandidateList candidates={result.all_candidates} bestLemma={result.lemma} />
            </div>
          )}

          {result.explanation && <ExplanationPanel explanation={result.explanation} />}
        </div>
      )}
    </div>
  )
}

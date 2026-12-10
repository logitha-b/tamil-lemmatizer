import React, { useState } from 'react'
import { lemmatizeSentence } from '../services/api'
import type { SentenceLemmatizeResponse } from '../types'
import { Sparkles, Loader2 } from 'lucide-react'
import { ConfidenceBar } from '../components/ConfidenceBar'

export const Sentence: React.FC = () => {
  const [sentence, setSentence] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<SentenceLemmatizeResponse | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!sentence.trim()) return

    setLoading(true)
    try {
      const data = await lemmatizeSentence(sentence.trim())
      setResult(data)
    } catch (err) {
      console.error(err)
      alert('Sentence lemmatization failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-5xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Sentence Lemmatizer</h1>
      <p className="text-gray-600 mb-6">Lemmatize all tokens in a Tamil sentence</p>

      <form onSubmit={handleSubmit} className="mb-8">
        <textarea
          value={sentence}
          onChange={(e) => setSentence(e.target.value)}
          placeholder="Enter a Tamil sentence..."
          rows={4}
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent font-tamil text-lg resize-none"
          disabled={loading}
          aria-label="Tamil sentence input"
        />
        <button
          type="submit"
          disabled={loading || !sentence.trim()}
          className="mt-3 px-6 py-3 bg-primary-600 text-white rounded-lg font-medium hover:bg-primary-700 disabled:opacity-50 flex items-center gap-2"
        >
          {loading ? (
            <>
              <Loader2 size={18} className="animate-spin" />
              Processing...
            </>
          ) : (
            <>
              <Sparkles size={18} />
              Lemmatize Sentence
            </>
          )}
        </button>
      </form>

      {result && (
        <div className="space-y-4">
          <div className="bg-white border rounded-xl shadow-sm p-5">
            <p className="text-xs text-gray-500 mb-2">
              Execution Time: {result.execution_time_ms.toFixed(2)} ms
            </p>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b">
                  <tr>
                    <th className="py-2 px-3 text-xs font-semibold text-gray-500 uppercase">Pos</th>
                    <th className="py-2 px-3 text-xs font-semibold text-gray-500 uppercase">Token</th>
                    <th className="py-2 px-3 text-xs font-semibold text-gray-500 uppercase">Lemma</th>
                    <th className="py-2 px-3 text-xs font-semibold text-gray-500 uppercase">Confidence</th>
                  </tr>
                </thead>
                <tbody>
                  {result.tokens.map((t, i) => (
                    <tr key={i} className="border-b last:border-0">
                      <td className="py-2 px-3 text-gray-600">{t.position}</td>
                      <td className="py-2 px-3 font-tamil font-medium">{t.token}</td>
                      <td className="py-2 px-3 font-tamil text-primary-700 font-semibold">{t.lemma}</td>
                      <td className="py-2 px-3">
                        <div className="w-24">
                          <ConfidenceBar value={t.confidence} size="sm" />
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

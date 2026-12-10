import React, { useState } from 'react'
import { submitFeedback } from '../services/api'
import { CheckCircle, Loader2 } from 'lucide-react'

interface FeedbackForm {
  original_word: string
  predicted_lemma: string
  correct_lemma: string
  notes: string
}

export const Feedback: React.FC = () => {
  const [form, setForm] = useState<FeedbackForm>({
    original_word: '',
    predicted_lemma: '',
    correct_lemma: '',
    notes: '',
  })
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)

  const handleChange =
    (field: keyof FeedbackForm) =>
    (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) =>
      setForm((prev) => ({ ...prev, [field]: e.target.value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!form.original_word || !form.correct_lemma) return
    setLoading(true)
    setSuccess(false)
    try {
      await submitFeedback(form)
      setSuccess(true)
      setForm({ original_word: '', predicted_lemma: '', correct_lemma: '', notes: '' })
    } catch (err: unknown) {
      const e = err as { response?: { data?: { detail?: string } } }
      alert(e.response?.data?.detail ?? 'Feedback submission failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Submit Feedback</h1>
      <p className="text-gray-600 mb-6">
        Correct a lemmatization prediction to help improve the model
      </p>

      {success && (
        <div className="flex items-center gap-2 bg-green-50 border border-green-200 text-green-700
                        px-4 py-3 rounded-lg mb-6">
          <CheckCircle size={18} />
          Feedback submitted. Thank you for improving AETLN!
        </div>
      )}

      <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-sm border p-6 space-y-4">
        <div>
          <label htmlFor="original_word" className="block text-sm font-medium text-gray-700 mb-1">
            Original Word *
          </label>
          <input
            id="original_word"
            type="text"
            value={form.original_word}
            onChange={handleChange('original_word')}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg font-tamil
                       focus:ring-2 focus:ring-primary-500"
            required
          />
        </div>

        <div>
          <label htmlFor="predicted_lemma" className="block text-sm font-medium text-gray-700 mb-1">
            Predicted Lemma (what the system said)
          </label>
          <input
            id="predicted_lemma"
            type="text"
            value={form.predicted_lemma}
            onChange={handleChange('predicted_lemma')}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg font-tamil
                       focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div>
          <label htmlFor="correct_lemma" className="block text-sm font-medium text-gray-700 mb-1">
            Correct Lemma *
          </label>
          <input
            id="correct_lemma"
            type="text"
            value={form.correct_lemma}
            onChange={handleChange('correct_lemma')}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg font-tamil
                       focus:ring-2 focus:ring-primary-500"
            required
          />
        </div>

        <div>
          <label htmlFor="notes" className="block text-sm font-medium text-gray-700 mb-1">
            Notes (optional)
          </label>
          <textarea
            id="notes"
            value={form.notes}
            onChange={handleChange('notes')}
            rows={3}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg text-sm resize-none
                       focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <button
          type="submit"
          disabled={loading || !form.original_word || !form.correct_lemma}
          className="w-full py-3 bg-primary-600 text-white rounded-lg font-medium
                     hover:bg-primary-700 disabled:opacity-50 flex items-center justify-center gap-2"
        >
          {loading
            ? <><Loader2 size={16} className="animate-spin" /> Submitting...</>
            : 'Submit Feedback'}
        </button>
      </form>
    </div>
  )
}

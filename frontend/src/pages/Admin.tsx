import React, { useState } from 'react'
import { runTraining, runEvaluation } from '../services/api'
import type { EvaluationReport } from '../types'
import { Loader2, PlayCircle, FlaskConical } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts'

interface TrainingResult {
  rules_created: number
  rules_retired: number
  rules_promoted: number
  execution_time_ms: number
}

interface MetricBar {
  name: string
  value: number
}

export const Admin: React.FC = () => {
  const [trainLoading, setTrainLoading] = useState(false)
  const [trainResult, setTrainResult] = useState<TrainingResult | null>(null)
  const [evalLoading, setEvalLoading] = useState(false)
  const [evalReport, setEvalReport] = useState<EvaluationReport | null>(null)
  const [evalInput, setEvalInput] = useState(
    'மரங்கள்\tமரம்\nபடித்தான்\tபடி\nவருகிறான்\tவா'
  )

  const handleTrain = async () => {
    setTrainLoading(true)
    try {
      const result = await runTraining('all', 100) as TrainingResult
      setTrainResult(result)
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Training failed'
      alert(msg)
    } finally {
      setTrainLoading(false)
    }
  }

  const handleEvaluate = async () => {
    const lines = evalInput.trim().split('\n').filter(Boolean)
    const samples = lines.map((line) => {
      const [word, expected_lemma] = line.split('\t')
      return { word: (word ?? '').trim(), expected_lemma: (expected_lemma ?? word ?? '').trim() }
    })
    if (!samples.length) return

    setEvalLoading(true)
    try {
      const report = await runEvaluation(samples)
      setEvalReport(report)
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Evaluation failed'
      alert(msg)
    } finally {
      setEvalLoading(false)
    }
  }

  const metricChartData: MetricBar[] = evalReport
    ? [
        { name: 'Accuracy', value: evalReport.accuracy },
        { name: 'Precision', value: evalReport.precision },
        { name: 'Recall', value: evalReport.recall },
        { name: 'F1', value: evalReport.f1_score },
        { name: 'Rev. Val.', value: evalReport.reverse_validation_accuracy },
        { name: 'Rule Cov.', value: evalReport.rule_coverage },
        { name: 'Dict Cov.', value: evalReport.dictionary_coverage },
      ]
    : []

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Admin Panel</h1>
        <p className="text-gray-600">Run training cycles, evaluate performance, manage the system</p>
      </div>

      {/* Training */}
      <section className="bg-white rounded-xl shadow-sm border p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-3 flex items-center gap-2">
          <PlayCircle size={22} className="text-primary-600" />
          Training Pipeline
        </h2>
        <p className="text-sm text-gray-600 mb-4">
          Runs one incremental training cycle: processes unreviewed feedback, discovers new rules,
          promotes high-confidence rules and retires weak ones.
        </p>
        <button
          onClick={handleTrain}
          disabled={trainLoading}
          className="px-5 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700
                     disabled:opacity-50 flex items-center gap-2"
        >
          {trainLoading
            ? <><Loader2 size={16} className="animate-spin" /> Running...</>
            : 'Run Training'}
        </button>

        {trainResult && (
          <div className="mt-4 grid grid-cols-2 sm:grid-cols-4 gap-4">
            {(
              [
                ['Rules Created', trainResult.rules_created],
                ['Rules Retired', trainResult.rules_retired],
                ['Rules Promoted', trainResult.rules_promoted],
                ['Time (ms)', trainResult.execution_time_ms?.toFixed(1)],
              ] as [string, string | number][]
            ).map(([label, val]) => (
              <div key={label} className="bg-gray-50 rounded-lg p-3 text-center">
                <p className="text-xs text-gray-500">{label}</p>
                <p className="text-xl font-bold text-primary-700">{val}</p>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Evaluation */}
      <section className="bg-white rounded-xl shadow-sm border p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-3 flex items-center gap-2">
          <FlaskConical size={22} className="text-primary-600" />
          Evaluation &amp; Benchmarking
        </h2>
        <p className="text-sm text-gray-600 mb-4">
          Enter tab-separated pairs: <code>word⇥expected_lemma</code> (one per line)
        </p>
        <textarea
          value={evalInput}
          onChange={(e) => setEvalInput(e.target.value)}
          rows={6}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg font-tamil text-sm
                     focus:ring-2 focus:ring-primary-500 resize-y mb-3"
          aria-label="Evaluation samples"
        />
        <button
          onClick={handleEvaluate}
          disabled={evalLoading}
          className="px-5 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700
                     disabled:opacity-50 flex items-center gap-2"
        >
          {evalLoading
            ? <><Loader2 size={16} className="animate-spin" /> Evaluating...</>
            : 'Run Evaluation'}
        </button>

        {evalReport && (
          <div className="mt-6 space-y-4">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              {(
                [
                  ['Total Samples', evalReport.total_samples],
                  ['Accuracy', `${(evalReport.accuracy * 100).toFixed(1)}%`],
                  ['F1 Score', evalReport.f1_score.toFixed(3)],
                  ['Avg Time (ms)', evalReport.average_execution_time_ms.toFixed(1)],
                ] as [string, string | number][]
              ).map(([label, val]) => (
                <div key={label} className="bg-gray-50 rounded-lg p-3 text-center">
                  <p className="text-xs text-gray-500">{label}</p>
                  <p className="text-xl font-bold text-primary-700">{val}</p>
                </div>
              ))}
            </div>

            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={metricChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 1]} tickFormatter={(v: number) => `${(v * 100).toFixed(0)}%`} />
                <Tooltip formatter={(v: number) => `${(v * 100).toFixed(1)}%`} />
                <Bar dataKey="value" fill="#0ea5e9" />
              </BarChart>
            </ResponsiveContainer>

            {evalReport.detailed_results.length > 0 && (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50 border-b">
                    <tr>
                      <th className="px-3 py-2 text-left text-xs text-gray-500">Word</th>
                      <th className="px-3 py-2 text-left text-xs text-gray-500">Expected</th>
                      <th className="px-3 py-2 text-left text-xs text-gray-500">Predicted</th>
                      <th className="px-3 py-2 text-left text-xs text-gray-500">Correct</th>
                    </tr>
                  </thead>
                  <tbody>
                    {evalReport.detailed_results.map((row, i) => (
                      <tr key={i} className="border-b last:border-0">
                        <td className="px-3 py-2 font-tamil">{String(row['word'] ?? '')}</td>
                        <td className="px-3 py-2 font-tamil">{String(row['expected'] ?? '')}</td>
                        <td className="px-3 py-2 font-tamil">{String(row['predicted'] ?? '')}</td>
                        <td className="px-3 py-2">
                          {row['correct']
                            ? <span className="text-green-600 font-bold">✓</span>
                            : <span className="text-red-400">✗</span>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </section>
    </div>
  )
}

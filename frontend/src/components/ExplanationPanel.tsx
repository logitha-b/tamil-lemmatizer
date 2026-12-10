import React from 'react'
import type { ExplanationResult } from '../types'
import { TransformationPathViewer } from './TransformationPathViewer'
import { CheckCircle, XCircle } from 'lucide-react'

interface Props {
  explanation: ExplanationResult
}

const Badge: React.FC<{ ok: boolean; label: string }> = ({ ok, label }) => (
  <div className="flex items-center gap-1.5">
    {ok
      ? <CheckCircle size={14} className="text-green-500" aria-hidden="true" />
      : <XCircle size={14} className="text-red-400" aria-hidden="true" />
    }
    <span className="text-sm text-gray-700">{label}</span>
  </div>
)

export const ExplanationPanel: React.FC<Props> = ({ explanation }) => (
  <div className="bg-white border rounded-xl shadow-sm p-5 space-y-4">
    <h3 className="font-semibold text-gray-700 text-lg">Explanation</h3>

    <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
      <div>
        <p className="text-xs text-gray-500 mb-0.5">Original</p>
        <p className="font-tamil font-medium">{explanation.original_word}</p>
      </div>
      <div>
        <p className="text-xs text-gray-500 mb-0.5">Normalized</p>
        <p className="font-tamil font-medium">{explanation.normalized_word}</p>
      </div>
      <div>
        <p className="text-xs text-gray-500 mb-0.5">Candidates</p>
        <p className="font-medium">{explanation.candidates_evaluated}</p>
      </div>
      <div>
        <p className="text-xs text-gray-500 mb-0.5">Confidence</p>
        <p className="font-medium text-primary-700">
          {Math.round(explanation.final_confidence * 100)}%
        </p>
      </div>
    </div>

    <div className="flex flex-wrap gap-4">
      <Badge ok={explanation.dictionary_verified} label="Dictionary Verified" />
      <Badge ok={explanation.grammar_valid} label="Grammar Valid" />
      <Badge ok={explanation.reverse_validation_passed} label="Reverse Validated" />
    </div>

    {explanation.rules_used.length > 0 && (
      <div>
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Rules Used</p>
        <div className="flex flex-wrap gap-2">
          {explanation.rules_used.map((rule, i) => (
            <span key={i} className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded">
              {rule}
            </span>
          ))}
        </div>
      </div>
    )}

    {explanation.selected_path.length > 0 && (
      <div>
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">
          Selected Path
        </p>
        <TransformationPathViewer steps={explanation.selected_path} />
      </div>
    )}

    <div>
      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">
        Human-Readable Summary
      </p>
      <pre className="text-sm text-gray-700 bg-gray-50 rounded-lg p-3 whitespace-pre-wrap font-sans">
        {explanation.human_readable}
      </pre>
    </div>
  </div>
)

import React, { useState } from 'react'
import type { LemmaCandidate } from '../types'
import { ScoreCard } from './ScoreCard'
import { TransformationPathViewer } from './TransformationPathViewer'
import { ChevronDown, ChevronUp, CheckCircle, XCircle } from 'lucide-react'
import clsx from 'clsx'

interface Props {
  candidates: LemmaCandidate[]
  bestLemma: string
}

export const CandidateList: React.FC<Props> = ({ candidates, bestLemma }) => {
  const [expanded, setExpanded] = useState<number | null>(0)

  if (!candidates.length) return null

  return (
    <div className="space-y-2">
      {candidates.map((c, i) => {
        const isBest = c.candidate === bestLemma
        const isOpen = expanded === i

        return (
          <div
            key={i}
            className={clsx(
              'border rounded-xl overflow-hidden transition-all',
              isBest ? 'border-primary-400 bg-primary-50' : 'border-gray-200 bg-white'
            )}
          >
            <button
              onClick={() => setExpanded(isOpen ? null : i)}
              className="w-full flex items-center justify-between px-4 py-3 text-left"
              aria-expanded={isOpen}
              aria-controls={`candidate-detail-${i}`}
            >
              <div className="flex items-center gap-3">
                {isBest && (
                  <span className="text-xs bg-primary-600 text-white px-2 py-0.5 rounded-full font-semibold">
                    Best
                  </span>
                )}
                <span className="font-tamil font-semibold text-gray-800">{c.candidate}</span>
                <span className="text-xs text-gray-500">{c.source_engine}</span>
                <span className="text-xs font-medium text-primary-700">
                  {Math.round(c.scores.final_score * 100)}%
                </span>
              </div>
              <div className="flex items-center gap-2">
                {c.is_dictionary_verified
                  ? <CheckCircle size={14} className="text-green-500" aria-label="Dictionary verified" />
                  : <XCircle size={14} className="text-gray-300" aria-label="Not in dictionary" />
                }
                {isOpen
                  ? <ChevronUp size={16} className="text-gray-400" />
                  : <ChevronDown size={16} className="text-gray-400" />
                }
              </div>
            </button>

            {isOpen && (
              <div id={`candidate-detail-${i}`} className="px-4 pb-4 space-y-4 border-t border-gray-100">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-3">
                  <div>
                    <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">
                      Transformation Path
                    </h4>
                    <TransformationPathViewer steps={c.transformation_path} />
                    {c.reverse_generated && (
                      <p className="mt-2 text-xs text-gray-500">
                        Reverse: <span className="font-tamil">{c.reverse_generated}</span>
                        {c.reverse_match
                          ? <span className="ml-1 text-green-600">✓ match</span>
                          : <span className="ml-1 text-red-400">✗ mismatch</span>
                        }
                      </p>
                    )}
                  </div>
                  <ScoreCard scores={c.scores} />
                </div>
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}

import React from 'react'
import type { ScoreBreakdown } from '../types'
import { ConfidenceBar } from './ConfidenceBar'

interface Props {
  scores: ScoreBreakdown
}

const SCORE_LABELS: [keyof ScoreBreakdown, string][] = [
  ['dictionary_score', 'Dictionary'],
  ['grammar_score', 'Grammar'],
  ['rule_score', 'Rule'],
  ['context_score', 'Context'],
  ['corpus_score', 'Corpus'],
  ['transformation_score', 'Transformation'],
  ['reverse_validation_score', 'Reverse Validation'],
  ['memory_score', 'Memory'],
]

export const ScoreCard: React.FC<Props> = ({ scores }) => (
  <div className="space-y-2 p-4 bg-white rounded-xl shadow-sm border">
    <h3 className="font-semibold text-gray-700 mb-3">Score Breakdown</h3>
    {SCORE_LABELS.map(([key, label]) => (
      <ConfidenceBar key={key} value={scores[key]} label={label} size="sm" />
    ))}
    <div className="border-t pt-2 mt-2">
      <ConfidenceBar value={scores.final_score} label="Final Score" />
    </div>
  </div>
)

import React from 'react'
import type { TransformationStep } from '../types'
import { ArrowRight, CheckCircle } from 'lucide-react'

interface Props {
  steps: TransformationStep[]
}

export const TransformationPathViewer: React.FC<Props> = ({ steps }) => {
  if (!steps || steps.length === 0) {
    return <p className="text-sm text-gray-400 italic">No transformation steps recorded.</p>
  }

  return (
    <div className="space-y-2">
      {steps.map((step, idx) => (
        <div key={idx} className="flex items-start gap-3">
          <div className="flex-shrink-0 mt-0.5">
            <CheckCircle size={16} className="text-primary-500" aria-hidden="true" />
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-tamil text-gray-800 font-medium">{step.input_state}</span>
              <ArrowRight size={14} className="text-gray-400" aria-hidden="true" />
              <span className="font-tamil text-primary-700 font-semibold">{step.output_state}</span>
            </div>
            <div className="flex items-center gap-3 mt-0.5">
              <span className="text-xs text-gray-500">{step.engine}</span>
              {step.rule_name && (
                <span className="text-xs bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded">
                  {step.rule_name}
                </span>
              )}
              <span className="text-xs text-gray-400">
                {Math.round(step.confidence * 100)}% conf
              </span>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

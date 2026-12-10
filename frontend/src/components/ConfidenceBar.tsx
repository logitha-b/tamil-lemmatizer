import React from 'react'
import clsx from 'clsx'

interface Props {
  value: number  // 0–1
  label?: string
  size?: 'sm' | 'md'
}

export const ConfidenceBar: React.FC<Props> = ({ value, label, size = 'md' }) => {
  const pct = Math.round(value * 100)
  const color =
    pct >= 75 ? 'bg-green-500' :
    pct >= 50 ? 'bg-yellow-500' :
    'bg-red-400'

  return (
    <div className="w-full">
      {label && (
        <div className="flex justify-between text-xs text-gray-600 mb-1">
          <span>{label}</span>
          <span>{pct}%</span>
        </div>
      )}
      <div className={clsx('rounded-full bg-gray-200', size === 'sm' ? 'h-1.5' : 'h-2.5')}>
        <div
          className={clsx('rounded-full transition-all', color, size === 'sm' ? 'h-1.5' : 'h-2.5')}
          style={{ width: `${pct}%` }}
          role="progressbar"
          aria-valuenow={pct}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label={label ?? `Confidence: ${pct}%`}
        />
      </div>
    </div>
  )
}

export interface TransformationStep {
  step_index: number
  engine: string
  rule_name: string | null
  input_state: string
  output_state: string
  confidence: number
  execution_time_ms: number
}

export interface ScoreBreakdown {
  dictionary_score: number
  grammar_score: number
  rule_score: number
  context_score: number
  corpus_score: number
  transformation_score: number
  reverse_validation_score: number
  memory_score: number
  final_score: number
}

export interface LemmaCandidate {
  candidate: string
  transformation_path: TransformationStep[]
  scores: ScoreBreakdown
  source_engine: string
  is_dictionary_verified: boolean
  is_grammar_valid: boolean
  reverse_generated: string | null
  reverse_match: boolean
}

export interface ExplanationResult {
  original_word: string
  normalized_word: string
  candidates_evaluated: number
  selected_path: TransformationStep[]
  rules_used: string[]
  dictionary_verified: boolean
  grammar_valid: boolean
  context_evidence: string | null
  corpus_evidence: string | null
  reverse_validation_passed: boolean
  final_confidence: number
  human_readable: string
}

export interface LemmatizeResponse {
  request_id: string
  original_word: string
  normalized_word: string
  lemma: string
  confidence: number
  all_candidates: LemmaCandidate[]
  explanation: ExplanationResult | null
  execution_time_ms: number
  engine_version: string
}

export interface TokenLemma {
  token: string
  lemma: string
  confidence: number
  position: number
}

export interface SentenceLemmatizeResponse {
  request_id: string
  original_sentence: string
  tokens: TokenLemma[]
  execution_time_ms: number
}

export interface User {
  id: string
  username: string
  email: string
  role: string
  is_active: boolean
}

export interface TransformationRule {
  id: string
  rule_name: string
  rule_type: string
  pattern: string
  replacement: string
  success_count: number
  failure_count: number
  confidence_score: number
  frequency: number
  active: boolean
  last_updated: string
  created_at: string
}

export interface EvaluationReport {
  total_samples: number
  accuracy: number
  precision: number
  recall: number
  f1_score: number
  reverse_validation_accuracy: number
  rule_coverage: number
  dictionary_coverage: number
  average_execution_time_ms: number
  average_memory_usage_mb: number
  detailed_results: Record<string, unknown>[]
}

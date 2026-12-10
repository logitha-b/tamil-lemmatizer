import axios, { type AxiosInstance } from 'axios'
import type {
  LemmatizeResponse, SentenceLemmatizeResponse,
  TransformationRule, EvaluationReport,
} from '../types'

// All requests go to /api/v1 — nginx proxies to FastAPI on port 8000
const api: AxiosInstance = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

export const lemmatizeWord = async (
  word: string,
  context?: string[],
  explain = true
): Promise<LemmatizeResponse> => {
  const res = await api.post('/lemmatize', { word, context, explain })
  return res.data
}

export const lemmatizeSentence = async (
  sentence: string,
  explain = false
): Promise<SentenceLemmatizeResponse> => {
  const res = await api.post('/lemmatize/sentence', { sentence, explain })
  return res.data
}

export const getRules = async (params?: {
  rule_type?: string; active_only?: boolean; offset?: number; limit?: number
}): Promise<TransformationRule[]> => {
  const res = await api.get('/rules', { params })
  return res.data
}

export const verifyWord = async (word: string) => {
  const res = await api.get(`/dictionary/verify/${encodeURIComponent(word)}`)
  return res.data
}

export const searchDictionary = async (q: string) => {
  const res = await api.get('/dictionary/search', { params: { q } })
  return res.data
}

export const submitFeedback = async (data: {
  original_word: string; predicted_lemma: string; correct_lemma: string; notes?: string
}) => {
  const res = await api.post('/feedback', data)
  return res.data
}

export const getHistory = async (word?: string, limit = 50) => {
  const res = await api.get('/history', { params: { word: word || undefined, limit } })
  return res.data
}

export const getGraph = async () => {
  const res = await api.get('/graph')
  return res.data
}

export const getStatistics = async () => {
  const res = await api.get('/statistics')
  return res.data
}

export const runTraining = async (source = 'all', max_iterations = 100) => {
  const res = await api.post('/train', { source, max_iterations })
  return res.data
}

export const runEvaluation = async (
  samples: { word: string; expected_lemma: string }[]
): Promise<EvaluationReport> => {
  const res = await api.post('/evaluate', { samples })
  return res.data
}

export default api

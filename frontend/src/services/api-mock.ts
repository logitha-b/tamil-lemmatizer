/**
 * Mock API for demo mode when backend is not available
 */
import type { LemmatizeResponse, User } from '../types'

export const mockLogin = async (username: string, password: string) => {
  // Simulate network delay
  await new Promise(resolve => setTimeout(resolve, 500))
  
  if (username === 'demo' && password === 'demo') {
    return {
      access_token: 'mock_token_' + Date.now(),
      refresh_token: 'mock_refresh_' + Date.now(),
      token_type: 'bearer'
    }
  }
  throw new Error('Invalid credentials. Use: demo / demo')
}

export const mockGetMe = async (): Promise<User> => {
  return {
    id: 'demo-user-id',
    username: 'demo',
    email: 'demo@aetln.local',
    role: 'user',
    is_active: true
  }
}

export const mockLemmatize = async (word: string): Promise<LemmatizeResponse> => {
  await new Promise(resolve => setTimeout(resolve, 800))
  
  // Simple mock lemmatization (removing common suffixes)
  let lemma = word
  if (word.endsWith('கள்')) lemma = word.slice(0, -3)
  else if (word.endsWith('கள')) lemma = word.slice(0, -2)
  else if (word.endsWith('ஐ')) lemma = word.slice(0, -1)
  
  return {
    request_id: 'mock-' + Date.now(),
    original_word: word,
    normalized_word: word,
    lemma: lemma,
    confidence: 0.75,
    all_candidates: [],
    explanation: null,
    execution_time_ms: 123.45,
    engine_version: '1.0.0-demo'
  }
}

export const mockStatistics = async () => {
  return {
    total_lemmatizations: 1337,
    active_rules: 42,
    dictionary_entries: 10500,
    average_confidence: 0.82
  }
}

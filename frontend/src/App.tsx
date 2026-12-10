import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Layout } from './components/Layout'
import { Dashboard } from './pages/Dashboard'
import { Lemmatize } from './pages/Lemmatize'
import { Sentence } from './pages/Sentence'
import { Rules } from './pages/Rules'
import { Dictionary } from './pages/Dictionary'
import { History } from './pages/History'
import { Statistics } from './pages/Statistics'
import { Graph } from './pages/Graph'
import { Admin } from './pages/Admin'
import { Feedback } from './pages/Feedback'

const App: React.FC = () => (
  <BrowserRouter>
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/lemmatize" element={<Lemmatize />} />
        <Route path="/sentence" element={<Sentence />} />
        <Route path="/graph" element={<Graph />} />
        <Route path="/rules" element={<Rules />} />
        <Route path="/dictionary" element={<Dictionary />} />
        <Route path="/history" element={<History />} />
        <Route path="/statistics" element={<Statistics />} />
        <Route path="/feedback" element={<Feedback />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  </BrowserRouter>
)

export default App

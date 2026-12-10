import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, Type, AlignLeft, GitBranch,
  Settings, BookOpen, History, BarChart2,
  MessageSquare, ShieldCheck,
} from 'lucide-react'

const navItems = [
  { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { path: '/lemmatize', icon: Type, label: 'Lemmatizer' },
  { path: '/sentence', icon: AlignLeft, label: 'Sentence' },
  { path: '/graph', icon: GitBranch, label: 'Graph' },
  { path: '/rules', icon: Settings, label: 'Rules' },
  { path: '/dictionary', icon: BookOpen, label: 'Dictionary' },
  { path: '/history', icon: History, label: 'History' },
  { path: '/statistics', icon: BarChart2, label: 'Statistics' },
  { path: '/feedback', icon: MessageSquare, label: 'Feedback' },
  { path: '/admin', icon: ShieldCheck, label: 'Admin' },
]

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const location = useLocation()

  return (
    <div className="flex h-screen bg-gray-50">
      <aside className="w-64 bg-white shadow-md flex flex-col flex-shrink-0" aria-label="Main navigation">
        <div className="p-6 border-b">
          <h1 className="text-xl font-bold text-primary-700">AETLN</h1>
          <p className="text-xs text-gray-500 mt-1 font-tamil">தமிழ் Lemmatizer</p>
        </div>

        <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
          {navItems.map(({ path, icon: Icon, label }) => {
            const active = location.pathname === path
            return (
              <Link
                key={path}
                to={path}
                aria-current={active ? 'page' : undefined}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  active ? 'bg-primary-50 text-primary-700' : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                <Icon size={18} aria-hidden="true" />
                {label}
              </Link>
            )
          })}
        </nav>

        <div className="p-4 border-t text-xs text-gray-400 text-center">
          AETLN v1.0.0
        </div>
      </aside>

      <main className="flex-1 overflow-auto p-8">
        {children}
      </main>
    </div>
  )
}

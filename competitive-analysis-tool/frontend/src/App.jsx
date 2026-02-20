import { useState, createContext, useContext } from 'react'
import { Routes, Route, Link, useLocation } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import SearchPage from './pages/SearchPage'
import CompareView from './pages/CompareView'
import ReportView from './pages/ReportView'

// 全局状态 Context
const AppContext = createContext()
export const useAppState = () => useContext(AppContext)

const navItems = [
  { path: '/', label: '📊 概览' },
  { path: '/search', label: '🔍 搜索竞品' },
  { path: '/compare', label: '⚖️ 对比分析' },
  { path: '/reports', label: '📄 报告' },
]

export default function App() {
  const location = useLocation()

  // 搜索页状态
  const [searchState, setSearchState] = useState({
    query: '',
    results: [],
    analysis: null,
    added: new Set(),
  })

  // 对比页状态
  const [compareState, setCompareState] = useState({
    selected: [],
    analysis: null,
  })

  return (
    <AppContext.Provider value={{
      searchState, setSearchState,
      compareState, setCompareState,
    }}>
      <div className="min-h-screen bg-gray-50">
        <nav className="bg-white shadow-sm border-b">
          <div className="max-w-6xl mx-auto px-4 py-3 flex items-center gap-6">
            <h1 className="text-xl font-bold text-blue-600">竞争分析工具</h1>
            <div className="flex gap-4">
              {navItems.map(item => (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`px-3 py-1 rounded text-sm ${
                    location.pathname === item.path
                      ? 'bg-blue-100 text-blue-700 font-medium'
                      : 'text-gray-600 hover:text-blue-600'
                  }`}
                >
                  {item.label}
                </Link>
              ))}
            </div>
          </div>
        </nav>
        <main className="max-w-6xl mx-auto px-4 py-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/compare" element={<CompareView />} />
            <Route path="/reports" element={<ReportView />} />
          </Routes>
        </main>
      </div>
    </AppContext.Provider>
  )
}

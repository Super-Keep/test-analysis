import { useState } from 'react'
import { api } from '../api/client'
import { useAppState } from '../App'

export default function SearchPage() {
  const { searchState, setSearchState } = useAppState()
  const { query, results, analysis, added } = searchState
  const [searching, setSearching] = useState(false)
  const [expandedDims, setExpandedDims] = useState(new Set())

  const setQuery = (q) => setSearchState(prev => ({ ...prev, query: q }))
  const setAdded = (fn) => setSearchState(prev => ({
    ...prev, added: typeof fn === 'function' ? fn(prev.added) : fn,
  }))

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!query.trim()) return
    setSearching(true)
    try {
      const data = await api.searchCompetitor(query)
      setSearchState(prev => ({
        ...prev,
        results: data.results || [],
        analysis: data.analysis || null,
      }))
    } catch (e) {
      alert('搜索失败: ' + e.message)
    } finally {
      setSearching(false)
    }
  }

  const handleAdd = async (item) => {
    const key = item.url || item.website || item.name
    try {
      await api.addCompetitor({
        name: item.title || item.name,
        website: item.url || item.website,
        description: item.snippet || item.description,
      })
      setAdded(prev => new Set([...prev, key]))
    } catch (e) {
      alert('添加失败: ' + e.message)
    }
  }

  const toggleDim = (i) => {
    setExpandedDims(prev => {
      const next = new Set(prev)
      next.has(i) ? next.delete(i) : next.add(i)
      return next
    })
  }

  return (
    <div>
      <h2 className="text-2xl font-bold mb-4">搜索竞品</h2>
      <form onSubmit={handleSearch} className="flex gap-2 mb-6">
        <input
          value={query}
          onChange={e => setQuery(e.target.value)}
          placeholder="输入产品名称、行业关键词进行竞争分析..."
          className="flex-1 border rounded px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-300"
        />
        <button type="submit" disabled={searching} className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50">
          {searching ? '分析中...' : '搜索分析'}
        </button>
      </form>

      {searching && (
        <div className="text-center py-16 text-gray-500">
          <p className="text-3xl mb-3">🔍</p>
          <p className="text-lg">正在搜索并生成竞争分析报告...</p>
          <p className="text-sm text-gray-400 mt-1">AI 正在分析搜索结果，请稍候约 10-15 秒</p>
        </div>
      )}

      {analysis && !searching && (
        <div className="space-y-6">
          {/* 概述 */}
          {analysis.summary && (
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              {analysis.target_product && (
                <p className="text-xs text-blue-500 mb-1">
                  🎯 目标产品: <span className="font-semibold">{analysis.target_product}</span>
                  {analysis.product_category && <span> · 品类: {analysis.product_category}</span>}
                </p>
              )}
              <p className="text-blue-700 text-sm leading-relaxed">{analysis.summary}</p>
            </div>
          )}

          {/* 主要竞争对手 */}
          {analysis.competitors && analysis.competitors.length > 0 && (
            <div className="bg-white rounded-lg shadow p-4">
              <h3 className="font-semibold text-lg mb-3">🏢 主要竞争对手</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                {analysis.competitors.map((c, i) => {
                  const key = c.url || c.website || c.name
                  return (
                    <div key={i} className="border rounded-lg p-3 hover:shadow-md transition">
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <h4 className="font-semibold text-gray-800">{c.name}</h4>
                          {c.company && <p className="text-xs text-gray-400">{c.company}</p>}
                          {c.website && <p className="text-xs text-blue-500 truncate">{c.website}</p>}
                          <p className="text-sm text-gray-600 mt-1">{c.description}</p>
                        </div>
                        <button
                          onClick={() => handleAdd(c)}
                          disabled={added.has(key)}
                          className={`ml-2 text-xs px-2 py-1 rounded whitespace-nowrap ${
                            added.has(key)
                              ? 'bg-gray-100 text-gray-400'
                              : 'bg-green-50 text-green-700 hover:bg-green-100'
                          }`}
                        >
                          {added.has(key) ? '✓' : '+ 添加'}
                        </button>
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>
          )}

          {/* 多维度详细对比 */}
          {analysis.dimensions && analysis.dimensions.length > 0 && (
            <div className="space-y-4">
              <h3 className="font-semibold text-lg">📊 多维度详细对比</h3>
              {analysis.dimensions.map((dim, i) => (
                <div key={i} className="bg-white rounded-lg shadow overflow-hidden">
                  <div
                    className="bg-gray-50 px-4 py-3 border-b flex justify-between items-center cursor-pointer hover:bg-gray-100"
                    onClick={() => toggleDim(i)}
                  >
                    <h4 className="font-semibold text-gray-800">
                      {dim.icon || '📌'} {dim.name}
                    </h4>
                    <span className="text-gray-400 text-sm">
                      {expandedDims.has(i) ? '收起 ▲' : '展开 ▼'}
                    </span>
                  </div>
                  {/* 默认显示摘要行 */}
                  {!expandedDims.has(i) && dim.comparison && (
                    <div className="px-4 py-2 text-sm text-gray-500 flex flex-wrap gap-2">
                      {dim.comparison.map((item, j) => (
                        <span key={j} className="bg-gray-50 px-2 py-1 rounded text-xs">
                          <span className="font-medium text-gray-700">{item.competitor}</span>
                          <span className="text-gray-400 ml-1">
                            {item.detail.length > 30 ? item.detail.slice(0, 30) + '...' : item.detail}
                          </span>
                        </span>
                      ))}
                    </div>
                  )}
                  {/* 展开后显示完整对比 */}
                  {expandedDims.has(i) && dim.comparison && (
                    <div className="divide-y">
                      {dim.comparison.map((item, j) => (
                        <div key={j} className="px-4 py-3 flex gap-4">
                          <div className="w-32 shrink-0">
                            <span className="text-sm font-medium text-blue-700 bg-blue-50 px-2 py-1 rounded inline-block">
                              {item.competitor}
                            </span>
                          </div>
                          <p className="text-sm text-gray-700 leading-relaxed flex-1">
                            {item.detail}
                          </p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {/* 信息来源折叠 */}
          {results.length > 0 && (
            <details className="bg-white rounded-lg shadow">
              <summary className="px-4 py-3 cursor-pointer text-sm text-gray-500 hover:text-gray-700">
                📎 查看信息来源 ({results.length} 条)
              </summary>
              <div className="px-4 pb-3 space-y-2">
                {results.map((r, i) => (
                  <div key={i} className="text-sm">
                    <a href={r.url} target="_blank" rel="noreferrer" className="text-blue-600 hover:underline">
                      {r.title}
                    </a>
                    <p className="text-xs text-gray-400 truncate">{r.url}</p>
                  </div>
                ))}
              </div>
            </details>
          )}
        </div>
      )}
    </div>
  )
}

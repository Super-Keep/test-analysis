import { useState, useEffect } from 'react'
import { api } from '../api/client'

export default function CompareView() {
  const [competitors, setCompetitors] = useState([])
  const [selected, setSelected] = useState([])
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.listCompetitors().then(setCompetitors).catch(console.error)
  }, [])

  const toggle = (id) => {
    setSelected(prev => prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id])
  }

  const handleCompare = async () => {
    if (selected.length < 2) { alert('请至少选择 2 个竞品'); return }
    setLoading(true)
    try {
      const data = await api.compare(selected, '竞品对比分析报告')
      setAnalysis(data.analysis)
    } catch (e) {
      alert('分析失败: ' + e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2 className="text-2xl font-bold mb-4">对比分析</h2>
      <div className="bg-white rounded-lg shadow p-4 mb-6">
        <p className="text-sm text-gray-500 mb-3">选择要对比的竞品（至少 2 个）：</p>
        <div className="flex flex-wrap gap-2 mb-4">
          {competitors.map(c => (
            <button
              key={c.id}
              onClick={() => toggle(c.id)}
              className={`px-3 py-1 rounded-full text-sm border ${
                selected.includes(c.id) ? 'bg-blue-600 text-white border-blue-600' : 'bg-white text-gray-700 hover:border-blue-300'
              }`}
            >
              {c.name}
            </button>
          ))}
        </div>
        <button onClick={handleCompare} disabled={loading || selected.length < 2}
          className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50">
          {loading ? '分析中...' : '开始对比'}
        </button>
      </div>

      {analysis && (
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow p-4">
            <h3 className="font-semibold text-lg mb-3">功能对比矩阵</h3>
            {analysis.feature_matrix?.length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b bg-gray-50">
                      <th className="text-left p-2">功能</th>
                      {analysis.competitors.map(n => <th key={n} className="text-center p-2">{n}</th>)}
                    </tr>
                  </thead>
                  <tbody>
                    {analysis.feature_matrix.map((row, i) => (
                      <tr key={i} className="border-b">
                        <td className="p-2">{row.feature}</td>
                        {analysis.competitors.map(n => <td key={n} className="text-center p-2">{row[n]}</td>)}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : <p className="text-gray-400">暂无功能对比数据，请先采集竞品信息</p>}
          </div>

          <div className="bg-white rounded-lg shadow p-4">
            <h3 className="font-semibold text-lg mb-3">竞品概要</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {analysis.summary?.map(s => (
                <div key={s.name} className="border rounded p-3">
                  <h4 className="font-medium">{s.name}</h4>
                  <p className="text-sm text-gray-600 mt-1">{s.description || '暂无描述'}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

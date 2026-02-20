import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'

export default function Dashboard() {
  const [competitors, setCompetitors] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.listCompetitors().then(setCompetitors).catch(console.error).finally(() => setLoading(false))
  }, [])

  const handleCollect = async (id) => {
    try {
      await api.collectData(id)
      alert('采集完成！')
    } catch (e) {
      alert('采集失败: ' + e.message)
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('确定删除？')) return
    await api.deleteCompetitor(id)
    setCompetitors(prev => prev.filter(c => c.id !== id))
  }

  if (loading) return <p className="text-gray-500">加载中...</p>

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">竞品概览</h2>
        <Link to="/search" className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 text-sm">
          + 添加竞品
        </Link>
      </div>

      {competitors.length === 0 ? (
        <div className="text-center py-20 text-gray-400">
          <p className="text-4xl mb-4">🔍</p>
          <p>还没有添加竞品</p>
          <Link to="/search" className="text-blue-600 hover:underline">去搜索添加</Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {competitors.map(c => (
            <div key={c.id} className="bg-white rounded-lg shadow p-4 border hover:shadow-md transition">
              <h3 className="font-semibold text-lg">{c.name}</h3>
              {c.website && <p className="text-sm text-blue-500 truncate">{c.website}</p>}
              <p className="text-sm text-gray-500 mt-1 line-clamp-2">{c.description || '暂无描述'}</p>
              <div className="flex gap-2 mt-3">
                <button onClick={() => handleCollect(c.id)} className="text-xs bg-green-50 text-green-700 px-3 py-1 rounded hover:bg-green-100">
                  📡 采集
                </button>
                <button onClick={() => handleDelete(c.id)} className="text-xs bg-red-50 text-red-700 px-3 py-1 rounded hover:bg-red-100">
                  🗑 删除
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

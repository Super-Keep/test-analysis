import { useState, useEffect } from 'react'
import { marked } from 'marked'
import { api } from '../api/client'

export default function ReportView() {
  const [reports, setReports] = useState([])
  const [selected, setSelected] = useState(null)

  useEffect(() => {
    api.listReports().then(setReports).catch(console.error)
  }, [])

  const handleSelect = async (id) => {
    const report = await api.getReport(id)
    setSelected(report)
  }

  const handleExport = (report) => {
    const blob = new Blob([report.content], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `report_${report.id}.md`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div>
      <h2 className="text-2xl font-bold mb-4">分析报告</h2>
      <div className="flex gap-6">
        <div className="w-64 shrink-0">
          <div className="bg-white rounded-lg shadow p-3">
            <h3 className="font-medium text-sm text-gray-500 mb-2">报告列表</h3>
            {reports.length === 0 ? (
              <p className="text-sm text-gray-400">暂无报告，请先进行对比分析</p>
            ) : (
              <div className="space-y-2">
                {reports.map(r => (
                  <button
                    key={r.id}
                    onClick={() => handleSelect(r.id)}
                    className={`w-full text-left p-2 rounded text-sm ${
                      selected?.id === r.id ? 'bg-blue-50 text-blue-700' : 'hover:bg-gray-50'
                    }`}
                  >
                    <p className="font-medium truncate">{r.title}</p>
                    <p className="text-xs text-gray-400">{new Date(r.created_at).toLocaleString('zh-CN')}</p>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="flex-1">
          {selected ? (
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold text-lg">{selected.title}</h3>
                <button onClick={() => handleExport(selected)}
                  className="text-sm bg-gray-100 px-3 py-1 rounded hover:bg-gray-200">
                  📥 导出 Markdown
                </button>
              </div>
              <div className="prose prose-sm max-w-none"
                dangerouslySetInnerHTML={{ __html: marked(selected.content || '') }}
              />
            </div>
          ) : (
            <div className="text-center py-20 text-gray-400">
              <p>← 选择一份报告查看</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

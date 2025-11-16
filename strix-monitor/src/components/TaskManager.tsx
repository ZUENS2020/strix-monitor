import React from 'react'
import { Play, Pause, Trash2, Clock } from 'lucide-react'

interface ScanStatus {
  id: string
  name: string
  status: 'idle' | 'running' | 'paused' | 'completed' | 'error'
  progress: number
  vulnerabilities: number
  startTime: number
  endTime: number | null
  target: string
}

interface TaskManagerProps {
  scans: ScanStatus[]
  onPause: (scanId: string) => void
  onResume: (scanId: string) => void
  onStop: (scanId: string) => void
  onStartScan: (target: string, instructions: string) => void
}

export default function TaskManager({
  scans,
  onPause,
  onResume,
  onStop,
  onStartScan,
}: TaskManagerProps) {
  const getStatusBadge = (status: string) => {
    const statusMap: Record<string, { bg: string; text: string; label: string }> = {
      running: { bg: 'bg-blue-500/20', text: 'text-blue-400', label: '运行中' },
      paused: { bg: 'bg-yellow-500/20', text: 'text-yellow-400', label: '已暂停' },
      completed: { bg: 'bg-green-500/20', text: 'text-green-400', label: '已完成' },
      error: { bg: 'bg-red-500/20', text: 'text-red-400', label: '错误' },
      idle: { bg: 'bg-slate-500/20', text: 'text-slate-400', label: '待命' },
    }
    const statusInfo = statusMap[status] || statusMap.idle
    return (
      <span className={`px-3 py-1 rounded-full text-sm font-medium ${statusInfo.bg} ${statusInfo.text}`}>
        {statusInfo.label}
      </span>
    )
  }

  const formatDuration = (startTime: number, endTime: number | null) => {
    const end = endTime || Date.now()
    const durationMs = end - startTime
    const seconds = Math.floor(durationMs / 1000)
    const minutes = Math.floor(seconds / 60)
    const hours = Math.floor(minutes / 60)

    if (hours > 0) {
      return `${hours}h ${minutes % 60}m`
    }
    if (minutes > 0) {
      return `${minutes}m ${seconds % 60}s`
    }
    return `${seconds}s`
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-white">任务管理</h1>
        <div className="text-sm text-slate-400">
          总计: <span className="font-semibold text-white">{scans.length}</span> 个任务
        </div>
      </div>

      {scans.length === 0 ? (
        <div className="bg-slate-800/30 border border-slate-700 rounded-lg p-12 text-center">
          <p className="text-slate-400 text-lg">暂无扫描任务</p>
        </div>
      ) : (
        <div className="space-y-3">
          {scans.map(scan => (
            <div
              key={scan.id}
              className="bg-slate-800/50 border border-slate-700 rounded-lg p-4 hover:border-slate-600 transition-colors"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex-1">
                  <div className="flex items-center gap-3">
                    <h3 className="text-lg font-semibold text-white">{scan.name}</h3>
                    {getStatusBadge(scan.status)}
                  </div>
                  <p className="text-sm text-slate-400 mt-1">目标: {scan.target}</p>
                </div>
                <div className="flex gap-2">
                  {scan.status === 'running' && (
                    <>
                      <button
                        onClick={() => onPause(scan.id)}
                        className="p-2 hover:bg-slate-700 rounded-lg transition-colors text-yellow-400"
                        title="暂停"
                      >
                        <Pause className="w-5 h-5" />
                      </button>
                      <button
                        onClick={() => onStop(scan.id)}
                        className="p-2 hover:bg-slate-700 rounded-lg transition-colors text-red-400"
                        title="停止"
                      >
                        <Trash2 className="w-5 h-5" />
                      </button>
                    </>
                  )}
                  {scan.status === 'paused' && (
                    <button
                      onClick={() => onResume(scan.id)}
                      className="p-2 hover:bg-slate-700 rounded-lg transition-colors text-green-400"
                      title="继续"
                    >
                      <Play className="w-5 h-5" />
                    </button>
                  )}
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4 mb-3">
                <div>
                  <p className="text-xs text-slate-500 uppercase">进度</p>
                  <div className="flex items-center gap-2 mt-1">
                    <div className="flex-1 bg-slate-700 rounded-full h-2 overflow-hidden">
                      <div
                        className="bg-gradient-to-r from-blue-500 to-cyan-400 h-full transition-all duration-500"
                        style={{ width: `${scan.progress}%` }}
                      />
                    </div>
                    <span className="text-sm font-semibold text-white w-12">{scan.progress}%</span>
                  </div>
                </div>

                <div>
                  <p className="text-xs text-slate-500 uppercase">漏洞数</p>
                  <p className="text-2xl font-bold text-red-400 mt-1">{scan.vulnerabilities}</p>
                </div>

                <div>
                  <p className="text-xs text-slate-500 uppercase">运行时间</p>
                  <div className="flex items-center gap-1 text-white font-semibold mt-1">
                    <Clock className="w-4 h-4" />
                    {formatDuration(scan.startTime, scan.endTime)}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

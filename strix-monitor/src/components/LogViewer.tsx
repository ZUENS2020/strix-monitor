import React from 'react'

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

interface LogViewerProps {
  scans: ScanStatus[]
}

export default function LogViewer({ scans }: LogViewerProps) {
  const [expandedScan, setExpandedScan] = React.useState<string | null>(null)

  const mockLogs: Record<string, string[]> = {}

  scans.forEach(scan => {
    if (!mockLogs[scan.id]) {
      mockLogs[scan.id] = [
        `[${new Date(scan.startTime).toISOString()}] 启动扫描: ${scan.target}`,
        '[INFO] 初始化扫描环境...',
        '[INFO] 加载有效负载库...',
        '[INFO] 开始侦察阶段...',
        '[DEBUG] 扫描参数已应用',
        ...(scan.vulnerabilities > 0
          ? [
              `[ALERT] 发现 ${scan.vulnerabilities} 个潜在漏洞`,
              '[INFO] 验证漏洞...',
              '[INFO] 生成报告...',
            ]
          : ['[INFO] 未发现已知漏洞']),
        `[INFO] 扫描进度: ${scan.progress}%`,
      ]
    }
  })

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-white mb-6">实时日志</h1>

      {scans.length === 0 ? (
        <div className="bg-slate-800/30 border border-slate-700 rounded-lg p-12 text-center">
          <p className="text-slate-400 text-lg">暂无日志</p>
        </div>
      ) : (
        <div className="space-y-3">
          {scans.map(scan => (
            <div key={scan.id} className="border border-slate-700 rounded-lg overflow-hidden">
              <button
                onClick={() =>
                  setExpandedScan(expandedScan === scan.id ? null : scan.id)
                }
                className="w-full bg-slate-800/50 hover:bg-slate-800/70 p-4 flex items-center justify-between transition-colors"
              >
                <div className="text-left flex-1">
                  <p className="font-semibold text-white">{scan.name}</p>
                  <p className="text-sm text-slate-400">{scan.target}</p>
                </div>
                <div className="text-slate-400">
                  {expandedScan === scan.id ? '▼' : '▶'}
                </div>
              </button>

              {expandedScan === scan.id && (
                <div className="bg-slate-900/30 p-4 border-t border-slate-700 max-h-96 overflow-y-auto">
                  <div className="font-mono text-sm space-y-1">
                    {(mockLogs[scan.id] || []).map((log, idx) => {
                      const isError = log.includes('[ALERT]') || log.includes('[ERROR]')
                      const isInfo = log.includes('[INFO]')
                      const isDebug = log.includes('[DEBUG]')

                      const colorClass = isError
                        ? 'text-red-400'
                        : isDebug
                          ? 'text-slate-500'
                          : isInfo
                            ? 'text-blue-400'
                            : 'text-slate-300'

                      return (
                        <div key={idx} className={colorClass}>
                          {log}
                        </div>
                      )
                    })}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

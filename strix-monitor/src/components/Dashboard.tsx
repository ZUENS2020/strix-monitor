import React, { useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line } from 'recharts'
import { AlertCircle, CheckCircle, TrendingUp } from 'lucide-react'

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

interface DashboardProps {
  activeScan?: ScanStatus
  completedScans: ScanStatus[]
  onStartScan: (target: string, instructions: string) => void
}

export default function Dashboard({ activeScan, completedScans, onStartScan }: DashboardProps) {
  const [target, setTarget] = useState('')
  const [instructions, setInstructions] = useState('')

  const handleStartScan = (e: React.FormEvent) => {
    e.preventDefault()
    if (target.trim()) {
      onStartScan(target, instructions)
      setTarget('')
      setInstructions('')
    }
  }

  const getStatistics = () => {
    const total = completedScans.length
    const vulnerabilities = completedScans.reduce((sum, scan) => sum + scan.vulnerabilities, 0)
    const avgVulnPerScan = total > 0 ? Math.round(vulnerabilities / total) : 0

    return { total, vulnerabilities, avgVulnPerScan }
  }

  const stats = getStatistics()

  const chartData = completedScans.slice(-10).map(scan => ({
    name: scan.name.substring(0, 10),
    vulnerabilities: scan.vulnerabilities,
  }))

  return (
    <div className="space-y-6">
      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard
          title="活跃扫描"
          value={activeScan ? 1 : 0}
          icon="🔍"
          color="blue"
        />
        <StatCard
          title="已完成扫描"
          value={stats.total}
          icon="✅"
          color="green"
        />
        <StatCard
          title="发现漏洞"
          value={stats.vulnerabilities}
          icon="⚠️"
          color="red"
        />
        <StatCard
          title="平均漏洞数"
          value={stats.avgVulnPerScan}
          icon="📊"
          color="yellow"
        />
      </div>

      {/* Active Scan */}
      {activeScan && (
        <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
          <h2 className="text-xl font-bold text-blue-400 mb-4">当前扫描</h2>
          <div className="space-y-4">
            <div>
              <p className="text-sm text-slate-400">目标</p>
              <p className="text-lg font-semibold text-white">{activeScan.target}</p>
            </div>
            <div>
              <p className="text-sm text-slate-400 mb-2">进度: {activeScan.progress}%</p>
              <div className="w-full bg-slate-700 rounded-full h-3 overflow-hidden">
                <div
                  className="bg-gradient-to-r from-blue-500 to-cyan-400 h-full transition-all duration-500"
                  style={{ width: `${activeScan.progress}%` }}
                />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-slate-400">发现漏洞</p>
                <p className="text-2xl font-bold text-red-400">{activeScan.vulnerabilities}</p>
              </div>
              <div>
                <p className="text-slate-400">运行时间</p>
                <p className="text-lg font-semibold text-white">
                  {Math.round((Date.now() - activeScan.startTime) / 1000)}s
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Start New Scan */}
      <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
        <h2 className="text-xl font-bold text-blue-400 mb-4">开始新扫描</h2>
        <form onSubmit={handleStartScan} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">扫描目标</label>
            <input
              type="text"
              placeholder="URL、本地路径或IP地址"
              value={target}
              onChange={(e) => setTarget(e.target.value)}
              className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-400"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">自定义指令（可选）</label>
            <textarea
              placeholder="例如：专注于IDOR和XSS漏洞"
              value={instructions}
              onChange={(e) => setInstructions(e.target.value)}
              rows={3}
              className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-400"
            />
          </div>
          <button
            type="submit"
            disabled={!target.trim()}
            className="w-full px-4 py-3 bg-gradient-to-r from-blue-500 to-cyan-400 text-slate-900 font-semibold rounded-lg hover:shadow-lg hover:shadow-blue-500/50 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            🚀 开始扫描
          </button>
        </form>
      </div>

      {/* Charts */}
      {chartData.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
            <h2 className="text-xl font-bold text-blue-400 mb-4">漏洞趋势</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="name" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569' }}
                  cursor={{ fill: 'rgba(30, 41, 59, 0.5)' }}
                />
                <Bar dataKey="vulnerabilities" fill="#ef4444" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
            <h2 className="text-xl font-bold text-blue-400 mb-4">扫描统计</h2>
            <div className="space-y-4">
              <StatRow label="总扫描数" value={stats.total} />
              <StatRow label="总漏洞数" value={stats.vulnerabilities} />
              <StatRow label="平均漏洞/扫描" value={stats.avgVulnPerScan} />
              <StatRow
                label="成功率"
                value={`${completedScans.length > 0 ? 100 : 0}%`}
              />
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function StatCard({ title, value, icon, color }: { title: string; value: number | string; icon: string; color: string }) {
  const colorClasses: Record<string, string> = {
    blue: 'from-blue-500/20 to-blue-600/20 border-blue-700/30',
    green: 'from-green-500/20 to-green-600/20 border-green-700/30',
    red: 'from-red-500/20 to-red-600/20 border-red-700/30',
    yellow: 'from-yellow-500/20 to-yellow-600/20 border-yellow-700/30',
  }

  return (
    <div className={`bg-gradient-to-br ${colorClasses[color]} border rounded-lg p-6`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-slate-400">{title}</p>
          <p className="text-3xl font-bold text-white mt-1">{value}</p>
        </div>
        <div className="text-4xl">{icon}</div>
      </div>
    </div>
  )
}

function StatRow({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="flex items-center justify-between p-3 bg-slate-700/30 rounded-lg">
      <span className="text-slate-400">{label}</span>
      <span className="text-lg font-semibold text-white">{value}</span>
    </div>
  )
}

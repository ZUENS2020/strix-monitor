import React, { useEffect, useState, useRef } from 'react'
import { Activity, TrendingUp, AlertCircle, CheckCircle, Clock, Play, Pause, RotateCcw } from 'lucide-react'
import './styles.css'
import Dashboard from './components/Dashboard'
import TaskManager from './components/TaskManager'
import ProgressMonitor from './components/ProgressMonitor'
import LogViewer from './components/LogViewer'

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

interface WebSocketMessage {
  type: string
  data: any
}

export default function App() {
  const [scans, setScans] = useState<ScanStatus[]>([])
  const [connected, setConnected] = useState(false)
  const [activeTab, setActiveTab] = useState<'dashboard' | 'tasks' | 'logs'>('dashboard')
  const wsRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    connectWebSocket()
    return () => {
      if (wsRef.current) {
        wsRef.current.close()
      }
    }
  }, [])

  const connectWebSocket = () => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws/monitor`
    
    try {
      wsRef.current = new WebSocket(wsUrl)
      
      wsRef.current.onopen = () => {
        console.log('WebSocket connected')
        setConnected(true)
      }

      wsRef.current.onmessage = (event) => {
        const message: WebSocketMessage = JSON.parse(event.data)
        handleWebSocketMessage(message)
      }

      wsRef.current.onerror = (error) => {
        console.error('WebSocket error:', error)
        setConnected(false)
      }

      wsRef.current.onclose = () => {
        console.log('WebSocket disconnected')
        setConnected(false)
        setTimeout(connectWebSocket, 3000)
      }
    } catch (error) {
      console.error('Failed to connect WebSocket:', error)
      setTimeout(connectWebSocket, 3000)
    }
  }

  const handleWebSocketMessage = (message: WebSocketMessage) => {
    switch (message.type) {
      case 'scan_update':
        updateScan(message.data)
        break
      case 'scan_created':
        setScans(prev => [...prev, message.data])
        break
      case 'scan_completed':
        updateScan(message.data)
        break
      case 'progress_update':
        updateProgress(message.data)
        break
      default:
        console.log('Unknown message type:', message.type)
    }
  }

  const updateScan = (scanData: ScanStatus) => {
    setScans(prev => {
      const existing = prev.find(s => s.id === scanData.id)
      if (existing) {
        return prev.map(s => s.id === scanData.id ? { ...s, ...scanData } : s)
      }
      return [...prev, scanData]
    })
  }

  const updateProgress = (data: { scanId: string; progress: number; vulnerabilities: number }) => {
    setScans(prev =>
      prev.map(scan =>
        scan.id === data.scanId
          ? { ...scan, progress: data.progress, vulnerabilities: data.vulnerabilities }
          : scan
      )
    )
  }

  const startScan = async (target: string, instructions: string) => {
    try {
      const response = await fetch('/api/scans/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target, instructions })
      })
      const data = await response.json()
      console.log('Scan started:', data)
    } catch (error) {
      console.error('Failed to start scan:', error)
    }
  }

  const pauseScan = async (scanId: string) => {
    try {
      await fetch(`/api/scans/${scanId}/pause`, { method: 'POST' })
    } catch (error) {
      console.error('Failed to pause scan:', error)
    }
  }

  const resumeScan = async (scanId: string) => {
    try {
      await fetch(`/api/scans/${scanId}/resume`, { method: 'POST' })
    } catch (error) {
      console.error('Failed to resume scan:', error)
    }
  }

  const stopScan = async (scanId: string) => {
    try {
      await fetch(`/api/scans/${scanId}/stop`, { method: 'POST' })
    } catch (error) {
      console.error('Failed to stop scan:', error)
    }
  }

  const activeScan = scans.find(s => s.status === 'running')
  const completedScans = scans.filter(s => s.status === 'completed')

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-blue-950 to-slate-950">
      {/* Header */}
      <header className="border-b border-slate-700 bg-slate-900/50 backdrop-blur">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-400 to-cyan-300 flex items-center justify-center">
                <Activity className="w-6 h-6 text-slate-900 font-bold" />
              </div>
              <div>
                <h1 className="text-2xl font-bold gradient-text">Strix Monitor</h1>
                <p className="text-sm text-slate-400">实时安全扫描监控系统</p>
              </div>
            </div>
            
            <div className="flex items-center gap-2">
              <div className={`flex items-center gap-2 px-3 py-2 rounded-lg ${
                connected ? 'bg-green-500/10 text-green-400' : 'bg-red-500/10 text-red-400'
              }`}>
                <div className={`w-2 h-2 rounded-full ${connected ? 'bg-green-400 animate-pulse' : 'bg-red-400'}`} />
                <span className="text-sm font-medium">{connected ? '已连接' : '已断开'}</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="border-b border-slate-700 bg-slate-900/30 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex gap-8">
            {(['dashboard', 'tasks', 'logs'] as const).map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-4 py-4 font-medium transition-colors border-b-2 ${
                  activeTab === tab
                    ? 'border-blue-400 text-blue-400'
                    : 'border-transparent text-slate-400 hover:text-slate-300'
                }`}
              >
                {tab === 'dashboard' ? '📊 仪表板' : tab === 'tasks' ? '📋 任务管理' : '📝 日志'}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'dashboard' && (
          <Dashboard 
            activeScan={activeScan}
            completedScans={completedScans}
            onStartScan={startScan}
          />
        )}
        
        {activeTab === 'tasks' && (
          <TaskManager 
            scans={scans}
            onPause={pauseScan}
            onResume={resumeScan}
            onStop={stopScan}
            onStartScan={startScan}
          />
        )}
        
        {activeTab === 'logs' && (
          <LogViewer scans={scans} />
        )}
      </main>
    </div>
  )
}

."""
Strix Monitor Backend - FastAPI服务器
支持WebSocket实时推送，多线程任务队列，24/7持续运行
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import asyncio
import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import threading
import queue
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, asdict
import sqlite3
from enum import Enum
import os

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== 数据模型 ====================

class ScanStatus(str, Enum):
    """扫描状态枚举"""
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class ScanResult:
    """扫描结果数据类"""
    id: str
    name: str
    status: ScanStatus = ScanStatus.IDLE
    progress: int = 0
    vulnerabilities: int = 0
    startTime: float = field(default_factory=time.time)
    endTime: Optional[float] = None
    target: str = ""
    instructions: str = ""
    results: Dict[str, Any] = field(default_factory=dict)
    logs: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'status': self.status.value,
            'progress': self.progress,
            'vulnerabilities': self.vulnerabilities,
            'startTime': self.startTime,
            'endTime': self.endTime,
            'target': self.target,
            'instructions': self.instructions,
        }


# ==================== 数据库管理 ====================

class DatabaseManager:
    """SQLite数据库管理器 - 持久化存储扫描结果"""

    def __init__(self, db_path: str = "strix_monitor.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        """初始化数据库"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS scans (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    progress INTEGER DEFAULT 0,
                    vulnerabilities INTEGER DEFAULT 0,
                    startTime REAL,
                    endTime REAL,
                    target TEXT,
                    instructions TEXT,
                    results TEXT,
                    logs TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()

    def save_scan(self, scan: ScanResult) -> None:
        """保存扫描记录"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO scans 
                (id, name, status, progress, vulnerabilities, startTime, endTime, target, instructions, results, logs)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                scan.id,
                scan.name,
                scan.status.value,
                scan.progress,
                scan.vulnerabilities,
                scan.startTime,
                scan.endTime,
                scan.target,
                scan.instructions,
                json.dumps(scan.results),
                json.dumps(scan.logs),
            ))
            conn.commit()

    def get_scan(self, scan_id: str) -> Optional[Dict[str, Any]]:
        """获取扫描记录"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM scans WHERE id = ?', (scan_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_scans(self) -> List[Dict[str, Any]]:
        """获取所有扫描记录"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM scans ORDER BY created_at DESC LIMIT 100')
            return [dict(row) for row in cursor.fetchall()]

    def delete_scan(self, scan_id: str) -> None:
        """删除扫描记录"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM scans WHERE id = ?', (scan_id,))
            conn.commit()


# ==================== 任务队列和执行器 ====================

class TaskQueue:
    """线程安全的任务队列"""

    def __init__(self, max_workers: int = 4):
        self.queue: "queue.Queue[Dict[str, Any]]" = queue.Queue()
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.running_tasks: Dict[str, threading.Thread] = {}
        self.scans: Dict[str, ScanResult] = {}
        self.db = DatabaseManager()
        self._lock = threading.Lock()

    def add_task(self, scan: ScanResult) -> None:
        """添加任务到队列"""
        with self._lock:
            self.scans[scan.id] = scan
            self.db.save_scan(scan)
        self.queue.put({'type': 'scan', 'data': scan})
        logger.info(f"Task added to queue: {scan.id}")

    def get_scan(self, scan_id: str) -> Optional[ScanResult]:
        """获取扫描对象"""
        with self._lock:
            return self.scans.get(scan_id)

    def update_scan(self, scan_id: str, **kwargs: Any) -> None:
        """更新扫描状态"""
        with self._lock:
            scan = self.scans.get(scan_id)
            if scan:
                for key, value in kwargs.items():
                    if hasattr(scan, key):
                        setattr(scan, key, value)
                self.db.save_scan(scan)

    def get_all_scans(self) -> List[ScanResult]:
        """获取所有扫描"""
        with self._lock:
            return list(self.scans.values())

    def pause_scan(self, scan_id: str) -> None:
        """暂停扫描"""
        self.update_scan(scan_id, status=ScanStatus.PAUSED)

    def resume_scan(self, scan_id: str) -> None:
        """恢复扫描"""
        self.update_scan(scan_id, status=ScanStatus.RUNNING)

    def stop_scan(self, scan_id: str) -> None:
        """停止扫描"""
        scan = self.get_scan(scan_id)
        if scan:
            scan.endTime = time.time()
            self.update_scan(scan_id, status=ScanStatus.COMPLETED, endTime=scan.endTime)

    def execute_scan(self, scan: ScanResult) -> None:
        """执行扫描任务（模拟）"""
        try:
            logger.info(f"Starting scan: {scan.id}")
            self.update_scan(scan.id, status=ScanStatus.RUNNING)

            # 模拟扫描过程
            for progress in range(0, 101, 10):
                time.sleep(2)  # 模拟扫描延迟
                vulnerabilities = min(progress // 20, 5)  # 模拟漏洞发现
                self.update_scan(
                    scan.id,
                    progress=progress,
                    vulnerabilities=vulnerabilities
                )
                scan.logs.append(f"[INFO] Scan progress: {progress}%")
                self.db.save_scan(scan)

            scan.endTime = time.time()
            self.update_scan(scan.id, status=ScanStatus.COMPLETED, endTime=scan.endTime)
            logger.info(f"Scan completed: {scan.id}")

        except Exception as e:
            logger.error(f"Scan error: {scan.id} - {str(e)}")
            self.update_scan(scan.id, status=ScanStatus.ERROR)

    def start_worker_threads(self) -> None:
        """启动后台工作线程"""
        for i in range(3):
            thread = threading.Thread(
                target=self._worker,
                daemon=True,
                name=f"ScanWorker-{i}"
            )
            thread.start()
            logger.info(f"Worker thread started: {thread.name}")

    def _worker(self) -> None:
        """工作线程主循环"""
        while True:
            try:
                task = self.queue.get(timeout=5)
                if task['type'] == 'scan':
                    scan = task['data']
                    self.execute_scan(scan)
            except queue.Empty:
                pass
            except Exception as e:
                logger.error(f"Worker error: {str(e)}")


# ==================== WebSocket连接管理 ====================

class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self._lock = threading.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        """连接新客户端"""
        await websocket.accept()
        with self._lock:
            self.active_connections.append(websocket)
        logger.info(f"Client connected. Total: {len(self.active_connections)}")

    async def disconnect(self, websocket: WebSocket) -> None:
        """断开客户端连接"""
        with self._lock:
            if websocket in self.active_connections:
                self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: Dict[str, Any]) -> None:
        """广播消息给所有连接"""
        disconnected = []
        with self._lock:
            for connection in self.active_connections:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Broadcast error: {str(e)}")
                    disconnected.append(connection)

        # 清理断开连接
        for connection in disconnected:
            await self.disconnect(connection)

    def get_connection_count(self) -> int:
        """获取连接数"""
        with self._lock:
            return len(self.active_connections)


# ==================== FastAPI应用 ====================

app = FastAPI(title="Strix Monitor API", version="1.0.0")

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局对象
task_queue = TaskQueue(max_workers=4)
connection_manager = ConnectionManager()

# 启动事件
@app.on_event("startup")
async def startup_event() -> None:
    """应用启动事件"""
    logger.info("Starting Strix Monitor Server...")
    task_queue.start_worker_threads()
    # 加载之前的扫描记录
    for scan_data in task_queue.db.get_all_scans():
        scan = ScanResult(
            id=scan_data['id'],
            name=scan_data['name'],
            status=ScanStatus(scan_data['status']),
            progress=scan_data['progress'],
            vulnerabilities=scan_data['vulnerabilities'],
            startTime=scan_data['startTime'],
            endTime=scan_data['endTime'],
            target=scan_data['target'],
            instructions=scan_data['instructions'],
        )
        task_queue.scans[scan.id] = scan


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """应用关闭事件"""
    logger.info("Shutting down Strix Monitor Server...")


# ==================== API路由 ====================

@app.get("/api/health")
async def health_check() -> Dict[str, Any]:
    """健康检查"""
    return {
        "status": "healthy",
        "workers": len(task_queue.running_tasks),
        "connections": connection_manager.get_connection_count(),
        "queued_tasks": task_queue.queue.qsize(),
    }


@app.post("/api/scans/start")
async def start_scan(data: Dict[str, Any]) -> Dict[str, Any]:
    """启动新扫描"""
    target = data.get('target', '')
    instructions = data.get('instructions', '')

    if not target:
        raise HTTPException(status_code=400, detail="Target is required")

    scan = ScanResult(
        id=str(uuid.uuid4()),
        name=f"Scan-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        status=ScanStatus.IDLE,
        target=target,
        instructions=instructions,
        startTime=time.time(),
    )

    task_queue.add_task(scan)

    # 广播新扫描事件
    await connection_manager.broadcast({
        "type": "scan_created",
        "data": scan.to_dict()
    })

    logger.info(f"Scan started: {scan.id} - Target: {target}")
    return {"success": True, "scan_id": scan.id, "data": scan.to_dict()}


@app.post("/api/scans/{scan_id}/pause")
async def pause_scan(scan_id: str) -> Dict[str, Any]:
    """暂停扫描"""
    task_queue.pause_scan(scan_id)
    scan = task_queue.get_scan(scan_id)

    if scan:
        await connection_manager.broadcast({
            "type": "scan_paused",
            "data": scan.to_dict()
        })

    return {"success": True, "message": f"Scan {scan_id} paused"}


@app.post("/api/scans/{scan_id}/resume")
async def resume_scan(scan_id: str) -> Dict[str, Any]:
    """恢复扫描"""
    task_queue.resume_scan(scan_id)
    scan = task_queue.get_scan(scan_id)

    if scan:
        await connection_manager.broadcast({
            "type": "scan_resumed",
            "data": scan.to_dict()
        })

    return {"success": True, "message": f"Scan {scan_id} resumed"}


@app.post("/api/scans/{scan_id}/stop")
async def stop_scan(scan_id: str) -> Dict[str, Any]:
    """停止扫描"""
    task_queue.stop_scan(scan_id)
    scan = task_queue.get_scan(scan_id)

    if scan:
        await connection_manager.broadcast({
            "type": "scan_stopped",
            "data": scan.to_dict()
        })

    return {"success": True, "message": f"Scan {scan_id} stopped"}


@app.get("/api/scans")
async def get_all_scans() -> Dict[str, Any]:
    """获取所有扫描"""
    scans = task_queue.get_all_scans()
    return {
        "success": True,
        "count": len(scans),
        "data": [scan.to_dict() for scan in scans]
    }


@app.get("/api/scans/{scan_id}")
async def get_scan(scan_id: str) -> Dict[str, Any]:
    """获取单个扫描"""
    scan = task_queue.get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return {"success": True, "data": scan.to_dict()}


# ==================== WebSocket端点 ====================

@app.websocket("/ws/monitor")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """WebSocket监控端点"""
    await connection_manager.connect(websocket)

    # 发送初始数据
    scans = task_queue.get_all_scans()
    await websocket.send_json({
        "type": "initial_data",
        "data": [scan.to_dict() for scan in scans]
    })

    try:
        while True:
            # 定期发送状态更新
            scans = task_queue.get_all_scans()
            for scan in scans:
                if scan.status == ScanStatus.RUNNING:
                    await websocket.send_json({
                        "type": "progress_update",
                        "data": {
                            "scanId": scan.id,
                            "progress": scan.progress,
                            "vulnerabilities": scan.vulnerabilities
                        }
                    })
            await asyncio.sleep(1)

    except WebSocketDisconnect:
        await connection_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        await connection_manager.disconnect(websocket)


# ==================== 静态文件 ====================

# 提供前端静态文件
frontend_dist = Path(__file__).parent.parent / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        workers=1  # Uvicorn单进程，任务队列使用线程
    )

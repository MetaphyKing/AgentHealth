#!/usr/bin/env python3
"""
AgentHealth - Team Brain Health Monitoring System
Monitors agent activity, detects stuck sessions, tracks efficiency metrics.
"""

import json
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict


@dataclass
class Heartbeat:
    """Represents an agent heartbeat/status update."""
    agent_name: str
    timestamp: float
    status: str  # 'active', 'idle', 'stuck', 'error'
    current_task: Optional[str] = None
    progress: Optional[str] = None
    session_id: Optional[str] = None


@dataclass
class SessionMetrics:
    """Metrics for a completed agent session."""
    agent_name: str
    session_id: str
    task_type: str
    start_time: float
    end_time: float
    success: bool
    cost: float = 0.0
    tokens_used: int = 0
    tools_called: int = 0
    error_message: Optional[str] = None


@dataclass
class HealthAlert:
    """System health alert."""
    alert_type: str  # 'stuck_session', 'high_cost', 'repeated_failure', 'no_heartbeat'
    agent_name: str
    severity: str  # 'warning', 'critical'
    message: str
    timestamp: float
    details: Optional[Dict] = None


class AgentHealth:
    """Monitor Team Brain agent health and system metrics."""
    
    def __init__(self, db_path: Optional[Path] = None):
        """Initialize AgentHealth monitor.
        
        Args:
            db_path: Path to SQLite database (default: ~/.agenthealth.db)
        """
        if db_path is None:
            db_path = Path.home() / '.agenthealth.db'
        
        self.db_path = Path(db_path)
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Heartbeats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS heartbeats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name TEXT NOT NULL,
                timestamp REAL NOT NULL,
                status TEXT NOT NULL,
                current_task TEXT,
                progress TEXT,
                session_id TEXT,
                created_at REAL DEFAULT (julianday('now'))
            )
        ''')
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name TEXT NOT NULL,
                session_id TEXT UNIQUE NOT NULL,
                task_type TEXT NOT NULL,
                start_time REAL NOT NULL,
                end_time REAL,
                success INTEGER,
                cost REAL DEFAULT 0.0,
                tokens_used INTEGER DEFAULT 0,
                tools_called INTEGER DEFAULT 0,
                error_message TEXT,
                created_at REAL DEFAULT (julianday('now'))
            )
        ''')
        
        # Alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_type TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp REAL NOT NULL,
                details TEXT,
                acknowledged INTEGER DEFAULT 0,
                created_at REAL DEFAULT (julianday('now'))
            )
        ''')
        
        # Indexes for performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_heartbeats_agent ON heartbeats(agent_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_heartbeats_time ON heartbeats(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_agent ON sessions(agent_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_acknowledged ON alerts(acknowledged)')
        
        conn.commit()
        conn.close()
    
    # ========================================================================
    # HEARTBEAT MANAGEMENT
    # ========================================================================
    
    def send_heartbeat(self, agent_name: str, status: str, 
                      current_task: Optional[str] = None,
                      progress: Optional[str] = None,
                      session_id: Optional[str] = None) -> bool:
        """Record agent heartbeat.
        
        Args:
            agent_name: Name of agent
            status: Agent status ('active', 'idle', 'stuck', 'error')
            current_task: Current task description
            progress: Progress indicator
            session_id: Associated session ID
            
        Returns:
            True if recorded successfully
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO heartbeats (agent_name, timestamp, status, current_task, progress, session_id)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (agent_name, time.time(), status, current_task, progress, session_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            return False
    
    def get_last_heartbeat(self, agent_name: str) -> Optional[Heartbeat]:
        """Get most recent heartbeat for an agent.
        
        Args:
            agent_name: Name of agent
            
        Returns:
            Heartbeat object or None
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT agent_name, timestamp, status, current_task, progress, session_id
            FROM heartbeats
            WHERE agent_name = ?
            ORDER BY timestamp DESC
            LIMIT 1
        ''', (agent_name,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Heartbeat(*row)
        return None
    
    def get_all_heartbeats(self, since: Optional[float] = None) -> List[Heartbeat]:
        """Get all recent heartbeats.
        
        Args:
            since: Only heartbeats after this timestamp
            
        Returns:
            List of Heartbeat objects
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if since:
            cursor.execute('''
                SELECT agent_name, timestamp, status, current_task, progress, session_id
                FROM heartbeats
                WHERE timestamp > ?
                ORDER BY timestamp DESC
            ''', (since,))
        else:
            cursor.execute('''
                SELECT agent_name, timestamp, status, current_task, progress, session_id
                FROM heartbeats
                ORDER BY timestamp DESC
                LIMIT 100
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [Heartbeat(*row) for row in rows]
    
    # ========================================================================
    # SESSION TRACKING
    # ========================================================================
    
    def start_session(self, agent_name: str, session_id: str, task_type: str) -> bool:
        """Record session start.
        
        Args:
            agent_name: Name of agent
            session_id: Unique session identifier
            task_type: Type of task being performed
            
        Returns:
            True if recorded successfully
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sessions (agent_name, session_id, task_type, start_time)
                VALUES (?, ?, ?, ?)
            ''', (agent_name, session_id, task_type, time.time()))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            return False
    
    def end_session(self, session_id: str, success: bool, 
                   cost: float = 0.0, tokens_used: int = 0,
                   tools_called: int = 0, error_message: Optional[str] = None) -> bool:
        """Record session completion.
        
        Args:
            session_id: Session identifier
            success: Whether session completed successfully
            cost: Dollar cost of session
            tokens_used: Total tokens used
            tools_called: Number of tool calls made
            error_message: Error message if failed
            
        Returns:
            True if recorded successfully
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE sessions
                SET end_time = ?, success = ?, cost = ?, tokens_used = ?, 
                    tools_called = ?, error_message = ?
                WHERE session_id = ?
            ''', (time.time(), 1 if success else 0, cost, tokens_used, 
                  tools_called, error_message, session_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            return False
    
    def get_active_sessions(self) -> List[Dict]:
        """Get all currently active (unfinished) sessions.
        
        Returns:
            List of session dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT agent_name, session_id, task_type, start_time
            FROM sessions
            WHERE end_time IS NULL
            ORDER BY start_time DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                'agent_name': row[0],
                'session_id': row[1],
                'task_type': row[2],
                'start_time': row[3],
                'duration_minutes': (time.time() - row[3]) / 60
            }
            for row in rows
        ]
    
    def get_session_history(self, agent_name: Optional[str] = None, 
                           limit: int = 50) -> List[Dict]:
        """Get session history.
        
        Args:
            agent_name: Filter by agent (None for all)
            limit: Maximum number of sessions
            
        Returns:
            List of session dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if agent_name:
            cursor.execute('''
                SELECT agent_name, session_id, task_type, start_time, end_time, 
                       success, cost, tokens_used, tools_called, error_message
                FROM sessions
                WHERE agent_name = ? AND end_time IS NOT NULL
                ORDER BY start_time DESC
                LIMIT ?
            ''', (agent_name, limit))
        else:
            cursor.execute('''
                SELECT agent_name, session_id, task_type, start_time, end_time, 
                       success, cost, tokens_used, tools_called, error_message
                FROM sessions
                WHERE end_time IS NOT NULL
                ORDER BY start_time DESC
                LIMIT ?
            ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                'agent_name': row[0],
                'session_id': row[1],
                'task_type': row[2],
                'start_time': row[3],
                'end_time': row[4],
                'duration_minutes': (row[4] - row[3]) / 60 if row[4] else None,
                'success': bool(row[5]),
                'cost': row[6],
                'tokens_used': row[7],
                'tools_called': row[8],
                'error_message': row[9]
            }
            for row in rows
        ]
    
    # ========================================================================
    # HEALTH MONITORING & ALERTS
    # ========================================================================
    
    def check_health(self) -> List[HealthAlert]:
        """Run health checks and generate alerts.
        
        Returns:
            List of active health alerts
        """
        alerts = []
        
        # Check for stuck sessions (active > 30 minutes)
        active_sessions = self.get_active_sessions()
        for session in active_sessions:
            if session['duration_minutes'] > 30:
                alerts.append(HealthAlert(
                    alert_type='stuck_session',
                    agent_name=session['agent_name'],
                    severity='warning' if session['duration_minutes'] < 60 else 'critical',
                    message=f"Session running for {session['duration_minutes']:.1f} minutes",
                    timestamp=time.time(),
                    details={'session_id': session['session_id'], 'task_type': session['task_type']}
                ))
        
        # Check for missing heartbeats (>10 minutes since last heartbeat)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT agent_name FROM heartbeats
        ''')
        
        agents = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        cutoff = time.time() - 600  # 10 minutes ago
        
        for agent in agents:
            last_hb = self.get_last_heartbeat(agent)
            if last_hb and last_hb.timestamp < cutoff:
                alerts.append(HealthAlert(
                    alert_type='no_heartbeat',
                    agent_name=agent,
                    severity='warning',
                    message=f"No heartbeat for {(time.time() - last_hb.timestamp) / 60:.1f} minutes",
                    timestamp=time.time(),
                    details=None
                ))
        
        # Check for repeated failures (3+ failures in last 10 sessions)
        for agent in agents:
            history = self.get_session_history(agent, limit=10)
            if len(history) >= 3:
                failures = sum(1 for s in history if not s['success'])
                if failures >= 3:
                    alerts.append(HealthAlert(
                        alert_type='repeated_failure',
                        agent_name=agent,
                        severity='warning',
                        message=f"{failures} failures in last {len(history)} sessions",
                        timestamp=time.time(),
                        details={'failure_rate': failures / len(history)}
                    ))
        
        # Save alerts to database
        for alert in alerts:
            self._save_alert(alert)
        
        return alerts
    
    def _save_alert(self, alert: HealthAlert):
        """Save alert to database."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            details_json = json.dumps(alert.details) if alert.details else None
            
            cursor.execute('''
                INSERT INTO alerts (alert_type, agent_name, severity, message, timestamp, details)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (alert.alert_type, alert.agent_name, alert.severity, 
                  alert.message, alert.timestamp, details_json))
            
            conn.commit()
            conn.close()
        except Exception:
            pass
    
    def get_alerts(self, acknowledged: bool = False) -> List[Dict]:
        """Get health alerts.
        
        Args:
            acknowledged: Include acknowledged alerts
            
        Returns:
            List of alert dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if acknowledged:
            cursor.execute('''
                SELECT id, alert_type, agent_name, severity, message, timestamp, details, acknowledged
                FROM alerts
                ORDER BY timestamp DESC
                LIMIT 50
            ''')
        else:
            cursor.execute('''
                SELECT id, alert_type, agent_name, severity, message, timestamp, details, acknowledged
                FROM alerts
                WHERE acknowledged = 0
                ORDER BY timestamp DESC
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': row[0],
                'alert_type': row[1],
                'agent_name': row[2],
                'severity': row[3],
                'message': row[4],
                'timestamp': row[5],
                'details': json.loads(row[6]) if row[6] else None,
                'acknowledged': bool(row[7])
            }
            for row in rows
        ]
    
    def acknowledge_alert(self, alert_id: int) -> bool:
        """Acknowledge (dismiss) an alert.
        
        Args:
            alert_id: Alert ID to acknowledge
            
        Returns:
            True if successful
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE alerts
                SET acknowledged = 1
                WHERE id = ?
            ''', (alert_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    # ========================================================================
    # ANALYTICS & REPORTING
    # ========================================================================
    
    def get_agent_stats(self, agent_name: str) -> Dict:
        """Get comprehensive statistics for an agent.
        
        Args:
            agent_name: Name of agent
            
        Returns:
            Dictionary of statistics
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Overall stats
        cursor.execute('''
            SELECT 
                COUNT(*) as total_sessions,
                SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as successful,
                AVG(CASE WHEN end_time IS NOT NULL THEN (end_time - start_time) / 60 ELSE NULL END) as avg_duration_min,
                SUM(cost) as total_cost,
                SUM(tokens_used) as total_tokens,
                AVG(tools_called) as avg_tools
            FROM sessions
            WHERE agent_name = ?
        ''', (agent_name,))
        
        row = cursor.fetchone()
        
        stats = {
            'agent_name': agent_name,
            'total_sessions': row[0] or 0,
            'successful_sessions': row[1] or 0,
            'failed_sessions': (row[0] or 0) - (row[1] or 0),
            'success_rate': (row[1] / row[0]) if row[0] else 0.0,
            'avg_duration_minutes': row[2] or 0.0,
            'total_cost': row[3] or 0.0,
            'total_tokens': row[4] or 0,
            'avg_tools_per_session': row[5] or 0.0,
            'cost_per_success': (row[3] / row[1]) if row[1] else 0.0
        }
        
        # Last heartbeat
        last_hb = self.get_last_heartbeat(agent_name)
        if last_hb:
            stats['last_heartbeat'] = {
                'timestamp': last_hb.timestamp,
                'minutes_ago': (time.time() - last_hb.timestamp) / 60,
                'status': last_hb.status,
                'current_task': last_hb.current_task
            }
        
        conn.close()
        return stats
    
    def get_system_stats(self) -> Dict:
        """Get system-wide statistics.
        
        Returns:
            Dictionary of system statistics
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Overall system stats
        cursor.execute('''
            SELECT 
                COUNT(*) as total_sessions,
                SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as successful,
                SUM(cost) as total_cost,
                SUM(tokens_used) as total_tokens
            FROM sessions
        ''')
        
        row = cursor.fetchone()
        
        stats = {
            'total_sessions': row[0] or 0,
            'successful_sessions': row[1] or 0,
            'failed_sessions': (row[0] or 0) - (row[1] or 0),
            'system_success_rate': (row[1] / row[0]) if row[0] else 0.0,
            'total_cost': row[2] or 0.0,
            'total_tokens': row[3] or 0
        }
        
        # Active sessions count
        stats['active_sessions'] = len(self.get_active_sessions())
        
        # Agent breakdown
        cursor.execute('''
            SELECT DISTINCT agent_name FROM sessions
        ''')
        
        agents = [row[0] for row in cursor.fetchall()]
        stats['total_agents'] = len(agents)
        stats['agent_breakdown'] = {agent: self.get_agent_stats(agent) for agent in agents}
        
        conn.close()
        return stats
    
    def get_efficiency_report(self) -> Dict:
        """Generate efficiency report comparing agents.
        
        Returns:
            Dictionary with efficiency metrics per agent
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT agent_name FROM sessions
        ''')
        
        agents = [row[0] for row in cursor.fetchall()]
        
        report = {}
        for agent in agents:
            stats = self.get_agent_stats(agent)
            report[agent] = {
                'success_rate': stats['success_rate'],
                'avg_duration_minutes': stats['avg_duration_minutes'],
                'cost_per_success': stats['cost_per_success'],
                'total_sessions': stats['total_sessions'],
                'efficiency_score': self._calculate_efficiency_score(stats)
            }
        
        conn.close()
        return report
    
    def _calculate_efficiency_score(self, stats: Dict) -> float:
        """Calculate efficiency score (0-100) based on success rate, speed, cost.
        
        Args:
            stats: Agent statistics
            
        Returns:
            Efficiency score (higher is better)
        """
        if stats['total_sessions'] < 3:
            return 0.0  # Not enough data
        
        # Weighted scoring: 50% success rate, 30% speed, 20% cost
        success_score = stats['success_rate'] * 50
        
        # Speed score (faster is better, cap at 30 min)
        speed_score = max(0, 30 - min(stats['avg_duration_minutes'], 30))
        
        # Cost score (cheaper is better, cap at $5)
        cost_score = max(0, 20 - min(stats['cost_per_success'] * 4, 20))
        
        return success_score + speed_score + cost_score


def main():
    """CLI interface for AgentHealth."""
    import sys
    
    if len(sys.argv) < 2:
        print("AgentHealth - Team Brain Health Monitoring")
        print("")
        print("Usage:")
        print("  agenthealth.py heartbeat <agent> <status> [task] [progress] [session_id]")
        print("  agenthealth.py start-session <agent> <session_id> <task_type>")
        print("  agenthealth.py end-session <session_id> <success> [cost] [tokens] [tools]")
        print("  agenthealth.py check-health")
        print("  agenthealth.py alerts")
        print("  agenthealth.py active")
        print("  agenthealth.py stats <agent>")
        print("  agenthealth.py system")
        print("  agenthealth.py efficiency")
        return
    
    health = AgentHealth()
    command = sys.argv[1]
    
    if command == 'heartbeat':
        agent = sys.argv[2]
        status = sys.argv[3]
        task = sys.argv[4] if len(sys.argv) > 4 else None
        progress = sys.argv[5] if len(sys.argv) > 5 else None
        session_id = sys.argv[6] if len(sys.argv) > 6 else None
        
        if health.send_heartbeat(agent, status, task, progress, session_id):
            print(f"✓ Heartbeat recorded for {agent}")
        else:
            print(f"✗ Failed to record heartbeat")
    
    elif command == 'start-session':
        agent = sys.argv[2]
        session_id = sys.argv[3]
        task_type = sys.argv[4]
        
        if health.start_session(agent, session_id, task_type):
            print(f"✓ Session started: {session_id}")
        else:
            print(f"✗ Failed to start session")
    
    elif command == 'end-session':
        session_id = sys.argv[2]
        success = sys.argv[3].lower() in ['true', '1', 'yes']
        cost = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
        tokens = int(sys.argv[5]) if len(sys.argv) > 5 else 0
        tools = int(sys.argv[6]) if len(sys.argv) > 6 else 0
        
        if health.end_session(session_id, success, cost, tokens, tools):
            print(f"✓ Session ended: {session_id}")
        else:
            print(f"✗ Failed to end session")
    
    elif command == 'check-health':
        alerts = health.check_health()
        if alerts:
            print(f"⚠ {len(alerts)} health alert(s):")
            for alert in alerts:
                print(f"  [{alert.severity.upper()}] {alert.agent_name}: {alert.message}")
        else:
            print("✓ All systems healthy")
    
    elif command == 'alerts':
        alerts = health.get_alerts()
        if alerts:
            print(f"Active Alerts ({len(alerts)}):")
            for alert in alerts:
                print(f"  [{alert['severity'].upper()}] {alert['agent_name']}: {alert['message']}")
        else:
            print("No active alerts")
    
    elif command == 'active':
        sessions = health.get_active_sessions()
        if sessions:
            print(f"Active Sessions ({len(sessions)}):")
            for session in sessions:
                print(f"  {session['agent_name']}: {session['task_type']} ({session['duration_minutes']:.1f} min)")
        else:
            print("No active sessions")
    
    elif command == 'stats':
        agent = sys.argv[2]
        stats = health.get_agent_stats(agent)
        print(f"\nAgent: {agent}")
        print(f"  Sessions: {stats['total_sessions']} ({stats['successful_sessions']} successful)")
        print(f"  Success Rate: {stats['success_rate']:.1%}")
        print(f"  Avg Duration: {stats['avg_duration_minutes']:.1f} min")
        print(f"  Total Cost: ${stats['total_cost']:.2f}")
        print(f"  Cost/Success: ${stats['cost_per_success']:.2f}")
    
    elif command == 'system':
        stats = health.get_system_stats()
        print(f"\nSystem Statistics:")
        print(f"  Total Sessions: {stats['total_sessions']}")
        print(f"  Success Rate: {stats['system_success_rate']:.1%}")
        print(f"  Active Now: {stats['active_sessions']}")
        print(f"  Total Cost: ${stats['total_cost']:.2f}")
        print(f"  Agents: {stats['total_agents']}")
    
    elif command == 'efficiency':
        report = health.get_efficiency_report()
        print("\nEfficiency Report:")
        for agent, metrics in sorted(report.items(), key=lambda x: x[1]['efficiency_score'], reverse=True):
            print(f"\n  {agent}:")
            print(f"    Efficiency Score: {metrics['efficiency_score']:.1f}/100")
            print(f"    Success Rate: {metrics['success_rate']:.1%}")
            print(f"    Avg Duration: {metrics['avg_duration_minutes']:.1f} min")
            print(f"    Cost/Success: ${metrics['cost_per_success']:.2f}")


if __name__ == '__main__':
    main()

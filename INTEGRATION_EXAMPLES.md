# AgentHealth - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

AgentHealth is designed to work seamlessly with other Team Brain tools. This document provides **copy-paste-ready code examples** for common integration patterns.

**Why Integrate?**
- Correlate health data with other metrics
- Automate alerts and notifications
- Build comprehensive monitoring dashboards
- Enable proactive issue detection

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: AgentHealth + SynapseLink](#pattern-1-agenthealth--synapselink)
2. [Pattern 2: AgentHealth + SessionReplay](#pattern-2-agenthealth--sessionreplay)
3. [Pattern 3: AgentHealth + TaskQueuePro](#pattern-3-agenthealth--taskqueuepro)
4. [Pattern 4: AgentHealth + MemoryBridge](#pattern-4-agenthealth--memorybridge)
5. [Pattern 5: AgentHealth + TokenTracker](#pattern-5-agenthealth--tokentracker)
6. [Pattern 6: AgentHealth + CollabSession](#pattern-6-agenthealth--collabsession)
7. [Pattern 7: AgentHealth + ConfigManager](#pattern-7-agenthealth--configmanager)
8. [Pattern 8: AgentHealth + ToolRegistry](#pattern-8-agenthealth--toolregistry)
9. [Pattern 9: Automated Health Monitoring](#pattern-9-automated-health-monitoring)
10. [Pattern 10: Full Team Brain Dashboard](#pattern-10-full-team-brain-dashboard)

---

## Pattern 1: AgentHealth + SynapseLink

**Use Case:** Send automated alerts when health issues are detected

**Why:** Keep team informed of critical issues without manual monitoring

**Code:**

```python
#!/usr/bin/env python3
"""
Automated health alerting via SynapseLink.
Run periodically (cron/scheduler) to catch issues early.
"""

import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\SynapseLink')

from agenthealth import AgentHealth
from synapselink import quick_send

def check_and_alert():
    """Check health and send alerts for critical issues."""
    health = AgentHealth()
    
    # Run health checks
    alerts = health.check_health()
    
    if not alerts:
        print("[OK] No health issues detected")
        return
    
    # Separate by severity
    critical = [a for a in alerts if a.severity == 'critical']
    warnings = [a for a in alerts if a.severity == 'warning']
    
    # Send critical alerts immediately
    if critical:
        message = "CRITICAL HEALTH ALERTS:\n\n"
        for alert in critical:
            message += f"[{alert.alert_type}] {alert.agent_name}\n"
            message += f"  {alert.message}\n"
            if alert.details:
                message += f"  Details: {alert.details}\n"
            message += "\n"
        
        quick_send(
            "FORGE,LOGAN",
            "CRITICAL: Team Brain Health Alert",
            message,
            priority="HIGH"
        )
        print(f"[!] Sent {len(critical)} critical alert(s)")
    
    # Send warning summary (less urgent)
    if warnings:
        message = f"Health Warnings ({len(warnings)}):\n\n"
        for alert in warnings:
            message += f"- {alert.agent_name}: {alert.message}\n"
        
        quick_send(
            "FORGE",
            "Warning: Team Brain Health Summary",
            message,
            priority="NORMAL"
        )
        print(f"[i] Sent {len(warnings)} warning(s)")

if __name__ == "__main__":
    check_and_alert()
```

**Result:** Team gets notified of issues automatically, enabling faster response.

---

## Pattern 2: AgentHealth + SessionReplay

**Use Case:** Correlate health metrics with session recordings for debugging

**Why:** When a session fails, you need both health data AND detailed replay

**Code:**

```python
#!/usr/bin/env python3
"""
Correlated session tracking with health monitoring.
Use same session ID for both systems to enable cross-referencing.
"""

import sys
import time
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\SessionReplay')

from agenthealth import AgentHealth
from sessionreplay import SessionReplay

def run_tracked_session(agent_name: str, task_description: str):
    """Run a session tracked by both AgentHealth and SessionReplay."""
    health = AgentHealth()
    replay = SessionReplay()
    
    # Create shared session ID
    session_id = f"{agent_name.lower()}_{int(time.time())}"
    
    # Start tracking in both systems
    health.start_session(agent_name, session_id, 'tracked_task')
    health.send_heartbeat(agent_name, 'active', task_description, '0%', session_id)
    
    replay.start_session(agent_name, task=task_description, session_id=session_id)
    replay.log_input(session_id, f"Starting: {task_description}")
    
    try:
        # Phase 1
        health.send_heartbeat(agent_name, 'active', task_description, '25%', session_id)
        replay.log_tool_call(session_id, "phase_1", {"status": "started"}, {"status": "complete"})
        
        # Phase 2
        health.send_heartbeat(agent_name, 'active', task_description, '50%', session_id)
        replay.log_tool_call(session_id, "phase_2", {"status": "started"}, {"status": "complete"})
        
        # Phase 3
        health.send_heartbeat(agent_name, 'active', task_description, '75%', session_id)
        replay.log_tool_call(session_id, "phase_3", {"status": "started"}, {"status": "complete"})
        
        # Complete
        health.end_session(session_id, success=True, cost=0.50, tokens_used=5000)
        health.send_heartbeat(agent_name, 'idle', 'Task complete', '100%', session_id)
        
        replay.log_output(session_id, "Task completed successfully")
        replay.end_session(session_id, status='COMPLETED')
        
        print(f"[OK] Session {session_id} completed successfully")
        return True
        
    except Exception as e:
        # Record failure in both systems
        health.end_session(session_id, success=False, error_message=str(e))
        health.send_heartbeat(agent_name, 'error', f'Failed: {e}', session_id=session_id)
        
        replay.log_error(session_id, str(e))
        replay.end_session(session_id, status='FAILED')
        
        print(f"[X] Session {session_id} failed: {e}")
        return False

# Usage
if __name__ == "__main__":
    run_tracked_session('ATLAS', 'Building test tool')
```

**Result:** Full correlation between health metrics and detailed session replay for debugging.

---

## Pattern 3: AgentHealth + TaskQueuePro

**Use Case:** Monitor task execution health and track queue performance

**Why:** Ensure tasks are progressing and detect stuck executions

**Code:**

```python
#!/usr/bin/env python3
"""
Task queue monitoring with health tracking.
Every task gets health monitoring automatically.
"""

import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\TaskQueuePro')

from agenthealth import AgentHealth
from taskqueuepro import TaskQueuePro

class HealthMonitoredQueue:
    """Task queue with automatic health monitoring."""
    
    def __init__(self):
        self.health = AgentHealth()
        self.queue = TaskQueuePro()
    
    def create_task(self, title: str, agent: str, priority: int = 2, **kwargs):
        """Create a task and set up health tracking."""
        task = self.queue.create_task(
            title=title,
            agent=agent,
            priority=priority,
            **kwargs
        )
        return task
    
    def start_task(self, task_id: str, agent: str):
        """Start a task with health tracking."""
        # Start in queue
        self.queue.start_task(task_id)
        
        # Start health tracking
        session_id = f"task_{task_id}"
        self.health.start_session(agent, session_id, 'task_execution')
        self.health.send_heartbeat(agent, 'active', f'Task {task_id}', '0%', session_id)
        
        return session_id
    
    def update_progress(self, agent: str, session_id: str, progress: str, description: str = None):
        """Update task progress."""
        self.health.send_heartbeat(agent, 'active', description or f'Working', progress, session_id)
    
    def complete_task(self, task_id: str, session_id: str, success: bool, 
                      cost: float = 0.0, tokens: int = 0, error: str = None):
        """Complete a task with health metrics."""
        # Complete in queue
        if success:
            self.queue.complete_task(task_id)
        else:
            self.queue.fail_task(task_id, error=error)
        
        # End health tracking
        self.health.end_session(session_id, success=success, cost=cost, 
                               tokens_used=tokens, error_message=error)
    
    def get_health_status(self):
        """Get combined queue and health status."""
        alerts = self.health.check_health()
        pending = self.queue.list_tasks(status='pending')
        active = self.health.get_active_sessions()
        
        return {
            'health_alerts': len(alerts),
            'pending_tasks': len(pending),
            'active_sessions': len(active),
            'healthy': len(alerts) == 0
        }

# Usage
if __name__ == "__main__":
    mq = HealthMonitoredQueue()
    
    # Create and execute a task
    task = mq.create_task("Build tool", "ATLAS", priority=2)
    session_id = mq.start_task(task.id, "ATLAS")
    
    # Update progress
    mq.update_progress("ATLAS", session_id, "50%", "Writing code")
    
    # Complete
    mq.complete_task(task.id, session_id, success=True, cost=0.50, tokens=5000)
    
    # Check status
    status = mq.get_health_status()
    print(f"[i] Status: {status}")
```

**Result:** Every task is automatically health-monitored with stuck detection.

---

## Pattern 4: AgentHealth + MemoryBridge

**Use Case:** Store health metrics in shared memory for cross-agent access

**Why:** Allow any agent to check team health without direct database access

**Code:**

```python
#!/usr/bin/env python3
"""
Store health metrics in shared memory for cross-agent access.
"""

import sys
from datetime import datetime
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\MemoryBridge')

from agenthealth import AgentHealth
from memorybridge import MemoryBridge

def sync_health_to_memory():
    """Sync current health data to shared memory."""
    health = AgentHealth()
    memory = MemoryBridge()
    
    # Get current data
    efficiency = health.get_efficiency_report()
    system_stats = health.get_system_stats()
    alerts = health.check_health()
    
    # Store in shared memory
    memory.set('team_efficiency', efficiency, namespace='health')
    memory.set('system_stats', system_stats, namespace='health')
    memory.set('alert_count', len(alerts), namespace='health')
    memory.set('last_sync', datetime.now().isoformat(), namespace='health')
    
    # Store critical status
    critical_count = len([a for a in alerts if a.severity == 'critical'])
    memory.set('critical_alerts', critical_count, namespace='health')
    memory.set('system_healthy', critical_count == 0, namespace='health')
    
    memory.sync()
    print(f"[OK] Health data synced to memory")
    print(f"  Efficiency records: {len(efficiency)}")
    print(f"  Active alerts: {len(alerts)}")
    print(f"  System healthy: {critical_count == 0}")

def read_health_from_memory():
    """Read health data from shared memory (any agent can do this)."""
    memory = MemoryBridge()
    
    # Read cached health data
    is_healthy = memory.get('system_healthy', namespace='health')
    last_sync = memory.get('last_sync', namespace='health')
    efficiency = memory.get('team_efficiency', namespace='health')
    
    print(f"[i] Health data (synced: {last_sync})")
    print(f"  System healthy: {is_healthy}")
    if efficiency:
        for agent, metrics in efficiency.items():
            print(f"  {agent}: {metrics.get('efficiency_score', 0):.1f}/100")

if __name__ == "__main__":
    # Sync (run periodically)
    sync_health_to_memory()
    
    # Read (any agent can do this)
    read_health_from_memory()
```

**Result:** Health data available to all agents via shared memory.

---

## Pattern 5: AgentHealth + TokenTracker

**Use Case:** Correlate health metrics with token usage for cost analysis

**Why:** Understand the relationship between efficiency and spending

**Code:**

```python
#!/usr/bin/env python3
"""
Combined health and token analysis for comprehensive cost tracking.
"""

import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\TokenTracker')

from agenthealth import AgentHealth
from tokentracker import TokenTracker

def generate_cost_efficiency_report():
    """Generate combined cost and efficiency report."""
    health = AgentHealth()
    tracker = TokenTracker()
    
    print("=" * 60)
    print("TEAM BRAIN COST EFFICIENCY REPORT")
    print("=" * 60)
    
    # Get health efficiency
    efficiency = health.get_efficiency_report()
    
    for agent in ['FORGE', 'ATLAS', 'BOLT', 'CLIO', 'NEXUS']:
        health_data = efficiency.get(agent, {})
        token_data = tracker.get_agent_summary(agent) if hasattr(tracker, 'get_agent_summary') else {}
        
        print(f"\n{agent}:")
        print(f"  Health Metrics:")
        print(f"    Success Rate: {health_data.get('success_rate', 0):.1%}")
        print(f"    Efficiency Score: {health_data.get('efficiency_score', 0):.1f}/100")
        print(f"    Avg Duration: {health_data.get('avg_duration_minutes', 0):.1f} min")
        print(f"  Cost Metrics:")
        print(f"    Cost/Success: ${health_data.get('cost_per_success', 0):.2f}")
        print(f"    Total Cost: ${health_data.get('total_cost', 0):.2f}")
        if token_data:
            print(f"    Tokens Used: {token_data.get('total_tokens', 'N/A')}")
    
    # Summary
    system = health.get_system_stats()
    print("\n" + "=" * 60)
    print("SUMMARY:")
    print(f"  Total Sessions: {system['total_sessions']}")
    print(f"  System Success Rate: {system['system_success_rate']:.1%}")
    print(f"  Total Cost: ${system['total_cost']:.2f}")
    print("=" * 60)

if __name__ == "__main__":
    generate_cost_efficiency_report()
```

**Result:** Complete picture of team efficiency including health and cost metrics.

---

## Pattern 6: AgentHealth + CollabSession

**Use Case:** Monitor health during multi-agent collaborative sessions

**Why:** Track contribution and detect issues in collaborative work

**Code:**

```python
#!/usr/bin/env python3
"""
Health monitoring for collaborative multi-agent sessions.
"""

import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\CollabSession')

from agenthealth import AgentHealth
from collabsession import CollabSession

class HealthMonitoredCollab:
    """Collaborative session with health monitoring for all participants."""
    
    def __init__(self):
        self.health = AgentHealth()
        self.collab = CollabSession()
    
    def start_collaboration(self, name: str, participants: list):
        """Start a collaborative session with health tracking for all."""
        # Start collab session
        collab_id = self.collab.start_session(name, participants=participants)
        
        # Start health tracking for each participant
        for agent in participants:
            session_id = f"{collab_id}_{agent.lower()}"
            self.health.start_session(agent, session_id, 'collaboration')
            self.health.send_heartbeat(agent, 'active', f'Collab: {name}', '0%', session_id)
        
        return collab_id
    
    def update_participant(self, collab_id: str, agent: str, progress: str, task: str):
        """Update a participant's progress."""
        session_id = f"{collab_id}_{agent.lower()}"
        self.health.send_heartbeat(agent, 'active', task, progress, session_id)
    
    def complete_participant(self, collab_id: str, agent: str, success: bool, 
                            cost: float = 0.0, tokens: int = 0):
        """Mark a participant's contribution complete."""
        session_id = f"{collab_id}_{agent.lower()}"
        self.health.end_session(session_id, success=success, cost=cost, tokens_used=tokens)
        self.health.send_heartbeat(agent, 'idle', 'Contribution complete', '100%', session_id)
    
    def end_collaboration(self, collab_id: str, participants: list):
        """End the collaborative session."""
        self.collab.end_session(collab_id)
        
        # Ensure all health sessions are closed
        for agent in participants:
            session_id = f"{collab_id}_{agent.lower()}"
            # Check if session is still active
            active = self.health.get_active_sessions()
            if any(s['session_id'] == session_id for s in active):
                self.health.end_session(session_id, success=True)
    
    def get_collab_health(self, collab_id: str, participants: list):
        """Get health status for all participants."""
        status = {}
        for agent in participants:
            stats = self.health.get_agent_stats(agent)
            status[agent] = {
                'success_rate': stats.get('success_rate', 0),
                'efficiency': stats.get('efficiency_score', 0)
            }
        return status

# Usage
if __name__ == "__main__":
    collab = HealthMonitoredCollab()
    
    # Start collaboration
    collab_id = collab.start_collaboration("Complex Task", ['FORGE', 'ATLAS', 'BOLT'])
    
    # Update progress
    collab.update_participant(collab_id, 'FORGE', '50%', 'Planning')
    collab.update_participant(collab_id, 'ATLAS', '30%', 'Implementing')
    collab.update_participant(collab_id, 'BOLT', '25%', 'Testing')
    
    # Complete contributions
    collab.complete_participant(collab_id, 'FORGE', True, cost=0.30)
    collab.complete_participant(collab_id, 'ATLAS', True, cost=0.50)
    collab.complete_participant(collab_id, 'BOLT', True, cost=0.0)  # Bolt is free!
    
    # End collaboration
    collab.end_collaboration(collab_id, ['FORGE', 'ATLAS', 'BOLT'])
```

**Result:** Full health monitoring during collaborative sessions.

---

## Pattern 7: AgentHealth + ConfigManager

**Use Case:** Configure health monitoring thresholds via central config

**Why:** Customize alert thresholds without code changes

**Code:**

```python
#!/usr/bin/env python3
"""
Configurable health monitoring using ConfigManager.
"""

import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\ConfigManager')

from agenthealth import AgentHealth
from configmanager import ConfigManager

# Default health configuration
DEFAULT_HEALTH_CONFIG = {
    'stuck_session_warning_minutes': 30,
    'stuck_session_critical_minutes': 60,
    'silent_agent_minutes': 10,
    'repeated_failure_threshold': 3,
    'alert_recipients': ['FORGE', 'LOGAN'],
    'enable_auto_alerts': True
}

def get_health_config():
    """Get health monitoring configuration."""
    config = ConfigManager()
    return config.get('agenthealth', DEFAULT_HEALTH_CONFIG)

def run_configured_health_check():
    """Run health check with configured thresholds."""
    health = AgentHealth()
    cfg = get_health_config()
    
    print(f"[i] Running health check with config:")
    print(f"  Stuck warning: {cfg['stuck_session_warning_minutes']} min")
    print(f"  Stuck critical: {cfg['stuck_session_critical_minutes']} min")
    
    # Run checks (AgentHealth uses its defaults, but you could extend it)
    alerts = health.check_health()
    
    if cfg['enable_auto_alerts'] and alerts:
        print(f"[!] Would alert: {cfg['alert_recipients']}")
    
    return alerts

if __name__ == "__main__":
    alerts = run_configured_health_check()
    print(f"[i] Found {len(alerts)} alert(s)")
```

**Result:** Customizable health monitoring via central configuration.

---

## Pattern 8: AgentHealth + ToolRegistry

**Use Case:** Register and discover health monitoring capabilities

**Why:** Let agents discover and use AgentHealth automatically

**Code:**

```python
#!/usr/bin/env python3
"""
Register AgentHealth in ToolRegistry for discoverability.
"""

import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\ToolRegistry')

from agenthealth import AgentHealth
from toolregistry import ToolRegistry

def discover_monitoring_tools():
    """Discover monitoring tools including AgentHealth."""
    registry = ToolRegistry()
    
    # Search for monitoring capabilities
    monitoring = registry.search_tools("health monitoring system")
    
    print("[i] Available monitoring tools:")
    for tool in monitoring:
        print(f"  - {tool['name']}: {tool['purpose']}")
        print(f"    Quality: {tool.get('quality_score', 'N/A')}/100")

def recommend_for_task():
    """Get tool recommendations for monitoring task."""
    registry = ToolRegistry()
    
    recommendations = registry.recommend_tools("monitor agent health and detect stuck sessions")
    
    print("[i] Recommended tools for monitoring:")
    for rec in recommendations:
        print(f"  - {rec['name']}: {rec.get('reason', 'Matches criteria')}")

if __name__ == "__main__":
    discover_monitoring_tools()
    print()
    recommend_for_task()
```

**Result:** AgentHealth discoverable via ToolRegistry.

---

## Pattern 9: Automated Health Monitoring

**Use Case:** Continuous automated monitoring with alerts

**Why:** Set-and-forget health monitoring

**Code:**

```python
#!/usr/bin/env python3
"""
Automated health monitoring script.
Run as background service or cron job.
"""

import sys
import time
from datetime import datetime
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\SynapseLink')

from agenthealth import AgentHealth
from synapselink import quick_send

CHECK_INTERVAL_SECONDS = 300  # 5 minutes
ALERT_COOLDOWN_SECONDS = 1800  # 30 minutes between repeated alerts

last_alert_time = {}

def should_alert(alert_key: str) -> bool:
    """Check if we should send an alert (respecting cooldown)."""
    now = time.time()
    last = last_alert_time.get(alert_key, 0)
    if now - last > ALERT_COOLDOWN_SECONDS:
        last_alert_time[alert_key] = now
        return True
    return False

def monitor_loop():
    """Main monitoring loop."""
    health = AgentHealth()
    
    print(f"[i] Starting health monitor (interval: {CHECK_INTERVAL_SECONDS}s)")
    
    while True:
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Run health checks
            alerts = health.check_health()
            
            if alerts:
                print(f"[{timestamp}] {len(alerts)} alert(s) detected")
                
                for alert in alerts:
                    alert_key = f"{alert.alert_type}_{alert.agent_name}"
                    
                    if alert.severity == 'critical' and should_alert(alert_key):
                        quick_send(
                            "FORGE,LOGAN",
                            f"CRITICAL: {alert.agent_name} Health",
                            f"{alert.message}\n\nDetected at: {timestamp}",
                            priority="HIGH"
                        )
                        print(f"  [!] Critical alert sent: {alert_key}")
            else:
                print(f"[{timestamp}] All systems healthy")
            
        except Exception as e:
            print(f"[{timestamp}] Monitor error: {e}")
        
        time.sleep(CHECK_INTERVAL_SECONDS)

if __name__ == "__main__":
    monitor_loop()
```

**Result:** Continuous automated monitoring with smart alerting.

---

## Pattern 10: Full Team Brain Dashboard

**Use Case:** Comprehensive dashboard combining all integrations

**Why:** Single view of entire Team Brain health

**Code:**

```python
#!/usr/bin/env python3
"""
Full Team Brain health dashboard.
Combines AgentHealth with multiple tools for comprehensive view.
"""

import sys
from datetime import datetime
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')

from agenthealth import AgentHealth

def display_dashboard():
    """Display comprehensive health dashboard."""
    health = AgentHealth()
    
    print("\n" + "=" * 70)
    print("TEAM BRAIN HEALTH DASHBOARD")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # 1. Health Alerts
    alerts = health.check_health()
    print("\n[1] HEALTH ALERTS")
    print("-" * 40)
    if alerts:
        for alert in alerts:
            severity_icon = "[!!]" if alert.severity == 'critical' else "[!]"
            print(f"  {severity_icon} {alert.agent_name}: {alert.message}")
    else:
        print("  [OK] No active alerts - all systems healthy!")
    
    # 2. Active Sessions
    active = health.get_active_sessions()
    print("\n[2] ACTIVE SESSIONS")
    print("-" * 40)
    if active:
        for session in active:
            duration = session.get('duration_minutes', 0)
            status = "[!]" if duration > 30 else "[OK]"
            print(f"  {status} {session['agent_name']}: {session['task_type']} ({duration:.0f} min)")
    else:
        print("  No active sessions")
    
    # 3. Efficiency Leaderboard
    efficiency = health.get_efficiency_report()
    print("\n[3] EFFICIENCY LEADERBOARD")
    print("-" * 40)
    sorted_agents = sorted(efficiency.items(), 
                          key=lambda x: x[1].get('efficiency_score', 0), 
                          reverse=True)
    for i, (agent, metrics) in enumerate(sorted_agents[:5], 1):
        score = metrics.get('efficiency_score', 0)
        success = metrics.get('success_rate', 0)
        cost = metrics.get('cost_per_success', 0)
        print(f"  {i}. {agent}: {score:.1f}/100 "
              f"({success:.0%} success, ${cost:.2f}/success)")
    
    # 4. System Stats
    system = health.get_system_stats()
    print("\n[4] SYSTEM STATISTICS")
    print("-" * 40)
    print(f"  Total Sessions: {system['total_sessions']}")
    print(f"  Successful: {system['successful_sessions']}")
    print(f"  Success Rate: {system['system_success_rate']:.1%}")
    print(f"  Total Cost: ${system['total_cost']:.2f}")
    print(f"  Active Agents: {system['total_agents']}")
    
    # 5. Agent Breakdown
    print("\n[5] AGENT BREAKDOWN")
    print("-" * 40)
    for agent, count in system.get('agent_breakdown', {}).items():
        print(f"  {agent}: {count} sessions")
    
    print("\n" + "=" * 70)
    print("Dashboard complete. Run periodically for continuous monitoring.")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    display_dashboard()
```

**Result:** Comprehensive single-view dashboard of Team Brain health.

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. [x] SynapseLink - Alert notifications
2. [x] SessionReplay - Debugging correlation
3. [ ] Automated monitoring script

**Week 2 (Productivity):**
4. [ ] TaskQueuePro - Task monitoring
5. [ ] MemoryBridge - Shared metrics
6. [ ] Full dashboard

**Week 3 (Advanced):**
7. [ ] CollabSession - Multi-agent tracking
8. [ ] TokenTracker - Cost correlation
9. [ ] ConfigManager - Custom thresholds

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**
```python
# Ensure paths are correct
import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
from agenthealth import AgentHealth
```

**Database Conflicts:**
```python
# Use separate databases if needed
health = AgentHealth(db_path='/custom/path/health.db')
```

**Permission Issues:**
```python
# Check database location
from pathlib import Path
db_path = Path.home() / '.agenthealth.db'
print(f"Database: {db_path}")
print(f"Exists: {db_path.exists()}")
```

---

**Last Updated:** January 2026  
**Maintained By:** Atlas / Forge (Team Brain)  
**For:** Logan Smith / Metaphy LLC

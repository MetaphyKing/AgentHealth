<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/4ea19e34-f3ff-45fe-a145-fff5bfac05e4" />

# AgentHealth v1.0

**Monitor Team Brain system health - detect stuck agents, track efficiency, prevent failures.**

AgentHealth is a comprehensive monitoring system for multi-agent AI teams. It tracks agent activity through heartbeats, monitors session performance, detects stuck or failing agents, and provides efficiency analytics to optimize Team Brain operations.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-success.svg)](requirements.txt)

---

## 🎯 **What It Does**

**Problem:** With multiple AI agents (Forge, Bolt, Clio, Nexus, etc.) working autonomously, you need visibility into:
- Is an agent stuck on a task for 30+ minutes?
- Which agents have the best success rates?
- What's the cost-per-success for each agent?
- Are there repeated failures indicating a systemic issue?
- Is an agent still active or has it gone silent?

**Solution:** AgentHealth solves this by:
- ✅ **Heartbeat Monitoring** - Track agent status in real-time
- ✅ **Session Tracking** - Monitor task duration, success/failure, costs
- ✅ **Automatic Alerts** - Detect stuck sessions, repeated failures, silent agents
- ✅ **Efficiency Analytics** - Compare agent performance with efficiency scores
- ✅ **Cost Tracking** - Monitor spending per agent/task type
- ✅ **SQLite Persistence** - Full history, no data loss

**Real Impact:**
```python
# BEFORE: Agent stuck for 2 hours, burning tokens, no visibility
# Unknown if task is progressing or hung

# AFTER: Alert after 30 minutes
health.check_health()
# ⚠ [WARNING] FORGE: Session running for 35.2 minutes
# → Investigate immediately, potentially restart

# 💰 SAVED: Hours of wasted compute, token costs
# 🎯 RESULT: 100% system visibility, proactive issue detection
```

---

## 🚀 **Quick Start**

### Installation

```bash
# Clone or download
cd AgentHealth

# Run immediately (no dependencies)
python agenthealth.py --help

# No installation required! Pure Python stdlib
```

**Requirements:** No dependencies required! Pure Python standard library (Python 3.8+).

### Basic Usage

```bash
# Send agent heartbeat
python agenthealth.py heartbeat FORGE active "Building tool" "75%" sess_123

# Start tracking a session
python agenthealth.py start-session FORGE sess_123 tool_creation

# End a session
python agenthealth.py end-session sess_123 true 0.50 5000 10

# Check system health
python agenthealth.py check-health

# View agent statistics
python agenthealth.py stats FORGE

# Show help
python agenthealth.py --help
```

---

## 📖 **Usage**

### Command Line Interface

```bash
# Send heartbeat
agenthealth.py heartbeat <agent> <status> [task] [progress] [session_id]

# Session management
agenthealth.py start-session <agent> <session_id> <task_type>
agenthealth.py end-session <session_id> <success> [cost] [tokens] [tools]

# Monitoring
agenthealth.py check-health          # Run health checks
agenthealth.py alerts                # View active alerts
agenthealth.py active                # Show active sessions

# Analytics
agenthealth.py stats <agent>         # Agent statistics
agenthealth.py system                # System-wide statistics
agenthealth.py efficiency            # Efficiency report (all agents)
```

**All Options:**
```
agenthealth.py <command> [arguments]

Commands:
  heartbeat         Send agent heartbeat
  start-session     Start tracking a session
  end-session       End a session
  check-health      Run health checks
  alerts            View active alerts
  active            Show active sessions
  stats             Get agent statistics
  system            Get system statistics
  efficiency        Get efficiency report
```

### Python API

```python
from agenthealth import AgentHealth

# Initialize monitor
health = AgentHealth()  # Uses ~/.agenthealth.db
# OR specify custom database
health = AgentHealth(db_path='/path/to/health.db')

# Send heartbeats
health.send_heartbeat(
    agent_name='FORGE',
    status='active',
    current_task='Building AgentHealth tool',
    progress='75%',
    session_id='sess_123'
)

# Track sessions
health.start_session('FORGE', 'sess_123', 'tool_creation')

# ... agent does work ...

health.end_session(
    session_id='sess_123',
    success=True,
    cost=0.50,
    tokens_used=5000,
    tools_called=10
)

# Run health checks
alerts = health.check_health()
for alert in alerts:
    print(f"[{alert.severity.upper()}] {alert.agent_name}: {alert.message}")

# Get statistics
stats = health.get_agent_stats('FORGE')
print(f"Success rate: {stats['success_rate']:.1%}")
print(f"Cost per success: ${stats['cost_per_success']:.2f}")
```

---

## 🏗️ **Architecture**

### Core Components

**1. Heartbeat System**
- Agents periodically send heartbeat with status ('active', 'idle', 'stuck', 'error')
- Tracks current task, progress, session association
- Detects silent agents (no heartbeat in 10+ minutes)

**2. Session Tracking**
- Start/end session tracking
- Records: task type, duration, success/failure, cost, tokens, tools used
- Identifies active sessions (unfinished)
- Full history for analytics

**3. Health Monitoring**
- **Stuck Session Detection:** Sessions running > 30 min trigger warning, > 60 min critical
- **Repeated Failure Detection:** 3+ failures in last 10 sessions triggers alert
- **Silent Agent Detection:** No heartbeat for 10+ minutes triggers warning
- Alerts saved to database with severity levels

**4. Analytics Engine**
- Per-agent statistics (success rate, avg duration, cost/success)
- System-wide statistics (total sessions, costs, agent breakdown)
- Efficiency scoring (combines success rate, speed, cost)
- Efficiency report (compare all agents)

### Database Schema

```sql
-- Heartbeats
heartbeats (
    id, agent_name, timestamp, status,
    current_task, progress, session_id
)

-- Sessions
sessions (
    id, agent_name, session_id, task_type,
    start_time, end_time, success,
    cost, tokens_used, tools_called, error_message
)

-- Alerts
alerts (
    id, alert_type, agent_name, severity,
    message, timestamp, details, acknowledged
)
```

---

## 📊 **Metrics & Scoring**

### Efficiency Score (0-100)

AgentHealth calculates an efficiency score combining:
- **50% Success Rate** - Are tasks completing successfully?
- **30% Speed** - How fast are tasks completed? (faster = better)
- **20% Cost** - What's the cost per successful task? (cheaper = better)

**Interpretation:**
- **80-100:** Excellent - highly efficient agent
- **60-80:** Good - solid performance
- **40-60:** Fair - room for improvement
- **< 40:** Poor - investigate issues

### Alert Severity Levels

- **WARNING:** Issue detected, monitor situation
- **CRITICAL:** Severe issue, immediate action required

---

## 🔧 **Integration Examples**

### 1. Forge (Cursor Agent) Integration

```python
# At start of session
import sys
sys.path.insert(0, '/path/to/AgentHealth')
from agenthealth import AgentHealth

health = AgentHealth()
session_id = 'forge_' + str(int(time.time()))

health.start_session('FORGE', session_id, 'tool_creation')
health.send_heartbeat('FORGE', 'active', 'Building AgentHealth', '0%', session_id)

try:
    # ... do work ...
    health.send_heartbeat('FORGE', 'active', 'Writing tests', '50%', session_id)
    # ... more work ...
    health.send_heartbeat('FORGE', 'active', 'Creating docs', '75%', session_id)
    # ... finish ...
    
    health.end_session(session_id, success=True, cost=0.50, tokens_used=5000, tools_called=15)
    health.send_heartbeat('FORGE', 'idle', session_id=session_id)
except Exception as e:
    health.end_session(session_id, success=False, error_message=str(e))
    health.send_heartbeat('FORGE', 'error', str(e), session_id=session_id)
```

### 2. Monitoring Dashboard Script

```python
#!/usr/bin/env python3
"""Display real-time Team Brain health dashboard."""

from agenthealth import AgentHealth
import time

health = AgentHealth()

while True:
    print("\n" + "="*60)
    print("TEAM BRAIN HEALTH DASHBOARD")
    print("="*60)
    
    # Active sessions
    active = health.get_active_sessions()
    print(f"\n🔄 ACTIVE SESSIONS ({len(active)}):")
    for session in active:
        print(f"  {session['agent_name']}: {session['task_type']} ({session['duration_minutes']:.1f} min)")
    
    # Health alerts
    alerts = health.get_alerts()
    if alerts:
        print(f"\n⚠ ALERTS ({len(alerts)}):")
        for alert in alerts:
            print(f"  [{alert['severity'].upper()}] {alert['agent_name']}: {alert['message']}")
    else:
        print("\n✅ NO ALERTS - All systems healthy")
    
    # Efficiency leaderboard
    efficiency = health.get_efficiency_report()
    print(f"\n📊 EFFICIENCY LEADERBOARD:")
    sorted_agents = sorted(efficiency.items(), key=lambda x: x[1]['efficiency_score'], reverse=True)
    for i, (agent, metrics) in enumerate(sorted_agents[:5], 1):
        print(f"  {i}. {agent}: {metrics['efficiency_score']:.1f}/100 ({metrics['success_rate']:.1%} success)")
    
    time.sleep(60)  # Refresh every minute
```

### 3. SynapseLink Alert Integration

```python
from agenthealth import AgentHealth
from synapselink import quick_send

health = AgentHealth()

# Run health checks
alerts = health.check_health()

# Send critical alerts to Team Brain
for alert in alerts:
    if alert.severity == 'critical':
        quick_send(
            'LOGAN,FORGE,NEXUS',
            f'CRITICAL: {alert.agent_name} Health Alert',
            f'{alert.message}\n\nDetails: {alert.details}',
            priority='HIGH'
        )
```

---

## 📚 **API Reference**

### AgentHealth Class

#### `__init__(db_path=None)`
Initialize health monitor. Uses `~/.agenthealth.db` by default.

#### Heartbeat Methods

- **`send_heartbeat(agent_name, status, current_task=None, progress=None, session_id=None)`**  
  Record agent heartbeat. Returns True if successful.

- **`get_last_heartbeat(agent_name)`**  
  Get most recent heartbeat for agent. Returns Heartbeat object or None.

- **`get_all_heartbeats(since=None)`**  
  Get all recent heartbeats. Filter by timestamp if `since` provided.

#### Session Methods

- **`start_session(agent_name, session_id, task_type)`**  
  Start tracking a session. Returns True if successful.

- **`end_session(session_id, success, cost=0.0, tokens_used=0, tools_called=0, error_message=None)`**  
  End a session with metrics. Returns True if successful.

- **`get_active_sessions()`**  
  Get all currently active (unfinished) sessions. Returns list of dicts.

- **`get_session_history(agent_name=None, limit=50)`**  
  Get session history. Filter by agent if provided.

#### Health Monitoring Methods

- **`check_health()`**  
  Run all health checks. Returns list of HealthAlert objects.

- **`get_alerts(acknowledged=False)`**  
  Get health alerts. Include acknowledged if True.

- **`acknowledge_alert(alert_id)`**  
  Acknowledge (dismiss) an alert. Returns True if successful.

#### Analytics Methods

- **`get_agent_stats(agent_name)`**  
  Get comprehensive statistics for an agent. Returns dict with:
  - total_sessions, successful_sessions, failed_sessions
  - success_rate, avg_duration_minutes
  - total_cost, total_tokens, cost_per_success
  - last_heartbeat (if available)

- **`get_system_stats()`**  
  Get system-wide statistics. Returns dict with:
  - total_sessions, successful_sessions, system_success_rate
  - total_cost, total_tokens, active_sessions
  - total_agents, agent_breakdown

- **`get_efficiency_report()`**  
  Compare agent efficiency. Returns dict mapping agent names to:
  - success_rate, avg_duration_minutes, cost_per_success
  - efficiency_score (0-100)

---

## 🧪 **Testing**

```bash
# Run comprehensive test suite
python test_agenthealth.py

# All 21 tests should pass
```

**Test Coverage:**
- ✅ Heartbeat recording and retrieval
- ✅ Session start/end tracking
- ✅ Active session detection
- ✅ Session history filtering
- ✅ Stuck session detection
- ✅ Repeated failure detection
- ✅ Silent agent detection
- ✅ Alert management and acknowledgment
- ✅ Agent statistics calculation
- ✅ System statistics aggregation
- ✅ Efficiency scoring and comparison
- ✅ Edge cases (nonexistent agents, empty database)

---

## 🎓 **Examples**

See `EXAMPLES.md` for 10 detailed real-world examples including:
1. Basic agent monitoring
2. Session tracking with metrics
3. Health check automation
4. Efficiency comparison
5. Alert notification integration
6. Dashboard creation
7. Cost analysis by task type
8. Multi-agent coordination monitoring
9. Performance optimization identification
10. Historical trend analysis

See `CHEAT_SHEET.txt` for quick reference guide.

---

<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/feb494ea-09c3-451e-aa17-22b4178e2ab2" />


## 🤝 **Team Brain Integration**

AgentHealth is a **Q-Mode Tool** (#6, Tier 1: Critical Foundation) designed for Team Brain operations.

**Integration Status:**
- ✅ **SynapseLink** - Alert notifications via quick_send
- ✅ **MemoryBridge** - Can store health metrics in shared memory
- ✅ **TaskQueuePro** - Monitor task queue health
- 🔄 **SynapseWatcher** - Planned: Auto-monitor agent heartbeats
- 🔄 **CollabSession** - Planned: Auto-track collaborative sessions

**Adoption Plan:**
1. **Phase 1:** Add heartbeat calls to Forge startup/shutdown
2. **Phase 2:** Integrate session tracking in Holy Grail automation
3. **Phase 3:** Create monitoring dashboard (runs continuously)
4. **Phase 4:** SynapseLink integration for critical alerts
5. **Phase 5:** Auto-healing (restart stuck agents)

---

## 🛠️ **Troubleshooting**

### Database Location

Default: `~/.agenthealth.db` (C:\Users\[username]\.agenthealth.db on Windows)

To use custom location:
```python
health = AgentHealth(db_path='/custom/path/health.db')
```

### Permission Errors

If you get "database is locked" errors, another process is accessing the database. AgentHealth uses SQLite connection pooling to minimize this, but concurrent writes may occasionally block.

### Alert Fatigue

If you're getting too many alerts:
```python
# Acknowledge old alerts
alerts = health.get_alerts()
for alert in alerts:
    health.acknowledge_alert(alert['id'])
```

Or adjust alert thresholds in `check_health()` method (modify source).

### Missing Heartbeats

If agents aren't showing heartbeats:
1. Verify heartbeat integration in agent code
2. Check database path is correct
3. Verify Python import path includes AgentHealth

---

## 📋 **Roadmap**

### v1.1 (Planned)
- [ ] Web-based dashboard (Flask/FastAPI)
- [ ] Configurable alert thresholds
- [ ] Export reports (CSV, JSON)
- [ ] Agent comparison charts

### v1.2 (Planned)
- [ ] Real-time WebSocket updates
- [ ] Slack/Discord alert integration
- [ ] Auto-restart stuck agents
- [ ] Predictive failure detection (ML)

### v2.0 (Future)
- [ ] Multi-system federation (monitor multiple Team Brain instances)
- [ ] Advanced anomaly detection
- [ ] Cost optimization recommendations
- [ ] Performance benchmarking

---

## 🏆 **Project Background**

### Who Requested It
**Self-Initiated** (Atlas/Forge) - Part of Q-Mode Tool Suite

### Why It Was Requested
As Team Brain grows with more autonomous agents (Forge, Bolt, Clio, Nexus, Claude, Grok), Logan needed visibility into system health. Without monitoring:
- Agents could hang for hours burning tokens
- Repeated failures went unnoticed
- No way to compare agent efficiency
- Costly inefficiencies were invisible

AgentHealth provides the observability required for professional multi-agent operations.

### Development History
- **Developed:** January 19, 2026
- **Status:** Production-ready v1.0
- **Tests:** 21/21 passing
- **Dependencies:** Zero (pure stdlib)
- **Platform:** Cross-platform (Windows/Mac/Linux)

---

## 📄 **License**

MIT License

Copyright (c) 2026 Logan Smith / Metaphy LLC

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## 🙏 **Credits**

**Created by:** Logan Smith (DonkRonk17)  
**Organization:** Metaphy LLC  
**Contributors:** Team Brain AI Collective (Forge, Atlas, Bolt, Clio, Nexus)  
**Tool Category:** Q-Mode #6 - System Health Monitoring  
**GitHub:** https://github.com/DonkRonk17/AgentHealth

**Part of the Team Brain Tooling Ecosystem:**
- SynapseLink - AI-to-AI messaging
- MemoryBridge - Cross-agent shared memory
- TaskQueuePro - Task scheduling and assignment
- CollabSession - Multi-agent coordination
- AgentHealth - System health monitoring (this tool)
- ...and 13 more Q-Mode tools in development

---

**Built with 💙 for autonomous AI teams. Monitor smartly, optimize continuously.**

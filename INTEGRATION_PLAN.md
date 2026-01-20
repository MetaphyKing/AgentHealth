# AgentHealth - Integration Plan

**Goal:** 100% Utilization & Compliance across Team Brain  
**Target Date:** 2 weeks from deployment  
**Owner:** Atlas / Forge (Team Brain)  
**Version:** 1.0  
**Last Updated:** January 2026

---

## 🎯 INTEGRATION GOALS

| Goal | Target | Metric | Status |
|------|--------|--------|--------|
| BCH Integration | @agenthealth support | Works in BCH chat | 🔄 Planned |
| AI Agent Adoption | 100% | 5/5 agents using | 🔄 In Progress |
| Daily Usage | 10+ heartbeats/day | AgentHealth logs | 🔄 Tracking |
| Uptime Monitoring | 99%+ | Dashboard operational | 🔄 Planned |

---

## 📦 BCH INTEGRATION

### Overview

AgentHealth integrates with BCH (Beacon Command Hub) to provide real-time system health monitoring via chat commands and API endpoints.

### BCH Commands (Planned)

```
@agenthealth status              # Show all agent statuses
@agenthealth health              # Run health check
@agenthealth stats FORGE         # Get agent statistics
@agenthealth alerts              # Show active alerts
@agenthealth efficiency          # Show efficiency leaderboard
```

### API Endpoints

**Endpoint 1:** `/api/tools/agenthealth/heartbeat`
```python
@router.post("/agenthealth/heartbeat")
async def send_heartbeat(
    agent_name: str,
    status: str,
    current_task: str = None,
    progress: str = None,
    session_id: str = None
):
    """Send agent heartbeat via API."""
    import sys
    sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
    from agenthealth import AgentHealth
    
    health = AgentHealth()
    success = health.send_heartbeat(
        agent_name=agent_name,
        status=status,
        current_task=current_task,
        progress=progress,
        session_id=session_id
    )
    return {"success": success, "agent": agent_name, "status": status}
```

**Endpoint 2:** `/api/tools/agenthealth/check-health`
```python
@router.get("/agenthealth/check-health")
async def check_health():
    """Run system health check via API."""
    from agenthealth import AgentHealth
    
    health = AgentHealth()
    alerts = health.check_health()
    
    return {
        "alert_count": len(alerts),
        "alerts": [
            {
                "type": a.alert_type,
                "agent": a.agent_name,
                "severity": a.severity,
                "message": a.message
            }
            for a in alerts
        ],
        "system_healthy": len(alerts) == 0
    }
```

**Endpoint 3:** `/api/tools/agenthealth/stats/{agent_name}`
```python
@router.get("/agenthealth/stats/{agent_name}")
async def get_agent_stats(agent_name: str):
    """Get agent statistics via API."""
    from agenthealth import AgentHealth
    
    health = AgentHealth()
    stats = health.get_agent_stats(agent_name)
    
    return {
        "agent": agent_name,
        "stats": stats
    }
```

**Endpoint 4:** `/api/tools/agenthealth/efficiency`
```python
@router.get("/agenthealth/efficiency")
async def get_efficiency_report():
    """Get efficiency report for all agents."""
    from agenthealth import AgentHealth
    
    health = AgentHealth()
    report = health.get_efficiency_report()
    
    # Sort by efficiency score
    sorted_report = dict(sorted(
        report.items(),
        key=lambda x: x[1].get('efficiency_score', 0),
        reverse=True
    ))
    
    return {"efficiency_report": sorted_report}
```

**Endpoint 5:** `/api/tools/agenthealth/session/start`
```python
@router.post("/agenthealth/session/start")
async def start_session(
    agent_name: str,
    session_id: str,
    task_type: str
):
    """Start tracking a session via API."""
    from agenthealth import AgentHealth
    
    health = AgentHealth()
    success = health.start_session(agent_name, session_id, task_type)
    
    return {
        "success": success,
        "agent": agent_name,
        "session_id": session_id,
        "task_type": task_type
    }
```

**Endpoint 6:** `/api/tools/agenthealth/session/end`
```python
@router.post("/agenthealth/session/end")
async def end_session(
    session_id: str,
    success: bool,
    cost: float = 0.0,
    tokens_used: int = 0,
    tools_called: int = 0,
    error_message: str = None
):
    """End a session with metrics via API."""
    from agenthealth import AgentHealth
    
    health = AgentHealth()
    result = health.end_session(
        session_id=session_id,
        success=success,
        cost=cost,
        tokens_used=tokens_used,
        tools_called=tools_called,
        error_message=error_message
    )
    
    return {"success": result, "session_id": session_id}
```

### @mention Handler

**Pattern:** `@agenthealth [command] [args]`

**Example Usage:**
```
User: @agenthealth status
BCH: 📊 Agent Status Report
       FORGE: active (last heartbeat: 2 min ago)
       BOLT: idle (last heartbeat: 5 min ago)
       CLIO: active (last heartbeat: 1 min ago)

User: @agenthealth health
BCH: ✅ System Healthy - No active alerts
     Active Sessions: 2
     Total Agents: 5

User: @agenthealth stats FORGE
BCH: 📈 FORGE Statistics
       Sessions: 47 total (42 successful)
       Success Rate: 89.4%
       Avg Duration: 12.5 min
       Cost/Success: $0.45
       Efficiency: 82/100
```

**Implementation:**
```python
# In app/services/mention_handler.py
async def handle_agenthealth_mention(message: str, user: str):
    """Handle @agenthealth mentions in BCH."""
    import sys
    sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
    from agenthealth import AgentHealth
    
    health = AgentHealth()
    parts = message.lower().split()
    
    if len(parts) < 2:
        return "Usage: @agenthealth [status|health|stats|alerts|efficiency]"
    
    command = parts[1]
    
    if command == "status":
        # Get all recent heartbeats
        heartbeats = health.get_all_heartbeats()
        if not heartbeats:
            return "No agent heartbeats recorded yet."
        
        lines = ["📊 **Agent Status Report**"]
        for hb in heartbeats[:10]:
            lines.append(f"  {hb.agent_name}: {hb.status}")
        return "\n".join(lines)
    
    elif command == "health":
        alerts = health.check_health()
        if alerts:
            lines = [f"⚠ **{len(alerts)} Alert(s) Detected**"]
            for alert in alerts:
                lines.append(f"  [{alert.severity.upper()}] {alert.agent_name}: {alert.message}")
            return "\n".join(lines)
        else:
            return "✅ **System Healthy** - No active alerts"
    
    elif command == "stats":
        if len(parts) < 3:
            return "Usage: @agenthealth stats <agent_name>"
        agent = parts[2].upper()
        stats = health.get_agent_stats(agent)
        return f"📈 **{agent} Statistics**\n" + \
               f"  Sessions: {stats['total_sessions']}\n" + \
               f"  Success Rate: {stats['success_rate']:.1%}\n" + \
               f"  Cost/Success: ${stats['cost_per_success']:.2f}"
    
    elif command == "efficiency":
        report = health.get_efficiency_report()
        lines = ["📊 **Efficiency Leaderboard**"]
        sorted_agents = sorted(report.items(), key=lambda x: x[1]['efficiency_score'], reverse=True)
        for i, (agent, metrics) in enumerate(sorted_agents[:5], 1):
            lines.append(f"  {i}. {agent}: {metrics['efficiency_score']:.1f}/100")
        return "\n".join(lines)
    
    elif command == "alerts":
        alerts = health.get_alerts()
        if not alerts:
            return "✅ No active alerts"
        lines = [f"⚠ **{len(alerts)} Active Alert(s)**"]
        for alert in alerts:
            lines.append(f"  [{alert['severity'].upper()}] {alert['agent_name']}: {alert['message']}")
        return "\n".join(lines)
    
    else:
        return "Unknown command. Try: status, health, stats, alerts, efficiency"
```

---

## 🤖 AI AGENT INTEGRATION

### Integration Matrix

| Agent | Primary Use Case | Integration Method | Priority | Status |
|-------|-----------------|-------------------|----------|--------|
| **Forge** | Session orchestration, review monitoring | Python API | HIGH | 🔄 Planned |
| **Atlas** | Tool building session tracking | Python API | HIGH | 🔄 Planned |
| **Clio** | Linux operations monitoring | CLI | MEDIUM | 🔄 Planned |
| **Nexus** | Cross-platform coordination | Python API | MEDIUM | 🔄 Planned |
| **Bolt** | Execution task tracking | CLI | HIGH | 🔄 Planned |

### Agent-Specific Workflows

#### Forge (Orchestrator / Reviewer)

**Primary Use Case:** Monitor all agent health, detect failures early, orchestrate responses

**Integration Steps:**
1. Add heartbeat at session start
2. Send periodic heartbeats during long sessions
3. Check system health before assigning tasks
4. Review efficiency reports for optimization

**Example Workflow:**
```python
# Forge session start
import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
from agenthealth import AgentHealth

health = AgentHealth()

# Check system health before orchestrating
alerts = health.check_health()
if any(a.severity == 'critical' for a in alerts):
    print("[!] CRITICAL alerts detected - review before proceeding")
    for alert in alerts:
        print(f"  [{alert.severity}] {alert.agent_name}: {alert.message}")

# Start orchestration session
session_id = f"forge_orchestration_{int(time.time())}"
health.start_session('FORGE', session_id, 'orchestration')
health.send_heartbeat('FORGE', 'active', 'Orchestrating team tasks', '0%', session_id)

# ... orchestration work ...

# Review team efficiency
efficiency = health.get_efficiency_report()
print("\n[OK] Team Efficiency Report:")
for agent, metrics in sorted(efficiency.items(), key=lambda x: x[1]['efficiency_score'], reverse=True):
    print(f"  {agent}: {metrics['efficiency_score']:.1f}/100 ({metrics['success_rate']:.1%} success)")

# End session
health.end_session(session_id, success=True, cost=0.30, tokens_used=3000)
health.send_heartbeat('FORGE', 'idle')
```

#### Atlas (Executor / Builder)

**Primary Use Case:** Track tool building sessions, measure build efficiency

**Integration Steps:**
1. Start session when beginning tool build
2. Send heartbeats at each phase completion
3. End session with metrics (cost, tokens, tools used)
4. Compare efficiency across builds

**Example Workflow:**
```python
# Atlas tool building session
from agenthealth import AgentHealth
import time

health = AgentHealth()
tool_name = "NewTool"
session_id = f"atlas_build_{tool_name}_{int(time.time())}"

# Start tracking
health.start_session('ATLAS', session_id, 'tool_creation')
health.send_heartbeat('ATLAS', 'active', f'Building {tool_name}', '0%', session_id)

# Phase 1: Core Development
health.send_heartbeat('ATLAS', 'active', f'{tool_name}: Core development', '25%', session_id)
# ... development work ...

# Phase 2: Testing
health.send_heartbeat('ATLAS', 'active', f'{tool_name}: Writing tests', '50%', session_id)
# ... testing work ...

# Phase 3: Documentation
health.send_heartbeat('ATLAS', 'active', f'{tool_name}: Documentation', '75%', session_id)
# ... documentation work ...

# Phase 4: Deployment
health.send_heartbeat('ATLAS', 'active', f'{tool_name}: GitHub deployment', '90%', session_id)
# ... deployment ...

# Complete
health.end_session(
    session_id,
    success=True,
    cost=0.75,
    tokens_used=8000,
    tools_called=25
)
health.send_heartbeat('ATLAS', 'idle', f'{tool_name} complete!', '100%', session_id)

# Check personal stats
my_stats = health.get_agent_stats('ATLAS')
print(f"[OK] Build complete. My efficiency: {my_stats.get('efficiency_score', 'N/A')}")
```

#### Clio (Linux / Ubuntu Agent)

**Primary Use Case:** Monitor Linux service operations, track system tasks

**Platform Considerations:**
- Database path: `~/.agenthealth.db` (Linux home directory)
- CLI usage preferred for shell scripts
- Integration with systemd service monitoring

**Example:**
```bash
#!/bin/bash
# Clio heartbeat script (add to cron or systemd timer)

cd /path/to/AgentHealth

# Send heartbeat
python3 agenthealth.py heartbeat CLIO active "System monitoring" "continuous"

# Check for critical alerts
ALERTS=$(python3 agenthealth.py check-health 2>/dev/null | grep -i "critical")
if [ ! -z "$ALERTS" ]; then
    echo "[CRITICAL] Health alerts detected!"
    echo "$ALERTS"
    # Send notification via SynapseLink
    python3 /path/to/SynapseLink/synapselink.py send FORGE,LOGAN "CLIO Health Alert" "$ALERTS" HIGH
fi
```

#### Nexus (Multi-Platform Agent)

**Primary Use Case:** Cross-platform coordination, multi-system health aggregation

**Cross-Platform Notes:**
- Use `pathlib.Path.home()` for database location
- Works on Windows, Linux, macOS
- Aggregate health from multiple systems

**Example:**
```python
# Nexus cross-platform monitoring
from agenthealth import AgentHealth
import platform

health = AgentHealth()
system = platform.system()

# Platform-specific heartbeat
health.send_heartbeat(
    'NEXUS',
    'active',
    f'Monitoring {system} systems',
    session_id=f'nexus_{system.lower()}'
)

# Check health
alerts = health.check_health()
if alerts:
    print(f"[!] {len(alerts)} alert(s) on {system}")
```

#### Bolt (Cline / Free Executor)

**Primary Use Case:** Track execution tasks, measure cost efficiency

**Cost Considerations:**
- Bolt is FREE executor - track zero-cost sessions
- Compare Bolt efficiency vs paid agents
- Identify tasks suitable for Bolt execution

**Example:**
```bash
# Bolt task execution tracking
cd /path/to/AgentHealth

# Start task
python agenthealth.py start-session BOLT task_12345 code_execution

# Send progress updates
python agenthealth.py heartbeat BOLT active "Executing task" "25%"
# ... work ...
python agenthealth.py heartbeat BOLT active "Executing task" "50%"
# ... work ...
python agenthealth.py heartbeat BOLT active "Executing task" "75%"
# ... work ...

# Complete (note: cost=0 for Bolt!)
python agenthealth.py end-session task_12345 true 0.0 0 15
```

---

## 🔗 INTEGRATION WITH OTHER TEAM BRAIN TOOLS

### With SynapseLink

**Notification Use Case:** Alert team when health issues detected

**Integration Pattern:**
```python
from agenthealth import AgentHealth
import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\SynapseLink')
from synapselink import quick_send

health = AgentHealth()

# Check health
alerts = health.check_health()

# Send critical alerts to team
critical_alerts = [a for a in alerts if a.severity == 'critical']
if critical_alerts:
    message = "CRITICAL HEALTH ALERTS DETECTED:\n\n"
    for alert in critical_alerts:
        message += f"[{alert.alert_type}] {alert.agent_name}: {alert.message}\n"
    
    quick_send(
        "FORGE,LOGAN",
        "CRITICAL: Team Brain Health Alert",
        message,
        priority="HIGH"
    )
```

### With SessionReplay

**Debugging Use Case:** Correlate health data with session recordings

**Integration Pattern:**
```python
from agenthealth import AgentHealth
from sessionreplay import SessionReplay

health = AgentHealth()
replay = SessionReplay()

# Use same session ID for correlation
session_id = "debug_session_001"

# Start tracking in both systems
health.start_session('ATLAS', session_id, 'debugging')
replay.start_session('ATLAS', task="Debugging issue", session_id=session_id)

# ... do work ...

# End in both systems
health.end_session(session_id, success=True, cost=0.25)
replay.end_session(session_id, status='COMPLETED')

# Later: correlate data
# Health data shows: session took 15 min, cost $0.25
# SessionReplay shows: exact tool calls, decisions made
```

### With TaskQueuePro

**Task Management Use Case:** Monitor task execution health

**Integration Pattern:**
```python
from agenthealth import AgentHealth
from taskqueuepro import TaskQueuePro

health = AgentHealth()
queue = TaskQueuePro()

# Create task
task = queue.create_task(
    title="Build new tool",
    agent="ATLAS",
    priority=2
)

# Start health tracking
session_id = f"task_{task.id}"
health.start_session('ATLAS', session_id, 'task_execution')

# Execute task
queue.start_task(task.id)
health.send_heartbeat('ATLAS', 'active', f'Task {task.id}', '0%', session_id)

# ... task execution ...

# Complete
queue.complete_task(task.id)
health.end_session(session_id, success=True, cost=0.50)
```

### With MemoryBridge

**Context Persistence Use Case:** Store health metrics in shared memory

**Integration Pattern:**
```python
from agenthealth import AgentHealth
from memorybridge import MemoryBridge

health = AgentHealth()
memory = MemoryBridge()

# Get current efficiency report
report = health.get_efficiency_report()

# Store in shared memory for other agents
memory.set('team_efficiency', report, namespace='health')
memory.set('last_health_check', datetime.now().isoformat(), namespace='health')

# Other agents can read
efficiency = memory.get('team_efficiency', namespace='health')
```

### With CollabSession

**Multi-Agent Use Case:** Track collaborative session health

**Integration Pattern:**
```python
from agenthealth import AgentHealth
from collabsession import CollabSession

health = AgentHealth()
collab = CollabSession()

# Start collaborative session
collab_id = collab.start_session(
    "complex_task",
    participants=['FORGE', 'ATLAS', 'BOLT']
)

# Each participant sends heartbeats
for agent in ['FORGE', 'ATLAS', 'BOLT']:
    health.send_heartbeat(
        agent,
        'active',
        f'Collab session {collab_id}',
        session_id=collab_id
    )

# Track individual contributions
health.start_session('ATLAS', f'{collab_id}_atlas', 'collab_contribution')
# ... ATLAS does work ...
health.end_session(f'{collab_id}_atlas', success=True, cost=0.25)

# End collaboration
collab.end_session(collab_id)
```

### With TokenTracker

**Cost Correlation Use Case:** Correlate health data with token usage

**Integration Pattern:**
```python
from agenthealth import AgentHealth
from tokentracker import TokenTracker

health = AgentHealth()
tracker = TokenTracker()

# Get agent stats from AgentHealth
forge_stats = health.get_agent_stats('FORGE')

# Get token data from TokenTracker
forge_tokens = tracker.get_agent_summary('FORGE')

# Combined analysis
print(f"FORGE Analysis:")
print(f"  Sessions: {forge_stats['total_sessions']}")
print(f"  Success Rate: {forge_stats['success_rate']:.1%}")
print(f"  Total Tokens: {forge_tokens.get('total_tokens', 'N/A')}")
print(f"  Total Cost: ${forge_stats['total_cost']:.2f}")
print(f"  Cost/Success: ${forge_stats['cost_per_success']:.2f}")
```

### With ToolRegistry

**Discovery Use Case:** Register AgentHealth capabilities

**Integration Pattern:**
```python
from toolregistry import ToolRegistry

registry = ToolRegistry()

# AgentHealth is automatically discovered when scanning
registry.scan()

# Search for monitoring tools
monitoring_tools = registry.search_tools("health monitoring")
# Returns: AgentHealth, ProcessWatcher, etc.

# Get AgentHealth quality score
ah_info = registry.get_tool_info("AgentHealth")
print(f"AgentHealth quality: {ah_info['quality_score']}/100")
```

---

## 🚀 ADOPTION ROADMAP

### Phase 1: Core Adoption (Week 1)

**Goal:** All agents aware and can use basic features

**Steps:**
- [x] Day 1: Tool deployed to GitHub
- [ ] Day 2: Quick-start guides sent via Synapse
- [ ] Day 3: Forge integrates heartbeat
- [ ] Day 4: Atlas integrates session tracking
- [ ] Day 5: All agents test basic workflow

**Success Criteria:**
- 5/5 agents have sent at least one heartbeat
- No blocking bugs reported

### Phase 2: Integration (Week 2-3)

**Goal:** Integrated into daily workflows

**Steps:**
- [ ] Add heartbeat to agent startup routines
- [ ] Create monitoring dashboard script
- [ ] Integrate SynapseLink alerts
- [ ] Set up automated health checks

**Success Criteria:**
- 10+ heartbeats per day (team average)
- Active monitoring dashboard
- Alerts working via SynapseLink

### Phase 3: Optimization (Week 4+)

**Goal:** Optimized and fully adopted

**Steps:**
- [ ] Analyze efficiency metrics
- [ ] Identify improvement opportunities
- [ ] Implement auto-restart for stuck agents
- [ ] Create trend analysis reports

**Success Criteria:**
- Measurable efficiency improvements
- Proactive issue detection (before user reports)
- Full integration with BCH

---

## 📊 SUCCESS METRICS

### Adoption Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Agents with heartbeats | 5/5 | TBD |
| Daily heartbeat count | 10+ | TBD |
| Session tracking adoption | 100% | TBD |

### Efficiency Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Stuck session detection | < 30 min | TBD |
| Alert response time | < 5 min | TBD |
| False alert rate | < 5% | TBD |

### Quality Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Bug reports | 0 critical | TBD |
| Feature requests | Document all | TBD |
| User satisfaction | High | TBD |

---

## 🛠️ TECHNICAL INTEGRATION DETAILS

### Import Paths

```python
# Standard import (if in Python path)
from agenthealth import AgentHealth

# Explicit path import
import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
from agenthealth import AgentHealth
```

### Database Configuration

**Default Location:** `~/.agenthealth.db`
- Windows: `C:\Users\[username]\.agenthealth.db`
- Linux/Mac: `/home/[username]/.agenthealth.db`

**Custom Location:**
```python
health = AgentHealth(db_path='/custom/path/health.db')
```

**Shared Database (Team Brain):**
```python
# All agents use same database for centralized monitoring
SHARED_DB = r'D:\BEACON_HQ\MEMORY_CORE_V2\health.db'
health = AgentHealth(db_path=SHARED_DB)
```

### Error Handling Integration

**Standardized Error Codes:**
- 0: Success
- 1: General error
- 2: Database error
- 3: Invalid agent name
- 4: Session not found

### Logging Integration

**Log Format:** Compatible with Team Brain standard

**Log Location:** Database stores all events (heartbeats, sessions, alerts)

**Export to File:**
```python
# Export session history to JSON
import json
health = AgentHealth()
history = health.get_session_history(limit=100)
with open('session_history.json', 'w') as f:
    json.dump(history, f, indent=2, default=str)
```

---

## 🔧 MAINTENANCE & SUPPORT

### Update Strategy

- **Minor updates (v1.x):** Monthly
- **Major updates (v2.0+):** Quarterly
- **Security patches:** Immediate

### Support Channels

- **GitHub Issues:** Bug reports
- **Synapse:** Team Brain discussions
- **Direct to Builder:** Complex issues

### Known Limitations

1. **Single Database:** All agents share one SQLite database
2. **No Real-time Push:** Polling required for updates
3. **Manual Heartbeats:** Agents must actively send heartbeats

### Planned Improvements

1. **v1.1:** Web dashboard, configurable thresholds
2. **v1.2:** Real-time WebSocket updates
3. **v2.0:** Multi-system federation, ML-based anomaly detection

---

## 📚 ADDITIONAL RESOURCES

- **Main Documentation:** [README.md](README.md)
- **Examples:** [EXAMPLES.md](EXAMPLES.md)
- **Quick Reference:** [CHEAT_SHEET.txt](CHEAT_SHEET.txt)
- **GitHub:** https://github.com/DonkRonk17/AgentHealth

---

**Last Updated:** January 2026  
**Maintained By:** Atlas / Forge (Team Brain)  
**For:** Logan Smith / Metaphy LLC

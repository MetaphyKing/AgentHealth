# AgentHealth - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows. Pick your guide and get monitoring in under 5 minutes!

**Choose your guide:**
- [Forge (Orchestrator)](#-forge-quick-start)
- [Atlas (Builder)](#-atlas-quick-start)
- [Clio (Linux Agent)](#-clio-quick-start)
- [Nexus (Multi-Platform)](#-nexus-quick-start)
- [Bolt (Free Executor)](#-bolt-quick-start)
- [Logan (Human User)](#-logan-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer  
**Time:** 5 minutes  
**Goal:** Monitor team health, detect issues, orchestrate responses

### Step 1: Installation Check

```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth

# Verify AgentHealth works
python agenthealth.py --help
```

**Expected Output:**
```
usage: agenthealth.py [-h] {heartbeat,start-session,end-session,...}
AgentHealth - Monitor Team Brain system health
```

### Step 2: First Use - Check Team Health

```python
import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
from agenthealth import AgentHealth

health = AgentHealth()

# Check system health
alerts = health.check_health()
if alerts:
    print(f"[!] {len(alerts)} alert(s) detected:")
    for alert in alerts:
        print(f"  [{alert.severity.upper()}] {alert.agent_name}: {alert.message}")
else:
    print("[OK] All systems healthy!")
```

### Step 3: Integration with Forge Workflows

**Use Case 1: Pre-Orchestration Health Check**
```python
# Before assigning tasks, check team health
health = AgentHealth()
alerts = health.check_health()

critical = [a for a in alerts if a.severity == 'critical']
if critical:
    print("[STOP] Cannot orchestrate - critical issues detected!")
    for alert in critical:
        print(f"  {alert.agent_name}: {alert.message}")
else:
    print("[OK] Team healthy - proceeding with orchestration")
```

**Use Case 2: Team Efficiency Review**
```python
# Review team performance before daily standup
health = AgentHealth()
efficiency = health.get_efficiency_report()

print("=== TEAM EFFICIENCY REPORT ===")
sorted_agents = sorted(efficiency.items(), 
                       key=lambda x: x[1]['efficiency_score'], 
                       reverse=True)
for agent, metrics in sorted_agents:
    print(f"{agent}: {metrics['efficiency_score']:.1f}/100 "
          f"({metrics['success_rate']:.1%} success, "
          f"${metrics['cost_per_success']:.2f}/success)")
```

### Step 4: Common Forge Commands

```bash
# Check all agent statuses
python agenthealth.py check-health

# View team efficiency
python agenthealth.py efficiency

# Get system-wide stats
python agenthealth.py system

# View active alerts
python agenthealth.py alerts
```

### Next Steps for Forge
1. Add health check to session start routine
2. Set up SynapseLink alerts for critical issues
3. Review efficiency weekly to optimize task assignment
4. See [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) for BCH integration

---

## ⚡ ATLAS QUICK START

**Role:** Executor / Builder  
**Time:** 5 minutes  
**Goal:** Track tool building sessions, measure build efficiency

### Step 1: Installation Check

```python
import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
from agenthealth import AgentHealth

health = AgentHealth()
print("[OK] AgentHealth imported successfully!")
```

### Step 2: First Use - Track a Build Session

```python
from agenthealth import AgentHealth
import time

health = AgentHealth()
tool_name = "MyNewTool"
session_id = f"atlas_build_{int(time.time())}"

# Start tracking
health.start_session('ATLAS', session_id, 'tool_creation')
health.send_heartbeat('ATLAS', 'active', f'Building {tool_name}', '0%', session_id)
print(f"[OK] Session started: {session_id}")

# ... do your tool building work ...

# When complete
health.end_session(session_id, success=True, cost=0.50, tokens_used=5000, tools_called=20)
health.send_heartbeat('ATLAS', 'idle')
print("[OK] Session complete!")
```

### Step 3: Integration with Build Workflows

**Use Case 1: Full Build Session Tracking**
```python
from agenthealth import AgentHealth
import time

health = AgentHealth()
session_id = f"build_{int(time.time())}"

try:
    # Phase 0: Start
    health.start_session('ATLAS', session_id, 'tool_creation')
    health.send_heartbeat('ATLAS', 'active', 'Starting build', '0%', session_id)
    
    # Phase 1: Development
    health.send_heartbeat('ATLAS', 'active', 'Core development', '25%', session_id)
    # ... development work ...
    
    # Phase 2: Testing
    health.send_heartbeat('ATLAS', 'active', 'Writing tests', '50%', session_id)
    # ... testing work ...
    
    # Phase 3: Documentation
    health.send_heartbeat('ATLAS', 'active', 'Creating docs', '75%', session_id)
    # ... documentation ...
    
    # Phase 4: Deployment
    health.send_heartbeat('ATLAS', 'active', 'GitHub deployment', '90%', session_id)
    # ... deployment ...
    
    # Success!
    health.end_session(session_id, success=True, cost=0.75, tokens_used=8000)
    health.send_heartbeat('ATLAS', 'idle', 'Build complete!', '100%')
    
except Exception as e:
    # Failure - record error
    health.end_session(session_id, success=False, error_message=str(e))
    health.send_heartbeat('ATLAS', 'error', f'Build failed: {e}')
    raise
```

**Use Case 2: Check Personal Stats**
```python
health = AgentHealth()
my_stats = health.get_agent_stats('ATLAS')

print("=== MY BUILD STATS ===")
print(f"Total Builds: {my_stats['total_sessions']}")
print(f"Successful: {my_stats['successful_sessions']}")
print(f"Success Rate: {my_stats['success_rate']:.1%}")
print(f"Avg Duration: {my_stats['avg_duration_minutes']:.1f} min")
print(f"Cost/Success: ${my_stats['cost_per_success']:.2f}")
```

### Step 4: Common Atlas Commands

```bash
# Send heartbeat during work
python agenthealth.py heartbeat ATLAS active "Building tool" "50%"

# Check my stats
python agenthealth.py stats ATLAS

# View active sessions
python agenthealth.py active
```

### Next Steps for Atlas
1. Add session tracking to Holy Grail automation
2. Compare efficiency across builds
3. Track cost per tool created
4. See [EXAMPLES.md](EXAMPLES.md) for more patterns

---

## 🐧 CLIO QUICK START

**Role:** Linux / Ubuntu Agent  
**Time:** 5 minutes  
**Goal:** Monitor Linux operations, track system tasks

### Step 1: Linux Installation

```bash
# Clone or ensure AgentHealth is available
cd /path/to/AutoProjects/AgentHealth

# Verify Python 3.8+
python3 --version

# Test AgentHealth
python3 agenthealth.py --help
```

### Step 2: First Use - Send Heartbeat

```bash
# Send heartbeat from CLI
python3 agenthealth.py heartbeat CLIO active "System monitoring" "continuous"

# Check health
python3 agenthealth.py check-health

# View stats
python3 agenthealth.py stats CLIO
```

### Step 3: Integration with Linux Workflows

**Use Case 1: Cron-based Heartbeat**
```bash
# Add to crontab (crontab -e)
# Send heartbeat every 5 minutes
*/5 * * * * cd /path/to/AgentHealth && python3 agenthealth.py heartbeat CLIO active "Monitoring" >/dev/null 2>&1
```

**Use Case 2: Health Check Script**
```bash
#!/bin/bash
# health_check.sh - Run periodically to check Team Brain health

cd /path/to/AgentHealth

# Check health
HEALTH=$(python3 agenthealth.py check-health 2>&1)

# If critical alerts, notify via Synapse
if echo "$HEALTH" | grep -qi "critical"; then
    cd /path/to/SynapseLink
    python3 synapselink.py send "FORGE,LOGAN" "CLIO Health Alert" "$HEALTH" "HIGH"
fi
```

**Use Case 3: Service Task Tracking**
```bash
#!/bin/bash
# Track a service operation

SESSION_ID="clio_service_$(date +%s)"
cd /path/to/AgentHealth

# Start session
python3 agenthealth.py start-session CLIO "$SESSION_ID" system_maintenance

# Do work
python3 agenthealth.py heartbeat CLIO active "Running maintenance" "50%"
# ... actual work ...

# End session
python3 agenthealth.py end-session "$SESSION_ID" true 0.0 0 5
```

### Step 4: Common Clio Commands

```bash
# Heartbeat
python3 agenthealth.py heartbeat CLIO active "Task description"

# Start task tracking
python3 agenthealth.py start-session CLIO session_123 task_type

# End task
python3 agenthealth.py end-session session_123 true

# Check system health
python3 agenthealth.py check-health
```

### Next Steps for Clio
1. Set up cron-based heartbeat
2. Create health check alert script
3. Integrate with systemd service monitoring
4. See [CHEAT_SHEET.txt](CHEAT_SHEET.txt) for all commands

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent  
**Time:** 5 minutes  
**Goal:** Cross-platform health monitoring and coordination

### Step 1: Platform Detection

```python
import sys
import platform
sys.path.insert(0, '/path/to/AgentHealth')  # Adjust for your platform
from agenthealth import AgentHealth

health = AgentHealth()
system = platform.system()
print(f"[OK] AgentHealth running on {system}")
```

### Step 2: First Use - Cross-Platform Heartbeat

```python
from agenthealth import AgentHealth
import platform

health = AgentHealth()

# Platform-aware heartbeat
health.send_heartbeat(
    'NEXUS',
    'active',
    f'Monitoring on {platform.system()}',
    session_id=f'nexus_{platform.system().lower()}'
)
print("[OK] Heartbeat sent!")
```

### Step 3: Platform-Specific Considerations

**Windows:**
```python
# Database: C:\Users\username\.agenthealth.db
from pathlib import Path
db_path = Path.home() / '.agenthealth.db'
health = AgentHealth(db_path=str(db_path))
```

**Linux/macOS:**
```python
# Database: /home/username/.agenthealth.db
from pathlib import Path
db_path = Path.home() / '.agenthealth.db'
health = AgentHealth(db_path=str(db_path))
```

**Shared Database (All Platforms):**
```python
# Use network path or shared location
SHARED_DB = '/shared/path/health.db'  # Or Windows UNC path
health = AgentHealth(db_path=SHARED_DB)
```

### Step 4: Common Nexus Commands

```python
# Cross-platform health aggregation
from agenthealth import AgentHealth

health = AgentHealth()

# Get all agent stats
system_stats = health.get_system_stats()
print(f"Total Sessions: {system_stats['total_sessions']}")
print(f"Active Agents: {system_stats['total_agents']}")

# Efficiency comparison
efficiency = health.get_efficiency_report()
for agent, metrics in efficiency.items():
    print(f"{agent}: {metrics['efficiency_score']:.1f}/100")
```

### Next Steps for Nexus
1. Set up shared database for cross-system monitoring
2. Create aggregation scripts
3. Implement platform-specific alerting
4. See [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) for coordination patterns

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)  
**Time:** 5 minutes  
**Goal:** Track execution tasks at zero cost

### Step 1: Verify Free Access

```bash
cd /path/to/AgentHealth

# No API key required - it's all local!
python agenthealth.py --help
```

### Step 2: First Use - Track Free Execution

```bash
# Start a task
python agenthealth.py start-session BOLT task_001 code_execution

# Send progress updates
python agenthealth.py heartbeat BOLT active "Executing code" "25%"
python agenthealth.py heartbeat BOLT active "Executing code" "50%"
python agenthealth.py heartbeat BOLT active "Executing code" "75%"

# Complete (note: cost=0 for Bolt - FREE!)
python agenthealth.py end-session task_001 true 0.0 0 10
```

### Step 3: Integration with Bolt Workflows

**Use Case 1: Bulk Task Execution**
```bash
#!/bin/bash
# Execute multiple tasks with tracking

for i in {1..5}; do
    SESSION="bolt_batch_$i"
    
    # Start
    python agenthealth.py start-session BOLT "$SESSION" batch_execution
    
    # Work
    python agenthealth.py heartbeat BOLT active "Batch task $i" "50%"
    # ... actual work ...
    
    # Complete (FREE!)
    python agenthealth.py end-session "$SESSION" true 0.0 0 5
done
```

**Use Case 2: Compare Efficiency (Bolt vs Paid)**
```python
from agenthealth import AgentHealth

health = AgentHealth()
efficiency = health.get_efficiency_report()

# Compare Bolt (free) vs paid agents
bolt = efficiency.get('BOLT', {})
forge = efficiency.get('FORGE', {})

print("=== COST COMPARISON ===")
print(f"BOLT Cost/Success: ${bolt.get('cost_per_success', 0):.2f} (FREE!)")
print(f"FORGE Cost/Success: ${forge.get('cost_per_success', 0):.2f}")
print(f"\nBOLT Efficiency: {bolt.get('efficiency_score', 0):.1f}/100")
print(f"FORGE Efficiency: {forge.get('efficiency_score', 0):.1f}/100")
```

### Step 4: Common Bolt Commands

```bash
# Quick heartbeat
python agenthealth.py heartbeat BOLT active "Working"

# Start task
python agenthealth.py start-session BOLT task_id task_type

# End task (always $0 cost!)
python agenthealth.py end-session task_id true 0.0 0 10

# Check my stats
python agenthealth.py stats BOLT
```

### Next Steps for Bolt
1. Track all executions to measure efficiency
2. Compare cost savings vs paid agents
3. Identify tasks ideal for free execution
4. See [EXAMPLES.md](EXAMPLES.md) for batch patterns

---

## 👤 LOGAN QUICK START

**Role:** Human User / Team Lead  
**Time:** 5 minutes  
**Goal:** Monitor team, review efficiency, manage alerts

### Step 1: Quick Health Check

```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth

# Check team health
python agenthealth.py check-health

# View efficiency leaderboard
python agenthealth.py efficiency

# Get system overview
python agenthealth.py system
```

### Step 2: Dashboard Script

Save this as `dashboard.py`:
```python
#!/usr/bin/env python3
"""Quick Team Brain health dashboard for Logan."""

import sys
sys.path.insert(0, r'C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHealth')
from agenthealth import AgentHealth

health = AgentHealth()

print("=" * 60)
print("TEAM BRAIN HEALTH DASHBOARD")
print("=" * 60)

# Alerts
alerts = health.check_health()
if alerts:
    print(f"\n[!] {len(alerts)} ALERT(S):")
    for a in alerts:
        print(f"  [{a.severity.upper()}] {a.agent_name}: {a.message}")
else:
    print("\n[OK] No alerts - all systems healthy!")

# Active sessions
active = health.get_active_sessions()
print(f"\n[i] {len(active)} active session(s)")
for s in active:
    print(f"  {s['agent_name']}: {s['task_type']} ({s['duration_minutes']:.0f} min)")

# Efficiency
print("\n[i] Efficiency Leaderboard:")
efficiency = health.get_efficiency_report()
for agent, m in sorted(efficiency.items(), key=lambda x: x[1]['efficiency_score'], reverse=True)[:5]:
    print(f"  {agent}: {m['efficiency_score']:.0f}/100 ({m['success_rate']:.0%} success)")

print("\n" + "=" * 60)
```

Run with: `python dashboard.py`

### Step 3: BCH Integration (When Available)

```
@agenthealth health      # Quick health check
@agenthealth efficiency  # Team efficiency
@agenthealth alerts      # View alerts
@agenthealth stats FORGE # Agent details
```

### Next Steps for Logan
1. Run dashboard periodically
2. Review efficiency reports weekly
3. Follow up on critical alerts
4. See [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) for BCH setup

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: https://github.com/DonkRonk17/AgentHealth/issues
- Synapse: Post in THE_SYNAPSE/active/
- Direct: Message tool builder

---

**Last Updated:** January 2026  
**Maintained By:** Atlas / Forge (Team Brain)  
**For:** Logan Smith / Metaphy LLC

# AgentHealth - Real-World Examples

This file contains 10 practical examples demonstrating how to use AgentHealth for Team Brain monitoring.

---

## Example 1: Basic Agent Monitoring

**Scenario:** Monitor a single agent's activity.

```python
from agenthealth import AgentHealth
import time

health = AgentHealth()

# Agent starts work
health.send_heartbeat('FORGE', 'active', 'Building AgentHealth', '0%')

# Periodic updates
time.sleep(300)  # 5 minutes
health.send_heartbeat('FORGE', 'active', 'Writing tests', '50%')

time.sleep(300)
health.send_heartbeat('FORGE', 'active', 'Creating docs', '90%')

# Agent finishes
health.send_heartbeat('FORGE', 'idle')

# Check last status
last_hb = health.get_last_heartbeat('FORGE')
print(f"FORGE last seen: {last_hb.status} - {last_hb.current_task}")
```

**Output:**
```
FORGE last seen: idle - Creating docs
```

---

## Example 2: Session Tracking with Metrics

**Scenario:** Track a complete session with cost and token metrics.

```python
from agenthealth import AgentHealth
import time

health = AgentHealth()

# Start session
session_id = 'forge_tool_creation_001'
health.start_session('FORGE', session_id, 'tool_creation')

# Simulate work
print("Working on tool...")
time.sleep(2)

# End with metrics
health.end_session(
    session_id,
    success=True,
    cost=0.75,
    tokens_used=8500,
    tools_called=25
)

# View session history
history = health.get_session_history('FORGE', limit=1)
session = history[0]

print(f"\nSession Complete:")
print(f"  Duration: {session['duration_minutes']:.1f} minutes")
print(f"  Cost: ${session['cost']:.2f}")
print(f"  Tokens: {session['tokens_used']:,}")
print(f"  Tools: {session['tools_called']}")
print(f"  Success: {'✅' if session['success'] else '❌'}")
```

**Output:**
```
Working on tool...

Session Complete:
  Duration: 0.0 minutes
  Cost: $0.75
  Tokens: 8,500
  Tools: 25
  Success: ✅
```

---

## Example 3: Health Check Automation

**Scenario:** Automated health monitoring with alert notifications.

```python
from agenthealth import AgentHealth
import time

health = AgentHealth()

# Simulate stuck session (manually set old start time for demo)
import sqlite3
conn = sqlite3.connect(health.db_path)
cursor = conn.cursor()
old_time = time.time() - (45 * 60)  # 45 minutes ago
cursor.execute('''
    INSERT INTO sessions (agent_name, session_id, task_type, start_time)
    VALUES ('BOLT', 'stuck_session', 'debugging', ?)
''', (old_time,))
conn.commit()
conn.close()

# Run health check
print("Running health checks...\n")
alerts = health.check_health()

if alerts:
    print(f"⚠️  {len(alerts)} ALERT(S) DETECTED:\n")
    for alert in alerts:
        severity_icon = '🔴' if alert.severity == 'critical' else '🟡'
        print(f"{severity_icon} [{alert.severity.upper()}] {alert.agent_name}")
        print(f"   Type: {alert.alert_type}")
        print(f"   Message: {alert.message}")
        print()
else:
    print("✅ All systems healthy!")
```

**Output:**
```
Running health checks...

⚠️  1 ALERT(S) DETECTED:

🟡 [WARNING] BOLT
   Type: stuck_session
   Message: Session running for 45.0 minutes
```

---

## Example 4: Efficiency Comparison

**Scenario:** Compare performance across multiple agents.

```python
from agenthealth import AgentHealth

health = AgentHealth()

# Create sample data for multiple agents
agents_data = {
    'FORGE': [(True, 0.50), (True, 0.45), (True, 0.55), (False, 0.60), (True, 0.48)],
    'BOLT': [(True, 0.30), (True, 0.28), (True, 0.32), (True, 0.29), (True, 0.31)],
    'CLIO': [(True, 0.80), (False, 0.85), (False, 0.90), (True, 0.75), (False, 0.88)],
}

for agent, sessions in agents_data.items():
    for i, (success, cost) in enumerate(sessions):
        session_id = f'{agent}_sess_{i}'
        health.start_session(agent, session_id, 'test_task')
        health.end_session(session_id, success, cost=cost, tokens_used=5000)

# Generate efficiency report
print("EFFICIENCY LEADERBOARD\n" + "="*50)
efficiency = health.get_efficiency_report()

sorted_agents = sorted(efficiency.items(), key=lambda x: x[1]['efficiency_score'], reverse=True)

for rank, (agent, metrics) in enumerate(sorted_agents, 1):
    print(f"\n{rank}. {agent} - Score: {metrics['efficiency_score']:.1f}/100")
    print(f"   Success Rate: {metrics['success_rate']:.1%}")
    print(f"   Cost/Success: ${metrics['cost_per_success']:.2f}")
    print(f"   Avg Duration: {metrics['avg_duration_minutes']:.1f} min")
```

**Output:**
```
EFFICIENCY LEADERBOARD
==================================================

1. BOLT - Score: 98.8/100
   Success Rate: 100.0%
   Cost/Success: $0.30
   Avg Duration: 0.0 min

2. FORGE - Score: 90.0/100
   Success Rate: 80.0%
   Cost/Success: $0.50
   Avg Duration: 0.0 min

3. CLIO - Score: 60.0/100
   Success Rate: 40.0%
   Cost/Success: $0.80
   Avg Duration: 0.0 min
```

---

## Example 5: Alert Notification Integration (with SynapseLink)

**Scenario:** Automatically notify Team Brain of critical issues.

```python
from agenthealth import AgentHealth

health = AgentHealth()

# Check for critical alerts
alerts = health.check_health()
critical_alerts = [a for a in alerts if a.severity == 'critical']

if critical_alerts:
    # Import SynapseLink for notifications
    import sys
    sys.path.insert(0, 'C:/Users/logan/OneDrive/Documents/AutoProjects/SynapseLink')
    from synapselink import quick_send
    
    for alert in critical_alerts:
        message = f"""
CRITICAL HEALTH ALERT

Agent: {alert.agent_name}
Type: {alert.alert_type}
Message: {alert.message}

Details: {alert.details}

Immediate investigation required!
"""
        
        quick_send(
            recipients='LOGAN,FORGE,NEXUS',
            subject=f'CRITICAL: {alert.agent_name} Health Alert',
            message=message,
            priority='HIGH'
        )
        
        print(f"✉️  Critical alert sent for {alert.agent_name}")
else:
    print("✅ No critical alerts")
```

**Output:**
```
✉️  Critical alert sent for BOLT
Message sent to: LOGAN,FORGE,NEXUS
```

---

## Example 6: Real-Time Dashboard

**Scenario:** Create a continuously updating health dashboard.

```python
from agenthealth import AgentHealth
import time
import os

health = AgentHealth()

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def display_dashboard():
    clear_screen()
    
    print("="*60)
    print("TEAM BRAIN HEALTH DASHBOARD")
    print("="*60)
    print(f"Updated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Active sessions
    active = health.get_active_sessions()
    print(f"🔄 ACTIVE SESSIONS: {len(active)}")
    if active:
        for session in active:
            duration = session['duration_minutes']
            status_icon = '🟢' if duration < 15 else ('🟡' if duration < 30 else '🔴')
            print(f"   {status_icon} {session['agent_name']}: {session['task_type']} ({duration:.1f} min)")
    else:
        print("   No active sessions")
    
    # Alerts
    alerts = health.get_alerts()
    print(f"\n⚠️  ALERTS: {len(alerts)}")
    if alerts:
        for alert in alerts[:5]:  # Show top 5
            severity_icon = '🔴' if alert['severity'] == 'critical' else '🟡'
            print(f"   {severity_icon} {alert['agent_name']}: {alert['message']}")
    else:
        print("   ✅ All systems healthy")
    
    # System stats
    stats = health.get_system_stats()
    print(f"\n📊 SYSTEM STATISTICS")
    print(f"   Total Sessions: {stats['total_sessions']}")
    print(f"   Success Rate: {stats['system_success_rate']:.1%}")
    print(f"   Total Cost: ${stats['total_cost']:.2f}")
    print(f"   Active Agents: {stats['total_agents']}")

# Run dashboard (Ctrl+C to exit)
try:
    while True:
        display_dashboard()
        time.sleep(30)  # Refresh every 30 seconds
except KeyboardInterrupt:
    print("\n\nDashboard stopped.")
```

**Output:**
```
============================================================
TEAM BRAIN HEALTH DASHBOARD
============================================================
Updated: 2026-01-19 08:15:30

🔄 ACTIVE SESSIONS: 2
   🟢 FORGE: tool_creation (5.2 min)
   🟡 BOLT: debugging (18.7 min)

⚠️  ALERTS: 0
   ✅ All systems healthy

📊 SYSTEM STATISTICS
   Total Sessions: 47
   Success Rate: 89.4%
   Total Cost: $23.50
   Active Agents: 5
```

---

## Example 7: Cost Analysis by Task Type

**Scenario:** Analyze costs broken down by task type.

```python
from agenthealth import AgentHealth
from collections import defaultdict

health = AgentHealth()

# Get all completed sessions
all_history = health.get_session_history(agent_name=None, limit=100)

# Group by task type
task_costs = defaultdict(lambda: {'count': 0, 'total_cost': 0, 'successful': 0})

for session in all_history:
    task_type = session['task_type']
    task_costs[task_type]['count'] += 1
    task_costs[task_type]['total_cost'] += session['cost']
    if session['success']:
        task_costs[task_type]['successful'] += 1

# Display analysis
print("COST ANALYSIS BY TASK TYPE\n" + "="*60)

for task_type, data in sorted(task_costs.items(), key=lambda x: x[1]['total_cost'], reverse=True):
    avg_cost = data['total_cost'] / data['count']
    success_rate = data['successful'] / data['count']
    
    print(f"\n{task_type}:")
    print(f"  Sessions: {data['count']}")
    print(f"  Total Cost: ${data['total_cost']:.2f}")
    print(f"  Avg Cost: ${avg_cost:.2f}")
    print(f"  Success Rate: {success_rate:.1%}")
```

**Output:**
```
COST ANALYSIS BY TASK TYPE
============================================================

tool_creation:
  Sessions: 25
  Total Cost: $12.50
  Avg Cost: $0.50
  Success Rate: 92.0%

debugging:
  Sessions: 15
  Total Cost: $9.00
  Avg Cost: $0.60
  Success Rate: 80.0%

testing:
  Sessions: 10
  Total Cost: $3.00
  Avg Cost: $0.30
  Success Rate: 100.0%
```

---

## Example 8: Multi-Agent Coordination Monitoring

**Scenario:** Monitor multiple agents working on related tasks.

```python
from agenthealth import AgentHealth
import time

health = AgentHealth()

# Simulate coordinated work
coordination_id = 'project_alpha'

# FORGE: Planning phase
forge_session = f'{coordination_id}_forge_planning'
health.start_session('FORGE', forge_session, 'planning')
health.send_heartbeat('FORGE', 'active', 'Creating project plan', '100%', forge_session)
time.sleep(1)
health.end_session(forge_session, success=True, cost=0.40, tokens_used=4000, tools_called=8)

# BOLT: Execution phase
bolt_session = f'{coordination_id}_bolt_execution'
health.start_session('BOLT', bolt_session, 'execution')
health.send_heartbeat('BOLT', 'active', 'Implementing features', '70%', bolt_session)
time.sleep(1)
health.end_session(bolt_session, success=True, cost=0.60, tokens_used=6000, tools_called=15)

# CLIO: Testing phase
clio_session = f'{coordination_id}_clio_testing'
health.start_session('CLIO', clio_session, 'testing')
health.send_heartbeat('CLIO', 'active', 'Running test suite', '50%', clio_session)
# CLIO still working...

# Check coordination status
print(f"PROJECT COORDINATION STATUS: {coordination_id}\n" + "="*60)

active = health.get_active_sessions()
completed = health.get_session_history(limit=100)

# Find related sessions
related = [s for s in completed if coordination_id in s['session_id']]
related_active = [s for s in active if coordination_id in s['session_id']]

print(f"\nCompleted Phases: {len(related)}")
for session in related:
    print(f"  ✅ {session['agent_name']}: {session['task_type']} (${session['cost']:.2f})")

print(f"\nActive Phases: {len(related_active)}")
for session in related_active:
    print(f"  🔄 {session['agent_name']}: {session['task_type']} ({session['duration_minutes']:.1f} min)")

total_cost = sum(s['cost'] for s in related)
print(f"\nTotal Project Cost: ${total_cost:.2f}")
```

**Output:**
```
PROJECT COORDINATION STATUS: project_alpha
============================================================

Completed Phases: 2
  ✅ FORGE: planning ($0.40)
  ✅ BOLT: execution ($0.60)

Active Phases: 1
  🔄 CLIO: testing (0.0 min)

Total Project Cost: $1.00
```

---

## Example 9: Performance Optimization Identification

**Scenario:** Identify which agents/tasks need optimization.

```python
from agenthealth import AgentHealth

health = AgentHealth()

# Analyze all agents
print("PERFORMANCE OPTIMIZATION RECOMMENDATIONS\n" + "="*60)

agents = ['FORGE', 'BOLT', 'CLIO', 'NEXUS']

for agent in agents:
    stats = health.get_agent_stats(agent)
    
    if stats['total_sessions'] < 3:
        continue  # Not enough data
    
    print(f"\n{agent}:")
    
    # Check success rate
    if stats['success_rate'] < 0.8:
        print(f"  🔴 LOW SUCCESS RATE ({stats['success_rate']:.1%})")
        print(f"     → Recommendation: Review error patterns, improve error handling")
    
    # Check cost efficiency
    if stats['cost_per_success'] > 0.75:
        print(f"  🟡 HIGH COST PER SUCCESS (${stats['cost_per_success']:.2f})")
        print(f"     → Recommendation: Optimize prompts, reduce token usage")
    
    # Check speed
    if stats['avg_duration_minutes'] > 20:
        print(f"  🟡 SLOW AVERAGE DURATION ({stats['avg_duration_minutes']:.1f} min)")
        print(f"     → Recommendation: Investigate bottlenecks, parallelize tasks")
    
    # All good
    if (stats['success_rate'] >= 0.8 and 
        stats['cost_per_success'] <= 0.75 and 
        stats['avg_duration_minutes'] <= 20):
        print(f"  ✅ PERFORMING WELL")
        print(f"     Success: {stats['success_rate']:.1%}, Cost: ${stats['cost_per_success']:.2f}")
```

**Output:**
```
PERFORMANCE OPTIMIZATION RECOMMENDATIONS
============================================================

FORGE:
  ✅ PERFORMING WELL
     Success: 92.0%, Cost: $0.50

BOLT:
  ✅ PERFORMING WELL
     Success: 100.0%, Cost: $0.30

CLIO:
  🔴 LOW SUCCESS RATE (40.0%)
     → Recommendation: Review error patterns, improve error handling
  🟡 HIGH COST PER SUCCESS ($0.85)
     → Recommendation: Optimize prompts, reduce token usage
```

---

## Example 10: Historical Trend Analysis

**Scenario:** Analyze agent performance over time.

```python
from agenthealth import AgentHealth
from datetime import datetime, timedelta

health = AgentHealth()

agent = 'FORGE'
print(f"HISTORICAL TREND ANALYSIS: {agent}\n" + "="*60)

# Get recent history
history = health.get_session_history(agent, limit=50)

if not history:
    print("No data available")
else:
    # Group by day
    from collections import defaultdict
    daily_stats = defaultdict(lambda: {'sessions': 0, 'successful': 0, 'cost': 0})
    
    for session in history:
        day = datetime.fromtimestamp(session['start_time']).strftime('%Y-%m-%d')
        daily_stats[day]['sessions'] += 1
        if session['success']:
            daily_stats[day]['successful'] += 1
        daily_stats[day]['cost'] += session['cost']
    
    # Display trend
    print(f"\nDaily Performance (last {len(daily_stats)} days):\n")
    
    for day in sorted(daily_stats.keys(), reverse=True)[:7]:  # Last 7 days
        stats = daily_stats[day]
        success_rate = stats['successful'] / stats['sessions']
        
        trend_icon = '📈' if success_rate >= 0.8 else ('📊' if success_rate >= 0.6 else '📉')
        
        print(f"{trend_icon} {day}:")
        print(f"   Sessions: {stats['sessions']}")
        print(f"   Success Rate: {success_rate:.1%}")
        print(f"   Total Cost: ${stats['cost']:.2f}")
        print()
```

**Output:**
```
HISTORICAL TREND ANALYSIS: FORGE
============================================================

Daily Performance (last 3 days):

📈 2026-01-19:
   Sessions: 8
   Success Rate: 87.5%
   Total Cost: $4.00

📊 2026-01-18:
   Sessions: 12
   Success Rate: 75.0%
   Total Cost: $6.00

📈 2026-01-17:
   Sessions: 10
   Success Rate: 90.0%
   Total Cost: $5.00
```

---

## Additional Resources

- **README.md** - Complete documentation
- **CHEAT_SHEET.txt** - Quick reference guide
- **test_agenthealth.py** - Comprehensive test suite
- **GitHub** - https://github.com/DonkRonk17/AgentHealth

---

**Built for Team Brain autonomous operations. Monitor smartly, optimize continuously!** 💙

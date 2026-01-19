#!/usr/bin/env python3
"""
Comprehensive test suite for AgentHealth
Tests heartbeats, session tracking, health monitoring, and analytics.
"""

import unittest
import tempfile
import time
from pathlib import Path
from agenthealth import AgentHealth, Heartbeat, SessionMetrics, HealthAlert


class TestAgentHealth(unittest.TestCase):
    """Test AgentHealth functionality."""
    
    def setUp(self):
        """Create temporary database for each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.health = AgentHealth(db_path=Path(self.temp_db.name))
    
    def tearDown(self):
        """Clean up temporary database."""
        Path(self.temp_db.name).unlink(missing_ok=True)
    
    # ========================================================================
    # HEARTBEAT TESTS
    # ========================================================================
    
    def test_send_heartbeat(self):
        """Test sending agent heartbeat."""
        result = self.health.send_heartbeat(
            'FORGE',
            'active',
            current_task='Building tool',
            progress='50%',
            session_id='sess_123'
        )
        self.assertTrue(result)
    
    def test_get_last_heartbeat(self):
        """Test retrieving last heartbeat."""
        self.health.send_heartbeat('FORGE', 'active', current_task='Task A')
        time.sleep(0.1)
        self.health.send_heartbeat('FORGE', 'idle')
        
        hb = self.health.get_last_heartbeat('FORGE')
        self.assertIsNotNone(hb)
        self.assertEqual(hb.agent_name, 'FORGE')
        self.assertEqual(hb.status, 'idle')
    
    def test_get_all_heartbeats(self):
        """Test retrieving all heartbeats."""
        self.health.send_heartbeat('FORGE', 'active')
        self.health.send_heartbeat('BOLT', 'active')
        self.health.send_heartbeat('CLIO', 'idle')
        
        heartbeats = self.health.get_all_heartbeats()
        self.assertEqual(len(heartbeats), 3)
    
    def test_heartbeats_with_timestamp_filter(self):
        """Test filtering heartbeats by timestamp."""
        self.health.send_heartbeat('FORGE', 'active')
        since = time.time()
        time.sleep(0.1)
        self.health.send_heartbeat('BOLT', 'active')
        
        heartbeats = self.health.get_all_heartbeats(since=since)
        self.assertEqual(len(heartbeats), 1)
        self.assertEqual(heartbeats[0].agent_name, 'BOLT')
    
    # ========================================================================
    # SESSION TRACKING TESTS
    # ========================================================================
    
    def test_start_session(self):
        """Test starting a session."""
        result = self.health.start_session('FORGE', 'sess_001', 'tool_creation')
        self.assertTrue(result)
    
    def test_end_session(self):
        """Test ending a session."""
        self.health.start_session('FORGE', 'sess_001', 'tool_creation')
        result = self.health.end_session(
            'sess_001',
            success=True,
            cost=0.50,
            tokens_used=5000,
            tools_called=10
        )
        self.assertTrue(result)
    
    def test_get_active_sessions(self):
        """Test retrieving active sessions."""
        self.health.start_session('FORGE', 'sess_001', 'tool_creation')
        self.health.start_session('BOLT', 'sess_002', 'debugging')
        
        active = self.health.get_active_sessions()
        self.assertEqual(len(active), 2)
        self.assertTrue(all('duration_minutes' in s for s in active))
    
    def test_get_session_history(self):
        """Test retrieving session history."""
        self.health.start_session('FORGE', 'sess_001', 'tool_creation')
        self.health.end_session('sess_001', success=True, cost=0.50)
        
        self.health.start_session('FORGE', 'sess_002', 'testing')
        self.health.end_session('sess_002', success=False, error_message='Test failed')
        
        history = self.health.get_session_history('FORGE')
        self.assertEqual(len(history), 2)
        # History is DESC order, so most recent (sess_002, failed) is first
        self.assertFalse(history[0]['success'])
        self.assertTrue(history[1]['success'])
    
    def test_session_history_all_agents(self):
        """Test retrieving session history for all agents."""
        self.health.start_session('FORGE', 'sess_001', 'tool_creation')
        self.health.end_session('sess_001', success=True)
        
        self.health.start_session('BOLT', 'sess_002', 'execution')
        self.health.end_session('sess_002', success=True)
        
        history = self.health.get_session_history()
        self.assertEqual(len(history), 2)
    
    # ========================================================================
    # HEALTH MONITORING TESTS
    # ========================================================================
    
    def test_check_health_no_issues(self):
        """Test health check with no issues."""
        self.health.send_heartbeat('FORGE', 'active')
        alerts = self.health.check_health()
        self.assertEqual(len(alerts), 0)
    
    def test_check_health_stuck_session(self):
        """Test detection of stuck session."""
        # Create a session that started 35 minutes ago
        self.health.start_session('FORGE', 'sess_stuck', 'long_task')
        
        # Manually update start_time to simulate old session
        import sqlite3
        conn = sqlite3.connect(self.health.db_path)
        cursor = conn.cursor()
        old_time = time.time() - (35 * 60)  # 35 minutes ago
        cursor.execute('UPDATE sessions SET start_time = ? WHERE session_id = ?', 
                      (old_time, 'sess_stuck'))
        conn.commit()
        conn.close()
        
        alerts = self.health.check_health()
        stuck_alerts = [a for a in alerts if a.alert_type == 'stuck_session']
        self.assertGreater(len(stuck_alerts), 0)
    
    def test_check_health_repeated_failure(self):
        """Test detection of repeated failures."""
        # Need to send heartbeat first so agent is in system
        self.health.send_heartbeat('FORGE', 'active')
        
        # Create 5 failed sessions
        for i in range(5):
            self.health.start_session('FORGE', f'sess_{i}', 'task')
            self.health.end_session(f'sess_{i}', success=False)
        
        alerts = self.health.check_health()
        failure_alerts = [a for a in alerts if a.alert_type == 'repeated_failure']
        self.assertGreater(len(failure_alerts), 0)
    
    def test_get_alerts(self):
        """Test retrieving alerts."""
        # Need heartbeat for agent to be detected
        self.health.send_heartbeat('FORGE', 'active')
        
        # Trigger an alert
        for i in range(5):
            self.health.start_session('FORGE', f'sess_{i}', 'task')
            self.health.end_session(f'sess_{i}', success=False)
        
        self.health.check_health()
        alerts = self.health.get_alerts()
        self.assertGreater(len(alerts), 0)
    
    def test_acknowledge_alert(self):
        """Test acknowledging alerts."""
        # Need heartbeat for agent to be detected
        self.health.send_heartbeat('FORGE', 'active')
        
        # Create alert
        for i in range(5):
            self.health.start_session('FORGE', f'sess_{i}', 'task')
            self.health.end_session(f'sess_{i}', success=False)
        
        self.health.check_health()
        alerts = self.health.get_alerts()
        
        # Verify we have alerts before proceeding
        self.assertGreater(len(alerts), 0)
        
        # Acknowledge first alert
        result = self.health.acknowledge_alert(alerts[0]['id'])
        self.assertTrue(result)
        
        # Check it's no longer in unacknowledged list
        unack_alerts = self.health.get_alerts(acknowledged=False)
        self.assertEqual(len(unack_alerts), len(alerts) - 1)
    
    # ========================================================================
    # ANALYTICS TESTS
    # ========================================================================
    
    def test_get_agent_stats(self):
        """Test getting agent statistics."""
        # Create some sessions
        for i in range(5):
            self.health.start_session('FORGE', f'sess_{i}', 'tool_creation')
            self.health.end_session(
                f'sess_{i}',
                success=(i % 2 == 0),  # 3 successes, 2 failures
                cost=0.25 * (i + 1),
                tokens_used=1000 * (i + 1),
                tools_called=5 * (i + 1)
            )
        
        stats = self.health.get_agent_stats('FORGE')
        self.assertEqual(stats['total_sessions'], 5)
        self.assertEqual(stats['successful_sessions'], 3)
        self.assertEqual(stats['failed_sessions'], 2)
        self.assertEqual(stats['success_rate'], 0.6)
        self.assertGreater(stats['total_cost'], 0)
    
    def test_get_system_stats(self):
        """Test getting system-wide statistics."""
        # Create sessions for multiple agents
        self.health.start_session('FORGE', 'sess_1', 'tool_creation')
        self.health.end_session('sess_1', success=True, cost=0.50)
        
        self.health.start_session('BOLT', 'sess_2', 'execution')
        self.health.end_session('sess_2', success=True, cost=0.30)
        
        stats = self.health.get_system_stats()
        self.assertEqual(stats['total_sessions'], 2)
        self.assertEqual(stats['successful_sessions'], 2)
        self.assertEqual(stats['total_agents'], 2)
        self.assertIn('agent_breakdown', stats)
    
    def test_get_efficiency_report(self):
        """Test getting efficiency report."""
        # Create sessions for FORGE
        for i in range(5):
            self.health.start_session('FORGE', f'forge_sess_{i}', 'tool_creation')
            self.health.end_session(f'forge_sess_{i}', success=True, cost=0.50, tokens_used=5000)
        
        # Create sessions for BOLT (less efficient)
        for i in range(5):
            self.health.start_session('BOLT', f'bolt_sess_{i}', 'execution')
            self.health.end_session(f'bolt_sess_{i}', success=(i % 2 == 0), cost=1.00, tokens_used=10000)
        
        report = self.health.get_efficiency_report()
        self.assertIn('FORGE', report)
        self.assertIn('BOLT', report)
        self.assertIn('efficiency_score', report['FORGE'])
        
        # FORGE should be more efficient (100% success vs 60%)
        self.assertGreater(report['FORGE']['efficiency_score'], report['BOLT']['efficiency_score'])
    
    def test_agent_stats_with_heartbeat(self):
        """Test agent stats include last heartbeat."""
        self.health.send_heartbeat('FORGE', 'active', current_task='Building tool')
        
        stats = self.health.get_agent_stats('FORGE')
        self.assertIn('last_heartbeat', stats)
        self.assertEqual(stats['last_heartbeat']['status'], 'active')
    
    # ========================================================================
    # EDGE CASES
    # ========================================================================
    
    def test_nonexistent_agent_heartbeat(self):
        """Test getting heartbeat for nonexistent agent."""
        hb = self.health.get_last_heartbeat('NONEXISTENT')
        self.assertIsNone(hb)
    
    def test_nonexistent_agent_stats(self):
        """Test getting stats for nonexistent agent."""
        stats = self.health.get_agent_stats('NONEXISTENT')
        self.assertEqual(stats['total_sessions'], 0)
        self.assertEqual(stats['success_rate'], 0.0)
    
    def test_empty_database_stats(self):
        """Test getting system stats from empty database."""
        stats = self.health.get_system_stats()
        self.assertEqual(stats['total_sessions'], 0)
        self.assertEqual(stats['active_sessions'], 0)


def run_tests():
    """Run all tests and display results."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestAgentHealth)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)

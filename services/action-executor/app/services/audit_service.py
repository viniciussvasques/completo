"""
Audit service for logging action execution attempts
"""
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging
from app.models.schemas import AuditLogEntry
from app.core.config import settings

logger = logging.getLogger(__name__)


class AuditService:
    """Service for auditing action execution attempts"""

    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self._current_log_file = None
        self._rotate_log_file()

    def _rotate_log_file(self):
        """Create new log file for today"""
        today = datetime.utcnow().strftime("%Y-%m-%d")
        self._current_log_file = self.log_dir / f"audit_{today}.jsonl"

    def _ensure_current_file(self):
        """Ensure we're writing to today's file"""
        today = datetime.utcnow().strftime("%Y-%m-%d")
        current_file_date = self._current_log_file.stem.split('_')[1]
        if current_file_date != today:
            self._rotate_log_file()

    def log_execution_attempt(self, entry: AuditLogEntry):
        """Log an action execution attempt"""
        if not settings.enable_audit_logging:
            return

        try:
            self._ensure_current_file()

            # Sanitize sensitive data
            sanitized_entry = self._sanitize_entry(entry)

            # Write to JSONL file
            with open(self._current_log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(sanitized_entry.to_dict(), ensure_ascii=False) + '\n')

            logger.info(f"Audit log: Action {entry.action_id} - {entry.action_type.value} - {'SUCCESS' if entry.success else 'FAILED'}")

        except Exception as e:
            logger.error(f"Failed to write audit log: {e}")

    def _sanitize_entry(self, entry: AuditLogEntry) -> AuditLogEntry:
        """Remove or mask sensitive data from audit entry"""
        if not settings.log_sensitive_data:
            # Create a copy and sanitize
            sanitized_data = entry.dict()

            # Remove potentially sensitive fields from result_summary
            if 'result_summary' in sanitized_data and sanitized_data['result_summary']:
                # Simple sanitization - remove email-like patterns, phone numbers, etc.
                import re
                summary = sanitized_data['result_summary']
                summary = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', summary)
                summary = re.sub(r'\(\d{2}\)\s*\d{4,5}-\d{4}', '[PHONE]', summary)
                sanitized_data['result_summary'] = summary

            return AuditLogEntry(**sanitized_data)

        return entry

    def get_recent_logs(self, days: int = 1) -> List[Dict[str, Any]]:
        """Get recent audit logs"""
        try:
            logs = []
            cutoff_date = datetime.utcnow() - timedelta(days=days)

            # Read from recent log files
            for log_file in self.log_dir.glob("audit_*.jsonl"):
                with open(log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            entry = json.loads(line)
                            entry_date = datetime.fromisoformat(entry['executed_at'])
                            if entry_date >= cutoff_date:
                                logs.append(entry)

            # Sort by execution time (newest first)
            logs.sort(key=lambda x: x['executed_at'], reverse=True)
            return logs

        except Exception as e:
            logger.error(f"Failed to read audit logs: {e}")
            return []

    def get_action_stats(self, days: int = 7) -> Dict[str, Any]:
        """Get statistics about action executions"""
        logs = self.get_recent_logs(days)

        stats = {
            'total_attempts': len(logs),
            'successful': sum(1 for log in logs if log['success']),
            'failed': sum(1 for log in logs if not log['success']),
            'by_type': {},
            'by_mode': {},
            'recent_errors': []
        }

        for log in logs:
            # Count by action type
            action_type = log['action_type']
            stats['by_type'][action_type] = stats['by_type'].get(action_type, 0) + 1

            # Count by execution mode
            mode = log['mode']
            stats['by_mode'][mode] = stats['by_mode'].get(mode, 0) + 1

            # Collect recent errors
            if not log['success'] and len(stats['recent_errors']) < 10:
                stats['recent_errors'].append({
                    'action_id': log['action_id'],
                    'action_type': log['action_type'],
                    'error': log.get('error', 'Unknown error'),
                    'executed_at': log['executed_at']
                })

        return stats


# Global instance
audit_service = AuditService()

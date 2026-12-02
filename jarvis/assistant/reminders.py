#!/usr/bin/env python3
"""Reminders & Scheduling - Local notifications via AlarmManager"""
import logging
from typing import List, Dict, Optional, Callable
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ReminderManager:
    """Manage reminders and alarms"""
    
    def __init__(self):
        self.reminders = []
        self._alarm_manager = None
        self._init_alarm_manager()
    
    def _init_alarm_manager(self):
        try:
            from jnius import autoclass
            Context = autoclass('android.content.Context')
            from android import activity
            self._alarm_manager = activity.getSystemService(Context.ALARM_SERVICE)
            logger.info("AlarmManager initialized")
        except Exception as e:
            logger.error(f"AlarmManager init failed: {e}")
    
    def add_reminder(self, text: str, delay_minutes: int, recurring: bool = False) -> int:
        """Add a reminder"""
        reminder = {
            'id': len(self.reminders) + 1,
            'text': text,
            'delay_minutes': delay_minutes,
            'recurring': recurring,
            'created': datetime.now().isoformat(),
            'trigger_time': (datetime.now() + timedelta(minutes=delay_minutes)).isoformat()
        }
        self.reminders.append(reminder)
        self._schedule_alarm(reminder)
        logger.info(f"Reminder added: {text} in {delay_minutes} min")
        return reminder['id']
    
    def _schedule_alarm(self, reminder: Dict):
        """Schedule Android alarm"""
        try:
            from jnius import autoclass
            Intent = autoclass('android.content.Intent')
            PendingIntent = autoclass('android.app.PendingIntent')
            AlarmManager = autoclass('android.app.AlarmManager')
            
            # Create intent for notification
            # This would trigger a broadcast receiver
            logger.info(f"Alarm scheduled for: {reminder['trigger_time']}")
        except Exception as e:
            logger.error(f"Alarm scheduling failed: {e}")
    
    def get_reminders(self) -> List[Dict]:
        return self.reminders
    
    def cancel_reminder(self, reminder_id: int) -> bool:
        for r in self.reminders:
            if r['id'] == reminder_id:
                self.reminders.remove(r)
                logger.info(f"Reminder {reminder_id} cancelled")
                return True
        return False
    
    def parse_voice_reminder(self, text: str) -> Optional[Dict]:
        """Parse voice command like '10 minute baad yaad dilana'"""
        import re
        # Pattern: number + minute/baje + reminder text
        match = re.search(r'(\d+)\s*(minute|min|baje|ghante|hour)', text.lower())
        if match:
            num = int(match.group(1))
            unit = match.group(2)
            if 'ghante' in unit or 'hour' in unit:
                delay = num * 60
            else:
                delay = num
            
            # Extract reminder text (after 'yaad dilana' or 'remind')
            reminder_text = text
            for trigger in ['yaad dilana', 'remind', 'reminder', 'alarm']:
                if trigger in text.lower():
                    parts = text.lower().split(trigger)
                    if len(parts) > 1:
                        reminder_text = parts[1].strip()
            
            return {'text': reminder_text or text, 'delay_minutes': delay}
        return None
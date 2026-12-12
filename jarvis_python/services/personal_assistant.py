"""
Personal Assistant Module
Alarms, reminders, notes, and calendar
Part of feature: Personal Assistant (Feature 43)
"""

import os
import json
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from utils.logger import logger


class PersonalAssistant:
    """Personal assistant: alarms, reminders, notes, calendar."""

    def __init__(self):
        self.notes_file = "data/personal_notes.json"
        self.reminders_file = "data/personal_reminders.json"
        self.calendar_file = "data/personal_calendar.json"
        self._ensure_data_files()
        self._lock = threading.Lock()

    def _ensure_data_files(self) -> None:
        """Ensure data files exist"""
        for filepath in [self.notes_file, self.reminders_file, self.calendar_file]:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            if not os.path.exists(filepath):
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump({}, f, ensure_ascii=False)

    # ---- Notes ----

    def add_note(self, title: str, content: str, category: str = "general") -> Dict[str, Any]:
        """Add a new note"""
        try:
            with self._lock:
                notes = self._load_notes()
                note_id = f"note_{datetime.now().timestamp()}"
                notes[note_id] = {
                    "id": note_id,
                    "title": title,
                    "content": content,
                    "category": category,
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                }
                self._save_notes(notes)
            logger.info(f"Note added: {title}", feature="personal_assistant")
            return {
                "success": True,
                "message": "Note add ho gaya.",
                "note_id": note_id
            }
        except Exception as e:
            logger.error(f"Failed to add note: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "message": "Note add karne me error aaya"}

    def get_notes(self, category: str = None) -> Dict[str, Any]:
        """Get all notes, optionally filtered by category"""
        try:
            with self._lock:
                notes = self._load_notes()
                if category:
                    filtered = {k: v for k, v in notes.items() if v.get("category") == category}
                    return {"success": True, "notes": list(filtered.values())}
                return {"success": True, "notes": list(notes.values())}
        except Exception as e:
            logger.error(f"Failed to get notes: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "notes": []}

    def update_note(self, note_id: str, title: str = None, content: str = None) -> Dict[str, Any]:
        """Update an existing note"""
        try:
            with self._lock:
                notes = self._load_notes()
                if note_id in notes:
                    if title:
                        notes[note_id]["title"] = title
                    if content:
                        notes[note_id]["content"] = content
                    notes[note_id]["updated_at"] = datetime.now().isoformat()
                    self._save_notes(notes)
                    return {
                        "success": True,
                        "message": "Note update ho gayi."
                    }
                return {"success": False, "message": "Note nahi mili"}
        except Exception as e:
            logger.error(f"Failed to update note: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "message": "Note update fail"}

    def delete_note(self, note_id: str) -> Dict[str, Any]:
        """Delete a note"""
        try:
            with self._lock:
                notes = self._load_notes()
                if note_id in notes:
                    del notes[note_id]
                    self._save_notes(notes)
                    return {"success": True, "message": "Note delete ho gaya"}
                return {"success": False, "message": "Note nahi mili"}
        except Exception as e:
            logger.error(f"Failed to delete note: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "message": "Note delete fail"}

    # ---- Reminders ----

    def add_reminder(self, title: str, message: str, trigger_time: datetime) -> Dict[str, Any]:
        """Add a reminder with trigger time"""
        try:
            with self._lock:
                reminders = self._load_reminders()
                reminder_id = f"reminder_{datetime.now().timestamp()}"
                reminders[reminder_id] = {
                    "id": reminder_id,
                    "title": title,
                    "message": message,
                    "trigger_time": trigger_time.isoformat(),
                    "created_at": datetime.now().isoformat(),
                    "active": True
                }
                self._save_reminders(reminders)
            logger.info(f"Reminder added: {title}", feature="personal_assistant")
            return {
                "success": True,
                "message": "Reminder set ho gaya.",
                "reminder_id": reminder_id
            }
        except Exception as e:
            logger.error(f"Failed to add reminder: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "message": "Reminder set karne me error aaya"}

    def get_reminders(self) -> Dict[str, Any]:
        """Get all active reminders"""
        try:
            with self._lock:
                reminders = self._load_reminders()
                active = {k: v for k, v in reminders.items() if v.get("active")}
                return {"success": True, "reminders": list(active.values())}
        except Exception as e:
            logger.error(f"Failed to get reminders: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "reminders": []}

    def dismiss_reminder(self, reminder_id: str) -> Dict[str, Any]:
        """Dismiss a reminder"""
        try:
            with self._lock:
                reminders = self._load_reminders()
                if reminder_id in reminders:
                    reminders[reminder_id]["active"] = False
                    self._save_reminders(reminders)
                    return {"success": True, "message": "Reminder dismiss ho gaya"}
                return {"success": False, "message": "Reminder nahi mili"}
        except Exception as e:
            logger.error(f"Failed to dismiss reminder: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "message": "Dismiss fail"}

    # ---- Calendar ----

    def add_calendar_event(self, title: str, description: str, start_time: datetime, 
                          end_time: datetime) -> Dict[str, Any]:
        """Add a calendar event"""
        try:
            with self._lock:
                calendar = self._load_calendar()
                event_id = f"event_{datetime.now().timestamp()}"
                calendar[event_id] = {
                    "id": event_id,
                    "title": title,
                    "description": description,
                    "start_time": start_time.isoformat(),
                    "end_time": end_time.isoformat(),
                    "created_at": datetime.now().isoformat()
                }
                self._save_calendar(calendar)
            logger.info(f"Calendar event added: {title}", feature="personal_assistant")
            return {
                "success": True,
                "message": "Calendar event add ho gaya.",
                "event_id": event_id
            }
        except Exception as e:
            logger.error(f"Failed to add calendar event: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "message": "Calendar event add fail"}

    def get_calendar_events(self, start_date: datetime = None, end_date: datetime = None) -> Dict[str, Any]:
        """Get calendar events within date range"""
        try:
            with self._lock:
                calendar = self._load_calendar()
                events = list(calendar.values())
                
                # Filter by date range if provided
                if start_date or end_date:
                    filtered = []
                    for event in events:
                        event_start = datetime.fromisoformat(event["start_time"])
                        event_end = datetime.fromisoformat(event["end_time"])
                        
                        start_ok = start_date is None or event_start >= start_date
                        end_ok = end_date is None or event_end <= end_date
                        
                        if start_ok and end_ok:
                            filtered.append(event)
                    
                    return {"success": True, "events": filtered}
                
                return {"success": True, "events": events}
        except Exception as e:
            logger.error(f"Failed to get calendar events: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "events": []}

    def delete_calendar_event(self, event_id: str) -> Dict[str, Any]:
        """Delete a calendar event"""
        try:
            with self._lock:
                calendar = self._load_calendar()
                if event_id in calendar:
                    del calendar[event_id]
                    self._save_calendar(calendar)
                    return {"success": True, "message": "Calendar event delete ho gaya"}
                return {"success": False, "message": "Event nahi mili"}
        except Exception as e:
            logger.error(f"Failed to delete calendar event: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "message": "Delete fail"}

    # ---- Alarms ----
    # Note: Android alarms require AlarmManager, which is not available from Python
    # This is a stub that would integrate with Android system

    def set_alarm(self, hour: int, minute: int, label: str = "Alarm") -> Dict[str, Any]:
        """Set an alarm (stub - requires Android integration)"""
        try:
            # On Android, would use AlarmManager
            # On desktop, just log and return
            logger.info(f"Alarm set: {hour}:{minute:02d} - {label}", feature="personal_assistant")
            return {
                "success": True,
                "message": f"Alarm {hour}:{minute:02d} set kiya gaya (Android integration needed for actual alarm).",
                "hour": hour,
                "minute": minute,
                "label": label
            }
        except Exception as e:
            logger.error(f"Failed to set alarm: {e}", feature="personal_assistant")
            return {"success": False, "error": str(e), "message": "Alarm set fail"}

    def get_status(self) -> Dict[str, Any]:
        """Get personal assistant status"""
        return {
            "notes_count": self._count_notes(),
            "reminders_count": self._count_reminders(),
            "calendar_events_count": len(self._load_calendar()),
            "alarm_enabled": False  # Would be True on Android with AlarmManager
        }

    def _count_notes(self) -> int:
        try:
            notes = self._load_notes()
            return len(notes)
        except:
            return 0

    def _count_reminders(self) -> int:
        try:
            reminders = self._load_reminders()
            return len([r for r in reminders.values() if r.get("active")])
        except:
            return 0

    def _load_notes(self) -> Dict[str, Any]:
        try:
            with open(self.notes_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def _save_notes(self, notes: Dict[str, Any]) -> None:
        try:
            with open(self.notes_file, "w", encoding="utf-8") as f:
                json.dump(notes, f, indent=2, ensure_ascii=False)
        except:
            pass

    def _load_reminders(self) -> Dict[str, Any]:
        try:
            with open(self.reminders_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def _save_reminders(self, reminders: Dict[str, Any]) -> None:
        try:
            with open(self.reminders_file, "w", encoding="utf-8") as f:
                json.dump(reminders, f, indent=2, ensure_ascii=False)
        except:
            pass

    def _load_calendar(self) -> Dict[str, Any]:
        try:
            with open(self.calendar_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def _save_calendar(self, calendar: Dict[str, Any]) -> None:
        try:
            with open(self.calendar_file, "w", encoding="utf-8") as f:
                json.dump(calendar, f, indent=2, ensure_ascii=False)
        except:
            pass


# Global personal assistant instance
personal_assistant = PersonalAssistant()
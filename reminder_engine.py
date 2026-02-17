import json
import os
from datetime import datetime
import threading
import time

REMINDER_FILE = "reminders.json"

class ReminderEngine:
    def __init__(self):
        self.reminders = self._load_reminders()
        self.lock = threading.Lock()

    def _load_reminders(self):
        if not os.path.exists(REMINDER_FILE):
            return []
        try:
            with open(REMINDER_FILE, 'r') as f:
                return json.load(f)
        except:
            return []

    def _save_reminders(self):
        with open(REMINDER_FILE, 'w') as f:
            json.dump(self.reminders, f)

    def add_reminder(self, task, trigger_time_iso):
        """
        trigger_time_iso: ISO format string of the time to trigger
        """
        with self.lock:
            self.reminders.append({
                "task": task,
                "time": trigger_time_iso,
                "triggered": False
            })
            self._save_reminders()

    def get_all_reminders(self):
        # Sort by time
        return sorted(self.reminders, key=lambda x: x['time'])

    def get_due_reminders(self):
        now = datetime.now().isoformat()
        due = []
        with self.lock:
            for rem in self.reminders:
                if not rem['triggered'] and rem['time'] <= now:
                    rem['triggered'] = True
                    due.append(rem)
            
            if due:
                self._save_reminders()
        return due

# Global instance
reminder_system = ReminderEngine()

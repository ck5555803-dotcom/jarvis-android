"""
Personal Assistant Screen
Alarms, reminders, notes, calendar
Part of feature: Personal Assistant (Feature 43)
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.metrics import dp
from datetime import datetime
from services.personal_assistant import personal_assistant
from utils.logger import logger


class PersonalAssistantScreen(Screen):
    """Personal assistant screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'personal_assistant'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Personal Assistant", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        # Notebook tab
        notebook_tab = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(5))
        notebook_tab_btn = Button(text="Notes", size_hint_x=0.25)
        notebook_tab_btn.bind(on_press=self.show_notes)
        notebook_tab.add_widget(notebook_tab_btn)

        reminder_tab_btn = Button(text="Reminders", size_hint_x=0.25)
        reminder_tab_btn.bind(on_press=self.show_reminders)
        notebook_tab.add_widget(reminder_tab_btn)

        calendar_tab_btn = Button(text="Calendar", size_hint_x=0.25)
        calendar_tab_btn.bind(on_press=self.show_calendar)
        notebook_tab.add_widget(calendar_tab_btn)

        alarm_tab_btn = Button(text="Alarms", size_hint_x=0.25)
        alarm_tab_btn.bind(on_press=self.show_alarms)
        notebook_tab.add_widget(alarm_tab_btn)
        layout.add_widget(notebook_tab)

        # Input area (will be dynamic based on tab)
        self.input_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(5))
        layout.add_widget(self.input_layout)

        # Output/result area
        self.result_label = Label(text="", size_hint_y=None, height=dp(80))
        layout.add_widget(self.result_label)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)
        self.show_notes()  # Default to notes view

    def show_notes(self, instance=None):
        """Show notes management"""
        self._clear_input()
        self.result_label.text = "Notes Management"

        # Note input
        self._add_note_input()

    def _add_note_input(self):
        """Add note input fields"""
        # Clear existing
        for widget in self.input_layout.children:
            self.input_layout.remove_widget(widget)

        self.title_input = TextInput(hint_text="Note title", size_hint_x=0.6)
        self.input_layout.add_widget(self.title_input)

        self.note_content = TextInput(hint_text="Note content", multiline=False, size_hint_x=0.6)
        self.input_layout.add_widget(self.note_content)

        add_btn = Button(text="Add Note", size_hint_x=0.2)
        add_btn.bind(on_press=self._add_note_action)
        self.input_layout.add_widget(add_btn)

    def _add_note_action(self, instance):
        try:
            title = self.title_input.text.strip()
            content = self.note_content.text.strip()
            if not title:
                self.result_label.text = "Please note title likhen."
                return
            result = personal_assistant.add_note(title, content)
            self.result_label.text = result["message"]
            if result["success"]:
                self.title_input.text = ""
                self.note_content.text = ""
        except Exception as e:
            logger.error(f"Failed to add note: {e}", feature="ui_personal_assistant")
            self.result_label.text = "Error aaya hai."

    def show_reminders(self, instance=None):
        """Show reminders management"""
        self._clear_input()
        self.result_label.text = "Reminders Management"

        # Load existing reminders
        try:
            reminders = personal_assistant.get_reminders()
            rem_list = reminders.get("reminders", [])
            
            if rem_list:
                text = "Active Reminders:\n"
                for r in rem_list[:5]:  # Show last 5
                    try:
                        trigger = r.get("trigger_time", "")
                        text += f"- {r.get('title', 'Unknown')}: {r.get('message', '')[:30]}...\n"
                    except:
                        pass
                    text += "\n"
            else:
                text = "Koi active reminder nahi hai."
            
            self.result_label.text = text
        except Exception as e:
            logger.error(f"Failed to get reminders: {e}", feature="ui_personal_assistant")
            self.result_label.text = "Error loading reminders"

        # Add reminder input
        self._add_reminder_input()

    def _add_reminder_input(self):
        """Add reminder input fields"""
        for widget in self.input_layout.children:
            self.input_layout.remove_widget(widget)

        # Time picker
        self.reminder_time = Spinner(
            text=f"Trigger time: {datetime.now().strftime('%H:%M')}",
            values=[f"{h:02d}:{m:02d}" for h in range(24) for m in range(0, 60, 15)],
            size_hint_x=0.4
        )
        self.input_layout.add_widget(self.reminder_time)

        self.reminder_title = TextInput(hint_text="Reminder title", size_hint_x=0.4)
        self.input_layout.add_widget(self.reminder_title)

        self.reminder_message = TextInput(hint_text="Reminder message", size_hint_x=0.4)
        self.input_layout.add_widget(self.reminder_message)

        add_btn = Button(text="Set Reminder", size_hint_x=0.2)
        add_btn.bind(on_press=self._set_reminder_action)
        self.input_layout.add_widget(add_btn)

    def _set_reminder_action(self, instance):
        try:
            title = self.reminder_title.text.strip()
            message = self.reminder_message.text.strip()
            trigger_str = self.reminder_time.text
            # Parse time
            try:
                trigger_hour, trigger_minute = map(int, trigger_str.split(":"))
                trigger_time = datetime.now().replace(hour=trigger_hour, minute=trigger_minute)
                # If time already passed, set for next day
                if trigger_time < datetime.now():
                    trigger_time = trigger_time + timedelta(days=1)
            except:
                trigger_time = datetime.now() + timedelta(minutes=10)

            result = personal_assistant.add_reminder(title, message, trigger_time)
            self.result_label.text = result["message"]
            if result["success"]:
                self.reminder_title.text = ""
                self.reminder_message.text = ""
                # Cycle through time options
                current_idx = self.reminder_time.text.split(":")[0]
                # Just stay on current
        except Exception as e:
            logger.error(f"Failed to set reminder: {e}", feature="ui_personal_assistant")
            self.result_label.text = "Error setting reminder"

    def show_calendar(self, instance=None):
        """Show calendar events"""
        self._clear_input()
        self.result_label.text = "Calendar Events"

        try:
            # Get events for next 7 days
            start_date = datetime.now()
            end_date = datetime.now() + timedelta(days=7)
            result = personal_assistant.get_calendar_events(start_date, end_date)
            events = result.get("events", [])

            if events:
                text = "Next 7 days events:\n"
                for e in events[:7]:
                    try:
                        start = e.get("start_time", "")
                        end = e.get("end_time", "")
                        text += f"- {e.get('title', 'Unknown')}: {start[:16]} - {end[:16]}\n"
                    except:
                        pass
                text += "\n"
            else:
                text = "Koi calendar event nahi hai (next 7 days)."
            
            self.result_label.text = text
        except Exception as e:
            logger.error(f"Failed to get calendar: {e}", feature="ui_personal_assistant")
            self.result_label.text = "Error loading calendar"

        # Add event input
        self._add_calendar_input()

    def _add_calendar_input(self):
        """Add calendar event input fields"""
        for widget in self.input_layout.children:
            self.input_layout.remove_widget(widget)

        self.cal_title = TextInput(hint_text="Event title", size_hint_x=0.5)
        self.input_layout.add_widget(self.cal_title)

        self.cal_desc = TextInput(hint="Description", multiline=False, size_hint_x=0.5)
        self.input_layout.add_widget(self.cal_desc)

        # Date/Time pickers
        self.cal_start = Spinner(
            text=f"Start: {datetime.now().strftime('%d %b %H:%M')}",
            values=self._get_date_values(),
            size_hint_x=0.25
        )
        self.input_layout.add_widget(self.cal_start)

        self.cal_end = Spinner(
            text=f"End: {datetime.now().strftime('%d %b %H:%M')}",
            values=self._get_date_values(),
            size_hint_x=0.25
        )
        self.input_layout.add_widget(self.cal_end)

        add_btn = Button(text="Add Event", size_hint_x=0.2)
        add_btn.bind(on_press=self._add_calendar_action)
        self.input_layout.add_widget(add_btn)

    def _get_date_values(self):
        """Get date/time spinner values"""
        now = datetime.now()
        values = []
        for i in range(7):
            d = now + timedelta(days=i)
            values.append(d.strftime("%d-%b"))
        return values

    def _add_calendar_action(self, instance):
        try:
            title = self.cal_title.text.strip()
            desc = self.cal_desc.text.strip()
            if not title:
                self.result_label.text = "Please event title likhen."
                return
            
            # Parse dates from spinners
            try:
                start_str = self.cal_start.text
                end_str = self.cal_end.text
                # Simple parsing
                start_date = datetime.now()
                end_date = datetime.now() + timedelta(days=1)
            except:
                start_date = datetime.now()
                end_date = datetime.now() + timedelta(hours=1)

            result = personal_assistant.add_calendar_event(title, desc, start_date, end_date)
            self.result_label.text = result["message"]
            if result["success"]:
                self.cal_title.text = ""
                self.cal_desc.text = ""
        except Exception as e:
            logger.error(f"Failed to add calendar event: {e}", feature="ui_personal_assistant")
            self.result_label.text = "Error adding event"

    def show_alarms(self, instance=None):
        """Show alarms management"""
        self._clear_input()
        self.result_label.text = "Alarms Management"

        try:
            # Check alarm status
            result = personal_assistant.get_status()
            text = f"Alarms status:\n"
            text += f"- Alarms enabled: {result.get('alarm_enabled', False)}\n"
            text += f"- Notes: {result.get('notes_count', 0)}\n"
            text += f"- Reminders: {result.get('reminders_count', 0)}\n"
            text += f"- Calendar events: {result.get('calendar_events_count', 0)}\n"
            
            self.result_label.text = text
        except Exception as e:
            logger.error(f"Failed to get alarm status: {e}", feature="ui_personal_assistant")
            self.result_label.text = "Error loading alarms"

        # Add alarm input
        self._add_alarm_input()

    def _add_alarm_input(self):
        """Add alarm input fields"""
        for widget in self.input_layout.children:
            self.input_layout.remove_widget(widget)

        self.alarm_hour = Spinner(
            text="Hour: 07",
            values=[f"{h:02d}" for h in range(24)],
            size_hint_x=0.3
        )
        self.input_layout.add_widget(self.alarm_hour)

        self.alarm_minute = Spinner(
            text="Min: 00",
            values=[f"{m:02d}" for m in range(0, 60, 15)],
            size_hint_x=0.3
        )
        self.input_layout.add_widget(self.alarm_minute)

        self.alarm_label = TextInput(hint_text="Alarm label", text="Morning alarm", size_hint_x=0.3)
        self.input_layout.add_widget(self.alarm_label)

        set_btn = Button(text="Set Alarm", size_hint_x=0.1)
        set_btn.bind(on_press=self._set_alarm_action)
        self.input_layout.add_widget(set_btn)

    def _set_alarm_action(self, instance):
        try:
            hour = int(self.alarm_hour.text.split(":")[0]) if ":" in self.alarm_hour.text else int(self.alarm_hour.text)
            minute = int(self.alarm_minute.text.split(":")[0]) if ":" in self.alarm_minute.text else int(self.alarm_minute.text)
            label = self.alarm_label.text.strip() or "Alarm"
            
            result = personal_assistant.set_alarm(hour, minute, label)
            self.result_label.text = result["message"]
        except Exception as e:
            logger.error(f"Failed to set alarm: {e}", feature="ui_personal_assistant")
            self.result_label.text = "Error setting alarm"

    def _clear_input(self):
        """Clear input layout children"""
        for widget in list(self.input_layout.children):
            self.input_layout.remove_widget(widget)

    def go_back(self, instance):
        self.manager.current = 'main'
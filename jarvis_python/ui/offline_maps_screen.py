"""
Offline Maps Download Screen
India states list with checkboxes, download with size estimate, downloaded maps list with navigation buttons.
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.gridlayout import GridLayout
from kivy.uix.checkbox import CheckBox
from kivy.uix.progressbar import ProgressBar
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window

from services.offline_maps import offline_maps_manager, INDIAN_STATES
from utils.logger import logger
from config.data_limits import data_limit_manager


class OfflineMapsScreen(Screen):
    """Offline Map Download and Management Screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'offline_maps'
        self.selected_states = set()
        self.is_downloading = False
        self._build_ui()

    def _build_ui(self):
        """Build the offline maps screen UI"""
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        # Header
        header_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))
        title = Label(text="Offline Maps (India)", font_size='24sp', size_hint_x=0.8, halign='left', valign='middle')
        title.bind(width=lambda *x: title.setter('text_size')(title, (title.width, None)))
        header_layout.add_widget(title)

        close_btn = Button(text="Close", size_hint_x=0.2)
        close_btn.bind(on_press=self.go_back)
        header_layout.add_widget(close_btn)
        layout.add_widget(header_layout)

        # Data limit indicator
        self.data_info_label = Label(
            text="Loading data info...",
            size_hint_y=None,
            height=dp(30),
            color=(0.8, 0.8, 0.2, 1)
        )
        layout.add_widget(self.data_info_label)

        # Tab-like buttons for Download / Downloaded
        tab_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(45))
        self.tab_download_btn = Button(text="Download Maps", background_color=(0.3, 0.5, 0.3, 1))
        self.tab_download_btn.bind(on_press=lambda x: self.switch_tab('download'))
        tab_layout.add_widget(self.tab_download_btn)

        self.tab_downloaded_btn = Button(text="Downloaded Maps", background_color=(0.2, 0.2, 0.3, 1))
        self.tab_downloaded_btn.bind(on_press=lambda x: self.switch_tab('downloaded'))
        tab_layout.add_widget(self.tab_downloaded_btn)
        layout.add_widget(tab_layout)

        # Content area (switches between download and downloaded views)
        self.content_area = BoxLayout(orientation='vertical', size_hint=(1, 1))
        layout.add_widget(self.content_area)

        self.add_widget(layout)

        # Start with download tab
        self.current_tab = 'download'
        Clock.schedule_once(lambda dt: self.refresh_ui(), 0.5)

    def refresh_ui(self):
        """Refresh the current tab view"""
        self.update_data_info()
        if self.current_tab == 'download':
            self.show_download_tab()
        else:
            self.show_downloaded_tab()

    def update_data_info(self):
        """Update data limit info label"""
        try:
            limit_status = data_limit_manager.get_limit_status("jarvis")
            maps_status = offline_maps_manager.get_status()
            self.data_info_label.text = (
                f"Data: {limit_status['used_mb']}MB / {limit_status['limit_mb']}MB "
                f"({limit_status['percentage']}%) | "
                f"Downloaded: {maps_status['total_downloaded_mb']}MB ({maps_status['downloaded_count']} states)"
            )
        except Exception as e:
            self.data_info_label.text = "Data info unavailable"

    def switch_tab(self, tab: str):
        """Switch between download and downloaded tabs"""
        self.current_tab = tab
        if tab == 'download':
            self.tab_download_btn.background_color = (0.3, 0.5, 0.3, 1)
            self.tab_downloaded_btn.background_color = (0.2, 0.2, 0.3, 1)
        else:
            self.tab_download_btn.background_color = (0.2, 0.2, 0.3, 1)
            self.tab_downloaded_btn.background_color = (0.3, 0.5, 0.3, 1)
        self.refresh_ui()

    def show_download_tab(self):
        """Show the download maps tab with state checkboxes"""
        self.content_area.clear_widgets()

        # Info label
        info = Label(
            text="Select states to download for offline navigation. Multi-select supported.",
            size_hint_y=None,
            height=dp(40),
            color=(0.7, 0.7, 0.7, 1),
            halign='left'
        )
        info.bind(width=lambda *x: info.setter('text_size')(info, (info.width, None)))
        self.content_area.add_widget(info)

        # Select/Deselect All
        select_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(10))
        select_all_btn = Button(text="Select All", size_hint_x=0.3)
        select_all_btn.bind(on_press=self.select_all_states)
        select_layout.add_widget(select_all_btn)

        deselect_all_btn = Button(text="Deselect All", size_hint_x=0.3)
        deselect_all_btn.bind(on_press=self.deselect_all_states)
        select_layout.add_widget(deselect_all_btn)

        # Estimated size
        self.estimate_label = Label(text="Estimated: 0 MB", size_hint_x=0.4, color=(0.2, 1, 0.2, 1))
        select_layout.add_widget(self.estimate_label)
        self.content_area.add_widget(select_layout)

        # States list with checkboxes
        scroll = ScrollView(size_hint=(1, 1))
        self.states_grid = GridLayout(cols=1, size_hint_y=None, spacing=dp(2))
        self.states_grid.bind(minimum_height=self.states_grid.setter('height'))
        scroll.add_widget(self.states_grid)
        self.content_area.add_widget(scroll)

        # Download button
        self.download_btn = Button(text="Download Selected", size_hint_y=None, height=dp(50), background_color=(0.2, 0.6, 0.2, 1))
        self.download_btn.bind(on_press=self.start_download)
        self.content_area.add_widget(self.download_btn)

        # Progress bar
        self.progress_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(20))
        self.content_area.add_widget(self.progress_bar)

        self.progress_label = Label(text="", size_hint_y=None, height=dp(30))
        self.content_area.add_widget(self.progress_label)

        # Populate states
        self.populate_states_list()

    def populate_states_list(self):
        """Populate the states list with checkboxes"""
        self.states_grid.clear_widgets()
        self.checkboxes = {}

        states = offline_maps_manager.get_all_states()

        for state in states:
            row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(45), spacing=dp(10))

            # Checkbox
            cb = CheckBox(active=state["downloaded"], size_hint_x=0.1)
            if state["downloaded"]:
                cb.disabled = True
            cb.bind(active=lambda cb, val, s=state["name"]: self.on_state_checkbox(s, val))
            self.checkboxes[state["name"]] = cb
            row.add_widget(cb)

            # State name
            name_label = Label(
                text=state["name"],
                size_hint_x=0.5,
                halign='left',
                valign='middle'
            )
            name_label.bind(width=lambda *x: name_label.setter('text_size')(name_label, (name_label.width, None)))
            row.add_widget(name_label)

            # Size
            size_text = f"{state['estimated_size_mb']} MB" if not state["downloaded"] else f"{state['actual_size_mb']} MB ✓"
            size_label = Label(
                text=size_text,
                size_hint_x=0.3,
                halign='right',
                valign='middle',
                color=(0.2, 1, 0.2, 1) if state["downloaded"] else (1, 1, 1, 1)
            )
            size_label.bind(width=lambda *x: size_label.setter('text_size')(size_label, (size_label.width, None)))
            row.add_widget(size_label)

            # Status
            status_text = "Downloaded" if state["downloaded"] else "Not downloaded"
            status_label = Label(
                text=status_text,
                size_hint_x=0.2,
                halign='right',
                valign='middle',
                color=(0.2, 1, 0.2, 1) if state["downloaded"] else (0.7, 0.7, 0.7, 1),
                font_size='10sp'
            )
            status_label.bind(width=lambda *x: status_label.setter('text_size')(status_label, (status_label.width, None)))
            row.add_widget(status_label)

            self.states_grid.add_widget(row)

        self.update_estimate()

    def on_state_checkbox(self, state_name: str, active: bool):
        """Handle state checkbox change"""
        if active:
            self.selected_states.add(state_name)
        else:
            self.selected_states.discard(state_name)
        self.update_estimate()

    def select_all_states(self, instance):
        """Select all non-downloaded states"""
        states = offline_maps_manager.get_all_states()
        for state in states:
            if not state["downloaded"]:
                self.selected_states.add(state["name"])
                if state["name"] in self.checkboxes:
                    self.checkboxes[state["name"]].active = True
        self.update_estimate()

    def deselect_all_states(self, instance):
        """Deselect all states"""
        self.selected_states.clear()
        for cb in self.checkboxes.values():
            cb.active = False
        self.update_estimate()

    def update_estimate(self):
        """Update estimated download size"""
        estimate = offline_maps_manager.estimate_download_size(list(self.selected_states))
        self.estimate_label.text = f"Estimated: {estimate} MB"

    def start_download(self, instance):
        """Start downloading selected states"""
        if not self.selected_states:
            self._show_popup("Error", "No states selected")
            return

        if self.is_downloading:
            self._show_popup("Error", "Download already in progress")
            return

        self.is_downloading = True
        self.download_btn.disabled = True
        self.download_btn.text = "Downloading..."
        self.progress_bar.value = 0
        self.progress_label.text = "Starting download..."

        def progress_callback(data):
            # Schedule UI update on main thread
            Clock.schedule_once(lambda dt: self._update_progress(data), 0)

        success = offline_maps_manager.start_download(list(self.selected_states), progress_callback)

        if not success:
            self.is_downloading = False
            self.download_btn.disabled = False
            self.download_btn.text = "Download Selected"
            self.progress_label.text = "Download failed - check data limit"

    def _update_progress(self, data: dict):
        """Update progress UI from callback"""
        status = data.get("status", "")

        if status == "downloading":
            self.progress_bar.value = data.get("progress", 0)
            self.progress_label.text = (
                f"{data.get('state', '')}: {data.get('tiles_downloaded', 0)} tiles, "
                f"{data.get('mb_downloaded', 0)} MB"
            )
        elif status == "state_complete":
            completed = data.get("completed", 0)
            total = data.get("total", 0)
            self.progress_label.text = f"Completed {completed}/{total} states"
        elif status == "complete":
            self.is_downloading = False
            self.download_btn.disabled = False
            self.download_btn.text = "Download Selected"
            self.progress_bar.value = 100
            self.progress_label.text = data.get("message", "Download complete")
            self.selected_states.clear()
            # Refresh to show downloaded states
            self.refresh_ui()
        elif status == "error":
            self.is_downloading = False
            self.download_btn.disabled = False
            self.download_btn.text = "Download Selected"
            self.progress_label.text = f"Error: {data.get('message', 'Unknown error')}"

    def show_downloaded_tab(self):
        """Show the downloaded maps list with navigation buttons"""
        self.content_area.clear_widgets()

        # Info
        info = Label(
            text="Downloaded maps. Tap 'Voice Nav' or 'Chat Nav' to start navigation.",
            size_hint_y=None,
            height=dp(40),
            color=(0.7, 0.7, 0.7, 1),
            halign='left'
        )
        info.bind(width=lambda *x: info.setter('text_size')(info, (info.width, None)))
        self.content_area.add_widget(info)

        # Downloaded states list
        scroll = ScrollView(size_hint=(1, 1))
        self.downloaded_grid = GridLayout(cols=1, size_hint_y=None, spacing=dp(5))
        self.downloaded_grid.bind(minimum_height=self.downloaded_grid.setter('height'))
        scroll.add_widget(self.downloaded_grid)
        self.content_area.add_widget(scroll)

        self.populate_downloaded_list()

    def populate_downloaded_list(self):
        """Populate downloaded states list"""
        self.downloaded_grid.clear_widgets()

        downloaded = offline_maps_manager.get_downloaded_states()

        if not downloaded:
            empty = Label(
                text="No maps downloaded yet.\nGo to 'Download Maps' tab to download states.",
                halign='center',
                valign='middle',
                color=(0.6, 0.6, 0.6, 1)
            )
            self.downloaded_grid.add_widget(empty)
            return

        for state in downloaded:
            # State card
            card = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(100), padding=dp(10), spacing=dp(5))

            # State info
            info_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(35))

            name_label = Label(
                text=f"[b]{state['name']}[/b]",
                markup=True,
                size_hint_x=0.5,
                halign='left'
            )
            name_label.bind(width=lambda *x: name_label.setter('text_size')(name_label, (name_label.width, None)))
            info_row.add_widget(name_label)

            size_label = Label(
                text=f"Size: {state['size_mb']} MB",
                size_hint_x=0.3,
                halign='right'
            )
            size_label.bind(width=lambda *x: size_label.setter('text_size')(size_label, (size_label.width, None)))
            info_row.add_widget(size_label)

            date_label = Label(
                text=state['downloaded_at'][:10] if state['downloaded_at'] else "",
                size_hint_x=0.2,
                halign='right',
                font_size='10sp',
                color=(0.7, 0.7, 0.7, 1)
            )
            info_row.add_widget(date_label)

            card.add_widget(info_row)

            # Navigation buttons row
            nav_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(45), spacing=dp(10))

            voice_nav_btn = Button(text="🎤 Voice Mode Navigation", background_color=(0.2, 0.5, 0.8, 1))
            voice_nav_btn.bind(on_press=lambda btn, s=state['name']: self.start_navigation(s, 'voice'))
            nav_row.add_widget(voice_nav_btn)

            chat_nav_btn = Button(text="💬 Chat Mode Navigation", background_color=(0.2, 0.7, 0.4, 1))
            chat_nav_btn.bind(on_press=lambda btn, s=state['name']: self.start_navigation(s, 'chat'))
            nav_row.add_widget(chat_nav_btn)

            card.add_widget(nav_row)

            # Delete button
            delete_btn = Button(text="Delete", size_hint_y=None, height=dp(35), background_color=(0.8, 0.2, 0.2, 1))
            delete_btn.bind(on_press=lambda btn, s=state['name']: self.confirm_delete(s))
            card.add_widget(delete_btn)

            self.downloaded_grid.add_widget(card)

    def start_navigation(self, state_name: str, mode: str):
        """Start navigation for a downloaded state"""
        try:
            if mode == 'voice':
                response = f"Sir, voice navigation started for {state_name}. Main awaaz se rasta bataunga."
            else:
                response = f"Sir, chat navigation started for {state_name}. Main chat me rasta bataunga."

            # Here you would integrate with maps.py navigation
            # For now, show confirmation
            self._show_popup(f"Navigation Started ({mode})", response)

            # Also speak if in voice mode
            if mode == 'voice':
                from core.text_to_speech import tts
                tts.speak(response)

        except Exception as e:
            logger.error(f"Failed to start navigation: {e}", feature="ui_offline_maps")
            self._show_popup("Error", f"Navigation failed: {e}")

    def confirm_delete(self, state_name: str):
        """Confirm deletion of downloaded state"""
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text=f"Delete {state_name} offline map?", size_hint_y=None, height=dp(40)))

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(10))
        yes_btn = Button(text="Yes, Delete")
        no_btn = Button(text="Cancel")
        btn_layout.add_widget(yes_btn)
        btn_layout.add_widget(no_btn)
        content.add_widget(btn_layout)

        popup = Popup(title="Confirm Delete", content=content, size_hint=(0.8, 0.3))

        def on_yes(btn):
            if offline_maps_manager.delete_state(state_name):
                self._show_popup("Deleted", f"{state_name} map deleted")
                self.refresh_ui()
            else:
                self._show_popup("Error", "Failed to delete map")
            popup.dismiss()

        yes_btn.bind(on_press=on_yes)
        no_btn.bind(on_press=popup.dismiss)

        popup.open()

    def _show_popup(self, title: str, message: str):
        """Show a simple popup"""
        popup = Popup(title=title, content=Label(text=message), size_hint=(0.8, 0.3))
        popup.open()

    def go_back(self, instance):
        """Go back to main screen"""
        self.manager.current = 'main'

    def on_leave(self):
        """Called when leaving screen"""
        if self.is_downloading:
            offline_maps_manager.stop_download()
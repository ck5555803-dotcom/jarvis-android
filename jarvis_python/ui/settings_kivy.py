"""
Kivy Settings Screen
Settings display screen for Jarvis Android UI with interactive controls.
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.slider import Slider
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.switch import Switch
from kivy.uix.gridlayout import GridLayout
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window

from ui.settings_screen import SettingsScreen as SettingsLogic
from utils.logger import logger


class SettingsKivyScreen(Screen):
    """Settings screen with interactive controls"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'settings'
        self.settings_logic = SettingsLogic()
        self._widgets = {}
        self._build_ui()

    def _build_ui(self):
        """Build the settings screen UI"""
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="Settings", font_size='24sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        self.settings_scroll = ScrollView(size_hint=(1, 1))
        self.settings_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(10))
        self.settings_container.bind(minimum_height=self.settings_container.setter('height'))
        self.settings_scroll.add_widget(self.settings_container)
        layout.add_widget(self.settings_scroll)

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))

        save_btn = Button(text="Save All")
        save_btn.bind(on_press=self.save_settings)
        btn_layout.add_widget(save_btn)

        back_btn = Button(text="Back")
        back_btn.bind(on_press=self.go_back)
        btn_layout.add_widget(back_btn)

        layout.add_widget(btn_layout)
        self.add_widget(layout)

        Clock.schedule_once(lambda dt: self.load_settings(), 0.5)

    def load_settings(self):
        """Load and display settings with interactive widgets"""
        try:
            self.settings_container.clear_widgets()
            self._widgets = {}

            settings_data = self.settings_logic.get_current_settings()
            categories = self.settings_logic.get_settings_categories()

            for cat_key, cat_data in categories.items():
                if cat_key == 'permissions':
                    continue  # Handled separately

                # Category header
                cat_label = Label(
                    text=f"[b]{cat_data['title']}[/b]",
                    font_size='18sp',
                    size_hint_y=None,
                    height=dp(40),
                    markup=True,
                    halign='left',
                    valign='middle'
                )
                cat_label.bind(width=lambda *x: cat_label.setter('text_size')(cat_label, (cat_label.width, None)))
                self.settings_container.add_widget(cat_label)

                # Category description
                desc_label = Label(
                    text=cat_data['description'],
                    font_size='12sp',
                    size_hint_y=None,
                    height=dp(30),
                    color=(0.7, 0.7, 0.7, 1),
                    halign='left'
                )
                desc_label.bind(width=lambda *x: desc_label.setter('text_size')(desc_label, (desc_label.width, None)))
                self.settings_container.add_widget(desc_label)

                # Options
                for opt in cat_data.get('options', []):
                    self._add_option_widget(cat_key, opt, settings_data)

                # Separator
                sep = Label(text="", size_hint_y=None, height=dp(10))
                self.settings_container.add_widget(sep)

            # Permissions section
            self._add_permissions_section(settings_data)

            # Guide access section
            self._add_guide_section(settings_data)

        except Exception as e:
            logger.error(f"Failed to load settings: {e}", feature="ui_settings_kivy")
            error_label = Label(text="Error loading settings", size_hint_y=None, height=dp(40))
            self.settings_container.add_widget(error_label)

    def _add_option_widget(self, cat_key: str, opt: dict, settings_data: dict):
        """Add interactive widget for a setting option"""
        key = opt['key']
        label = opt['label']
        opt_type = opt['type']
        default = opt.get('default', '')

        # Get current value
        current_value = None
        for section in ['general', 'data', 'audio', 'features']:
            if key in settings_data.get(section, {}):
                current_value = settings_data[section][key]
                break

        if current_value is None:
            current_value = default

        # Create row
        row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50), spacing=dp(10))

        # Label
        opt_label = Label(
            text=label,
            size_hint_x=0.5,
            halign='left',
            valign='middle',
            text_size=(Window.width * 0.45, None)
        )
        opt_label.bind(width=lambda *x: opt_label.setter('text_size')(opt_label, (opt_label.width, None)))
        row.add_widget(opt_label)

        # Widget based on type
        widget = None

        if opt_type == 'toggle':
            widget = Switch(active=bool(current_value), size_hint_x=0.3)
            widget.bind(active=lambda w, v, k=key: self._on_setting_change(k, v))

        elif opt_type == 'select':
            widget = Spinner(
                text=str(current_value),
                values=[str(v) for v in opt.get('options', [])],
                size_hint_x=0.4
            )
            widget.bind(text=lambda w, v, k=key: self._on_setting_change(k, v))

        elif opt_type == 'slider':
            widget = Slider(
                min=opt.get('min', 0),
                max=opt.get('max', 1),
                value=float(current_value),
                size_hint_x=0.4
            )
            widget.bind(value=lambda w, v, k=key: self._on_setting_change(k, v))

        elif opt_type == 'number':
            widget = TextInput(
                text=str(current_value),
                multiline=False,
                input_filter='int',
                size_hint_x=0.3
            )
            widget.bind(text=lambda w, v, k=key: self._on_setting_change(k, int(v) if v else 0))

        elif opt_type == 'text':
            widget = TextInput(
                text=str(current_value),
                multiline=False,
                size_hint_x=0.4
            )
            widget.bind(text=lambda w, v, k=key: self._on_setting_change(k, v))

        elif opt_type == 'password':
            widget = TextInput(
                text='',
                multiline=False,
                password=True,
                hint_text='Enter code word',
                size_hint_x=0.4
            )
            widget.bind(text=lambda w, v, k=key: self._on_setting_change(k, v))

        elif opt_type == 'button':
            widget = Button(text=label, size_hint_x=0.4)
            if opt.get('action') == 'open_guide':
                widget.bind(on_press=self._open_guide_popup)

        if widget:
            self._widgets[key] = widget
            row.add_widget(widget)

        self.settings_container.add_widget(row)

    def _add_permissions_section(self, settings_data: dict):
        """Add permissions section with request buttons"""
        cat_label = Label(
            text="[b]Permissions[/b]",
            font_size='18sp',
            size_hint_y=None,
            height=dp(40),
            markup=True,
            halign='left'
        )
        cat_label.bind(width=lambda *x: cat_label.setter('text_size')(cat_label, (cat_label.width, None)))
        self.settings_container.add_widget(cat_label)

        perms = settings_data.get('permissions', [])
        for perm in perms:
            row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(45), spacing=dp(10))

            status = "✅" if perm.get('granted', False) else "❌"
            perm_label = Label(
                text=f"{status} {perm.get('display_name', perm.get('name', ''))}",
                size_hint_x=0.6,
                halign='left',
                valign='middle'
            )
            perm_label.bind(width=lambda *x: perm_label.setter('text_size')(perm_label, (perm_label.width, None)))
            row.add_widget(perm_label)

            if not perm.get('granted', False):
                req_btn = Button(text="Request", size_hint_x=0.3)
                req_btn.bind(on_press=lambda btn, p=perm['name']: self._request_permission(p))
                row.add_widget(req_btn)
            else:
                row.add_widget(Label(text="Granted", size_hint_x=0.3, color=(0, 1, 0, 1)))

            self.settings_container.add_widget(row)

    def _add_guide_section(self, settings_data: dict):
        """Add guide access section"""
        cat_label = Label(
            text="[b]Guide Access[/b]",
            font_size='18sp',
            size_hint_y=None,
            height=dp(40),
            markup=True,
            halign='left'
        )
        cat_label.bind(width=lambda *x: cat_label.setter('text_size')(cat_label, (cat_label.width, None)))
        self.settings_container.add_widget(cat_label)

        guide = settings_data.get('guide', {})
        status_text = "Code Word: Set" if guide.get('code_word_set') else "Code Word: Not Set"
        status_label = Label(
            text=status_text,
            size_hint_y=None,
            height=dp(30),
            halign='left'
        )
        self.settings_container.add_widget(status_label)

        if not guide.get('code_word_set'):
            btn = Button(text="Set Code Word", size_hint_y=None, height=dp(45))
            btn.bind(on_press=self._set_code_word_popup)
            self.settings_container.add_widget(btn)
        else:
            btn = Button(text="Access Guide", size_hint_y=None, height=dp(45))
            btn.bind(on_press=self._open_guide_popup)
            self.settings_container.add_widget(btn)

    def _on_setting_change(self, key: str, value):
        """Handle setting change"""
        self.settings_logic.update_setting(key, value)
        logger.info(f"Setting changed: {key} = {value}", feature="ui_settings_kivy")

    def _request_permission(self, permission: str):
        """Request Android permission"""
        from utils.permissions import permission_handler
        from ui.kivy_app import JarvisApp

        if permission_handler.request_permission(permission):
            self.load_settings()  # Refresh
            popup = Popup(title="Success", content=Label(text=f"Permission granted: {permission}"), size_hint=(0.8, 0.3))
        else:
            popup = Popup(title="Error", content=Label(text=f"Failed to request: {permission}"), size_hint=(0.8, 0.3))
        popup.open()

    def _set_code_word_popup(self, instance):
        """Popup to set guide code word"""
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text="Set Guide Code Word (one-time only)", size_hint_y=None, height=dp(30)))

        input_field = TextInput(multiline=False, password=True, hint_text="Enter code word", size_hint_y=None, height=dp(40))
        content.add_widget(input_field)

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(10))
        ok_btn = Button(text="Set")
        cancel_btn = Button(text="Cancel")
        btn_layout.add_widget(ok_btn)
        btn_layout.add_widget(cancel_btn)
        content.add_widget(btn_layout)

        popup = Popup(title="Set Code Word", content=content, size_hint=(0.9, 0.5))

        def on_ok(btn):
            code_word = input_field.text.strip()
            if code_word:
                if self.settings_logic.set_guide_code_word(code_word):
                    popup.dismiss()
                    self.load_settings()
                    success_popup = Popup(title="Success", content=Label(text="Code word set successfully!"), size_hint=(0.8, 0.3))
                    success_popup.open()
                else:
                    error_popup = Popup(title="Error", content=Label(text="Failed to set code word"), size_hint=(0.8, 0.3))
                    error_popup.open()
            else:
                error_popup = Popup(title="Error", content=Label(text="Code word cannot be empty"), size_hint=(0.8, 0.3))
                error_popup.open()

        ok_btn.bind(on_press=on_ok)
        cancel_btn.bind(on_press=popup.dismiss)

        popup.open()

    def _open_guide_popup(self, instance):
        """Popup to access guide with code word"""
        from utils.permissions import permission_handler

        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text="Enter Code Word to Access Guide", size_hint_y=None, height=dp(30)))

        input_field = TextInput(multiline=False, password=True, hint_text="Code word", size_hint_y=None, height=dp(40))
        content.add_widget(input_field)

        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(10))
        ok_btn = Button(text="Access")
        cancel_btn = Button(text="Cancel")
        btn_layout.add_widget(ok_btn)
        btn_layout.add_widget(cancel_btn)
        content.add_widget(btn_layout)

        popup = Popup(title="Guide Access", content=content, size_hint=(0.9, 0.5))

        def on_ok(btn):
            code_word = input_field.text.strip()
            if permission_handler.verify_guide_code_word(code_word):
                popup.dismiss()
                success_popup = Popup(title="Access Granted", content=Label(text="Guide access granted!"), size_hint=(0.8, 0.3))
                success_popup.open()
                # Here you would navigate to guide viewer
            else:
                error_popup = Popup(title="Error", content=Label(text="Incorrect code word"), size_hint=(0.8, 0.3))
                error_popup.open()

        ok_btn.bind(on_press=on_ok)
        cancel_btn.bind(on_press=popup.dismiss)

        popup.open()

    def save_settings(self, instance):
        """Save all settings"""
        popup = Popup(title="Settings", content=Label(text="Settings saved successfully!"), size_hint=(0.8, 0.3))
        popup.open()

    def go_back(self, instance):
        """Go back to main screen"""
        self.manager.current = 'main'
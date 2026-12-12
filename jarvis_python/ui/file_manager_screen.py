"""
File Manager Screen
Copy, cut, paste, and file operations
Part of feature: Phone Bridge (Feature 42)
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.metrics import dp
from services.file_manager_service import file_manager
from utils.logger import logger


class FileManagerScreen(Screen):
    """File management screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'file_manager'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))

        title = Label(text="File Manager", font_size='22sp', size_hint_y=None, height=dp(50))
        layout.add_widget(title)

        # Operation selector
        ops_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(45), spacing=dp(5))
        
        copy_btn = Button(text="Copy", size_hint_x=0.2)
        copy_btn.bind(on_press=self._mode_copy)
        ops_layout.add_widget(copy_btn)

        move_btn = Button(text="Move", size_hint_x=0.2)
        move_btn.bind(on_press=self._mode_move)
        ops_layout.add_widget(move_btn)

        delete_btn = Button(text="Delete", size_hint_x=0.2)
        delete_btn.bind(on_press=self._mode_delete)
        ops_layout.add_widget(delete_btn)

        paste_btn = Button(text="Paste", size_hint_x=0.2)
        paste_btn.bind(on_press=self._mode_paste)
        ops_layout.add_widget(paste_btn)

        layout.add_widget(ops_layout)

        # Path inputs
        path_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(45), spacing=dp(5))
        self.src_path = TextInput(hint_text="Source path", size_hint_x=0.7)
        path_layout.add_widget(self.src_path)
        self.dst_path = TextInput(hint_text="Destination path", size_hint_x=0.3)
        path_layout.add_widget(self.dst_path)
        layout.add_widget(path_layout)

        # Action button
        self.action_btn = Button(text="Execute", size_hint_y=None, height=dp(50), background_color=(0.2, 0.6, 0.2, 1))
        self.action_btn.bind(on_press=self._execute_operation)
        layout.add_widget(self.action_btn)

        # Result display
        self.result_label = Label(text="", size_hint_y=None, height=dp(80))
        layout.add_widget(self.result_label)

        back_btn = Button(text="Back", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)

        self.add_widget(layout)
        self._mode_copy()  # Default to copy mode

    def _mode_copy(self, instance=None):
        """Set to copy mode"""
        self._set_operation("copy")
        self.result_label.text = "Copy mode: Source -> Destination"

    def _mode_move(self, instance=None):
        """Set to move mode"""
        self._set_operation("move")
        self.result_label.text = "Move mode: Source -> Destination"

    def _mode_delete(self, instance=None):
        """Set to delete mode"""
        self._set_operation("delete")
        self.result_label.text = "Delete mode: Select file to delete"

    def _mode_paste(self, instance=None):
        """Set to paste mode"""
        self._set_operation("paste")
        self.result_label.text = "Paste mode: Paste at destination"

    def _set_operation(self, mode):
        """Set the operation mode and update UI"""
        self._clear_operation_ui()
        
        self.current_mode = mode
        
        # Update button colors
        for child in self.ids.get('op_buttons', []):
            pass  # Would need ID tracking
        
        # Simple approach: just update result label
        mode_names = {"copy": "Copy", "move": "Move", "delete": "Delete", "paste": "Paste"}
        self.result_label.text = f"{mode_names[mode]} mode ready"

    def _clear_operation_ui(self):
        """Clear operation-specific UI elements"""
        pass  # Simplified

    def _execute_operation(self, instance):
        try:
            src = self.src_path.text.strip()
            dst = self.dst_path.text.strip()
            
            if not src:
                self.result_label.text = "Please source path likhen."
                return
            
            if self.current_mode == "paste" and not dst:
                self.result_label.text = "Please destination path likhen."
                return
            
            if self.current_mode == "delete":
                result = file_manager.delete_file(src)
            elif self.current_mode == "copy":
                result = file_manager.copy_file(src, dst)
            elif self.current_mode == "move":
                result = file_manager.move_file(src, dst)
            else:
                result = {"success": False, "message": "Unknown mode"}
            
            self.result_label.text = result.get("message", "Operation complete")
            if not result.get("success"):
                self.result_label.text = f"Error: {result.get('error', 'Unknown error')}"
                
        except Exception as e:
            logger.error(f"File operation failed: {e}", feature="ui_file_manager")
            self.result_label.text = "Error aaya hai."

    def go_back(self, instance):
        self.manager.current = 'main'
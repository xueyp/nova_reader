"""
Editor manager - read/edit toggle, clipboard, undo/redo, auto-save, find-replace.
"""
import time
import re
import threading
from typing import List, Optional, Tuple, Callable


class EditorState:
    READING = "reading"
    EDITING = "editing"


class EditAction:
    def __init__(self, action_type: str, position: int, old_text: str, new_text: str):
        self.action_type = action_type
        self.position = position
        self.old_text = old_text
        self.new_text = new_text


class EditorManager:
    def __init__(self, max_history: int = 100):
        self._content = ""
        self._mode = EditorState.READING
        self._dirty = False
        self._undo_stack = []
        self._redo_stack = []
        self._max_history = max_history

        self._auto_save_enabled = True
        self._auto_save_interval = 60
        self._auto_save_timer = None
        self._auto_save_callback = None
        self._auto_save_last = 0.0

        self._clipboard = ""
        self._selection_start = 0
        self._selection_end = 0
        self._file_path = ""

    @property
    def mode(self):
        return self._mode

    @property
    def is_dirty(self):
        return self._dirty

    def get_content(self):
        return self._content

    def set_content(self, content):
        self._content = content
        self._dirty = False
        self._undo_stack.clear()
        self._redo_stack.clear()

    def set_file_path(self, path):
        self._file_path = path

    def toggle_mode(self):
        if self._mode == EditorState.READING:
            self._mode = EditorState.EDITING
        else:
            if self._dirty and self._auto_save_callback:
                self._auto_save_callback()
            self._mode = EditorState.READING
        return self._mode

    def _record(self, action_type, position, old_text, new_text):
        action = EditAction(action_type, position, old_text, new_text)
        self._undo_stack.append(action)
        self._redo_stack.clear()
        if len(self._undo_stack) > self._max_history:
            self._undo_stack.pop(0)

    def undo(self):
        if not self._undo_stack:
            return False
        action = self._undo_stack.pop()
        self._redo_stack.append(action)

        if action.action_type == "insert":
            self._content = (self._content[:action.position] +
                           self._content[action.position + len(action.new_text):])
        elif action.action_type == "delete":
            self._content = (self._content[:action.position] + action.old_text +
                           self._content[action.position:])
        elif action.action_type == "replace":
            self._content = (self._content[:action.position] + action.old_text +
                           self._content[action.position + len(action.new_text):])
        self._dirty = True
        return True

    def redo(self):
        if not self._redo_stack:
            return False
        action = self._redo_stack.pop()
        self._undo_stack.append(action)

        if action.action_type == "delete":
            self._content = (self._content[:action.position] +
                           self._content[action.position + len(action.old_text):])
        elif action.action_type == "insert":
            self._content = (self._content[:action.position] + action.new_text +
                           self._content[action.position:])
        elif action.action_type == "replace":
            self._content = (self._content[:action.position] + action.new_text +
                           self._content[action.position + len(action.old_text):])
        self._dirty = True
        return True

    def insert_text(self, position, text):
        self._content = self._content[:position] + text + self._content[position:]
        self._record("insert", position, "", text)
        self._dirty = True

    def delete_text(self, position, length):
        old = self._content[position:position + length]
        self._content = self._content[:position] + self._content[position + length:]
        self._record("delete", position, old, "")
        self._dirty = True

    def replace_text(self, position, length, new_text):
        old = self._content[position:position + length]
        self._content = self._content[:position] + new_text + self._content[position + length:]
        self._record("replace", position, old, new_text)
        self._dirty = True

    def set_selection(self, start, end):
        self._selection_start = start
        self._selection_end = end

    def get_selection(self):
        return (self._selection_start, self._selection_end)

    def copy(self):
        start = min(self._selection_start, self._selection_end)
        end = max(self._selection_start, self._selection_end)
        if start < end:
            self._clipboard = self._content[start:end]
            return self._clipboard
        return None

    def cut(self):
        start = min(self._selection_start, self._selection_end)
        end = max(self._selection_start, self._selection_end)
        if start < end:
            self._clipboard = self._content[start:end]
            self.delete_text(start, end - start)
            return self._clipboard
        return None

    def paste(self, position=None):
        if not self._clipboard:
            return ""
        pos = position if position is not None else max(self._selection_start, self._selection_end)
        self.insert_text(pos, self._clipboard)
        return self._clipboard

    def select_all(self):
        self._selection_start = 0
        self._selection_end = len(self._content)

    def set_auto_save(self, enabled, interval=60, callback=None):
        self._auto_save_enabled = enabled
        self._auto_save_interval = interval
        self._auto_save_callback = callback

    def save(self):
        if self._file_path and self._dirty:
            try:
                with open(self._file_path, 'w', encoding='utf-8') as f:
                    f.write(self._content)
                self._dirty = False
                self._auto_save_last = time.time()
                return True
            except Exception:
                return False
        return not self._dirty

    def find(self, pattern, use_regex=False, case_sensitive=False, from_pos=0):
        flags = 0 if case_sensitive else re.IGNORECASE
        results = []
        try:
            if use_regex:
                for match in re.finditer(pattern, self._content, flags):
                    if match.start() >= from_pos:
                        results.append((match.start(), match.end()))
            else:
                escaped = re.escape(pattern)
                for match in re.finditer(escaped, self._content, flags):
                    if match.start() >= from_pos:
                        results.append((match.start(), match.end()))
        except re.error:
            return []
        return results

    def replace_all(self, pattern, replacement, use_regex=False, case_sensitive=False):
        flags = 0 if case_sensitive else re.IGNORECASE
        try:
            if use_regex:
                self._content, count = re.subn(pattern, replacement, self._content, flags=flags)
            else:
                escaped = re.escape(pattern)
                self._content, count = re.subn(escaped, replacement, self._content, flags=flags)
            if count > 0:
                self._dirty = True
            return count
        except re.error:
            return 0

    def auto_format(self):
        """Clean up whitespace and normalize formatting."""
        lines = self._content.split('\n')
        formatted = []
        for line in lines:
            cleaned = line.strip()
            if cleaned:
                cleaned = re.sub(r'[ \t]+', ' ', cleaned)
            formatted.append(cleaned)

        while formatted and not formatted[0]:
            formatted.pop(0)
        while formatted and not formatted[-1]:
            formatted.pop()

        formatted = [line for i, line in enumerate(formatted)
                    if line or (i > 0 and i < len(formatted) - 1 and formatted[i-1] and formatted[i+1])]

        self._content = '\n'.join(formatted)
        self._dirty = True

    def get_word_count(self):
        chinese = len(re.findall(r'[\u4e00-\u9fff]', self._content))
        english = len(re.findall(r'[a-zA-Z]+', self._content))
        return chinese + english

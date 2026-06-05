#!/usr/bin/env python3
"""Life Reminder - Native Desktop App"""

import json
import os
import sys
import time
import ctypes
import threading
import webview
from ctypes import wintypes

# Resolve paths — support both source layout and PyInstaller frozen bundle
# When frozen by PyInstaller, resources (html, ico) are in sys._MEIPASS;
# user data (data.json) must live next to the .exe so it persists and is writable.
if getattr(sys, 'frozen', False):
    # Running as PyInstaller bundle
    _BUNDLE_DIR = sys._MEIPASS          # temp dir with bundled read-only resources
    _APP_DIR    = os.path.dirname(sys.executable)  # dir where .exe lives
else:
    _BUNDLE_DIR = os.path.dirname(os.path.abspath(__file__))
    _APP_DIR    = _BUNDLE_DIR

HTML_FILE = os.path.join(_BUNDLE_DIR, "app", "renderer", "index.html")
DATA_FILE = os.path.join(_APP_DIR, "data.json")
ICON_FILE = os.path.join(_BUNDLE_DIR, "icon.ico")

# Win32 constants
WM_SETICON       = 0x0080
ICON_SMALL       = 0
ICON_BIG         = 1
IMAGE_ICON       = 1
LR_LOADFROMFILE  = 0x0010
VK_LBUTTON       = 0x01
SWP_NOSIZE       = 0x0001
SWP_NOZORDER     = 0x0004
HWND_TOP         = 0

user32 = ctypes.windll.user32


class Api:
    """Bridge between frontend JS and Python backend."""

    def __init__(self):
        self._window = None
        self._dragging = False

    def set_window(self, window):
        self._window = window

    def close_window(self):
        w = self._window
        if w:
            try:
                w.destroy()
            except:
                pass

    def minimize_window(self):
        w = self._window
        if w:
            try:
                w.minimize()
            except:
                pass

    def begin_drag(self):
        """Start native window drag via Win32 polling (does NOT rely on pywebview drag)."""
        if self._dragging:
            return
        self._dragging = True

        def _drag_loop():
            try:
                # Find our window handle
                hwnd = user32.FindWindowW(None, "生命余额便笺")
                if not hwnd:
                    self._dragging = False
                    return

                # Snapshot: current window rect
                rect = wintypes.RECT()
                user32.GetWindowRect(hwnd, ctypes.byref(rect))

                # Snapshot: current cursor position
                cursor = wintypes.POINT()
                user32.GetCursorPos(ctypes.byref(cursor))

                # Offset from cursor to window top-left (stays constant during drag)
                offset_x = rect.left - cursor.x
                offset_y = rect.top  - cursor.y

                # Poll at ~60fps while left button held
                while self._dragging and (user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000):
                    user32.GetCursorPos(ctypes.byref(cursor))
                    new_x = cursor.x + offset_x
                    new_y = cursor.y + offset_y
                    user32.SetWindowPos(
                        hwnd, HWND_TOP,
                        new_x, new_y, 0, 0,
                        SWP_NOSIZE | SWP_NOZORDER
                    )
                    time.sleep(0.016)
            except Exception as e:
                print(f"[drag] error: {e}")
            finally:
                self._dragging = False

        threading.Thread(target=_drag_loop, daemon=True).start()

    def loadData(self):
        """Read persisted state from data.json."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return None
        return None

    def saveData(self, data):
        """Write state dict to data.json."""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except:
            pass


def set_window_icon(title, icon_path, max_attempts=30, interval=0.3):
    """Set window icon via Win32 API (finds window by title)."""
    if not os.path.exists(icon_path):
        return
    for _ in range(max_attempts):
        hwnd = user32.FindWindowW(None, title)
        if hwnd:
            h_icon = user32.LoadImageW(
                None, icon_path, IMAGE_ICON, 0, 0, LR_LOADFROMFILE
            )
            if h_icon:
                user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, h_icon)
                user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, h_icon)
                user32.SetForegroundWindow(hwnd)
            return
        time.sleep(interval)


def main():
    if not os.path.exists(HTML_FILE):
        user32.MessageBoxW(
            0,
            f"页面文件未找到:\n{HTML_FILE}",
            "生命余额便笺",
            0x10,
        )
        sys.exit(1)

    with open(HTML_FILE, "r", encoding="utf-8") as f:
        html_content = f.read()

    api = Api()

    window = webview.create_window(
        title="生命余额便笺",
        html=html_content,
        width=420,
        height=700,
        resizable=True,
        frameless=True,
        easy_drag=False,
        on_top=False,
        min_size=(320, 480),
        js_api=api,
    )

    api.set_window(window)

    # Set taskbar icon in background
    threading.Thread(
        target=set_window_icon,
        args=("生命余额便笺", ICON_FILE),
        daemon=True,
    ).start()

    webview.start(debug=False)


if __name__ == "__main__":
    main()

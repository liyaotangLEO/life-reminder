#!/usr/bin/env python3
"""Life Reminder - Desktop Launcher"""
import subprocess, os, sys
from urllib.parse import quote

script_dir = os.path.dirname(os.path.abspath(__file__))
html_file = os.path.join(script_dir, 'app', 'renderer', 'index.html')
data_dir  = os.path.join(script_dir, 'app-data')

if not os.path.exists(html_file):
    import ctypes
    ctypes.windll.user32.MessageBoxW(0, 'HTML not found:\n' + html_file, 'Life Reminder', 0x10)
    sys.exit(1)

os.makedirs(data_dir, exist_ok=True)

edge_x86 = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
edge_64  = r'C:\Program Files\Microsoft\Edge\Application\msedge.exe'
edge = edge_x86 if os.path.exists(edge_x86) else edge_64

if not os.path.exists(edge):
    import ctypes
    ctypes.windll.user32.MessageBoxW(0, 'Edge browser not found.', 'Life Reminder', 0x10)
    sys.exit(1)

# URL-encode Chinese characters for safe Edge parsing
file_url = 'file:///' + quote(html_file.replace(os.sep, '/'), safe='')
data_enc = quote(data_dir, safe='')

subprocess.Popen([
    edge,
    '--app=' + file_url,
    '--window-size=420,700',
    '--user-data-dir=' + data_enc,
])

import ctypes
import ctypes.wintypes
import time

# 定义 Windows API
kernel32 = ctypes.windll.kernel32
shell32 = ctypes.windll.shell32
ole32 = ctypes.windll.ole32

# 初始化 COM
ole32.CoInitialize(None)

# 文件路径
file_path = r"G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4"

# 等待文件对话框出现
time.sleep(2)

# 使用 Clipboard 模拟文件
import os
import sys

# 尝试使用 Windows 剪贴板
import win32clipboard
import win32con

win32clipboard.OpenClipboard()
win32clipboard.EmptyClipboard()
win32clipboard.SetClipboardText(file_path, win32con.CF_UNICODETEXT)
win32clipboard.CloseClipboard()

# 模拟 Ctrl+V
import pyautogui
pyautogui.hotkey('ctrl', 'v')
time.sleep(0.5)
pyautogui.press('enter')

# 清理 COM
ole32.CoUninitialize()

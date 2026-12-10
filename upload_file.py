import pyautogui
import time
import os

# 文件路径
file_path = r"G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4"

# 等待用户定位到文件选择对话框
print("请确保文件选择对话框已打开并处于焦点...")
time.sleep(3)

# 发送文件路径
pyautogui.write(file_path, interval=0.01)
time.sleep(0.5)

# 按回车确认
pyautogui.press('enter')

print("Done")

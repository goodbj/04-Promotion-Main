import pyautogui
import time
import subprocess

# 先点击文件对话框中的文件名输入框（假设在屏幕中间偏左位置）
# Windows 文件对话框的文件名输入框通常在底部中间
time.sleep(0.5)

# 点击文件名输入框区域（尝试多个位置）
positions = [
    (2500, 800),  # 尝试位置1
    (2600, 800),  # 尝试位置2
    (2700, 800),  # 尝试位置3
]

for pos in positions:
    pyautogui.click(pos[0], pos[1])
    time.sleep(0.2)

# 输入文件路径
file_path = r"G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4"
pyautogui.write(file_path, interval=0.01)
time.sleep(0.5)

# 按回车确认
pyautogui.press('enter')

print("Done")

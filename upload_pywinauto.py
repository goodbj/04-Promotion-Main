from pywinauto import Desktop
import time

# 等待文件对话框出现
time.sleep(1)

try:
    # 连接到文件对话框
    dlg = Desktop(backend="uia").window(title="打开")
    print("Connected to dialog")

    # 查找文件名输入框
    try:
        # 尝试ComboBox方式（Windows 10/11文件对话框）
        filename_edit = dlg.child_window(class_name="ComboBox", found_index=0)
        filename_edit.click_input()
        time.sleep(0.3)
        filename_edit.type_keys(r"G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4", with_spaces=True)
        print("File path entered via ComboBox")
    except Exception as e:
        print(f"ComboBox method failed: {e}")
        # 备用：Edit方式
        filename_edit = dlg.child_window(class_name="Edit")
        filename_edit.click_input()
        time.sleep(0.3)
        filename_edit.type_keys(r"G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4", with_spaces=True)
        print("File path entered via Edit")

    time.sleep(0.5)

    # 点击打开按钮
    open_btn = dlg.child_window(title="打开(O)", control_type="Button")
    if not open_btn.exists():
        open_btn = dlg.child_window(title="打开", control_type="Button")
    open_btn.click_input()
    print("Open button clicked")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
from pywinauto import Desktop
import time

time.sleep(1)

try:
    # 列出所有窗口
    dlg = Desktop(backend="uia").window(title_re=".*打开.*")
    print("Found window:", dlg.window_text())

    # 打印控件树
    dlg.print_control_identifiers()

    # 查找文件名输入框
    filename_edit = dlg.child_window(control_type="Edit", found_index=0)
    if not filename_edit.exists():
        filename_edit = dlg.child_window(class_name="Edit", found_index=0)
    filename_edit.click_input()
    time.sleep(0.3)
    filename_edit.type_keys(r"G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4", with_spaces=True)
    time.sleep(0.5)

    # 点击打开按钮
    open_btn = dlg.child_window(title="打开(O)", control_type="Button")
    if not open_btn.exists():
        open_btn = dlg.child_window(title="打开", control_type="Button")
    open_btn.click_input()

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
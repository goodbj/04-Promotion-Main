Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public class User32 {
    [DllImport("user32.dll")]
    public static extern IntPtr FindWindow(string lpClassName, string lpWindowName);

    [DllImport("user32.dll")]
    public static extern IntPtr FindWindowEx(IntPtr hwndParent, IntPtr hwndChildAfter, string lpszClass, string lpszWindow);

    [DllImport("user32.dll")]
    public static extern bool SetForegroundWindow(IntPtr hWnd);

    [DllImport("user32.dll")]
    public static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, string lParam);

    [DllImport("user32.dll")]
    public static extern IntPtr GetDlgItem(IntPtr hDlg, int nIDDlgItem);

    public const uint WM_SETTEXT = 0x000C;
    public const uint WM_COMMAND = 0x0111;
    public const uint BM_CLICK = 0x00F5;
    public const int IDOK = 1;
}
"@

# 查找文件对话框窗口
$hwnd = [User32]::FindWindow([IntPtr]::Zero, "打开")
if ($hwnd -eq [IntPtr]::Zero) {
    $hwnd = [User32]::FindWindow("#32770", "打开")
}

if ($hwnd -ne [IntPtr]::Zero) {
    Write-Host "Found dialog handle: $hwnd"

    # 设置为前台窗口
    [User32]::SetForegroundWindow($hwnd)
    Start-Sleep -Milliseconds 500

    # 查找文件名编辑框（类名为 Edit）
    $edit = [User32]::FindWindowEx($hwnd, [IntPtr]::Zero, "Edit", $null)
    if ($edit -ne [IntPtr]::Zero) {
        Write-Host "Found edit control: $edit"

        # 设置文件路径
        $filePath = "G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4"
        [User32]::SendMessage($edit, [User32]::WM_SETTEXT, [IntPtr]::Zero, $filePath)
        Start-Sleep -Milliseconds 500

        # 查找并点击打开按钮
        $button = [User32]::GetDlgItem($hwnd, 1)  # IDOK = 1
        if ($button -ne [IntPtr]::Zero) {
            Write-Host "Found OK button: $button"
            [User32]::SendMessage($button, [User32]::BM_CLICK, [IntPtr]::Zero, $null)
        }
    } else {
        Write-Host "Edit control not found"
    }
} else {
    Write-Host "Dialog not found"
}

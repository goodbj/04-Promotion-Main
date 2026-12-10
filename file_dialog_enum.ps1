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

    [DllImport("user32.dll")]
    public static extern int GetWindowText(IntPtr hWnd, System.Text.StringBuilder lpString, int nMaxCount);

    [DllImport("user32.dll")]
    public static extern int GetClassName(IntPtr hWnd, System.Text.StringBuilder lpClassName, int nMaxCount);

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

    # 枚举所有子窗口
    $child = [IntPtr]::Zero
    $class = New-Object System.Text.StringBuilder(256)
    $text = New-Object System.Text.StringBuilder(256)

    for ($i = 0; $i -lt 20; $i++) {
        $child = [User32]::FindWindowEx($hwnd, $child, $null, $null)
        if ($child -eq [IntPtr]::Zero) { break }

        [User32]::GetClassName($child, $class, 256)
        [User32]::GetWindowText($child, $text, 256)
        Write-Host "Child $i`: Class='$class', Text='$text', Handle=$child"
    }

    # 设置为前台窗口
    [User32]::SetForegroundWindow($hwnd)
    Start-Sleep -Milliseconds 500

    # 用 SendKeys 作为后备方案
    Add-Type -AssemblyName System.Windows.Forms
    [System.Windows.Forms.SendKeys]::SendWait("G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4{ENTER}")
} else {
    Write-Host "Dialog not found"
}

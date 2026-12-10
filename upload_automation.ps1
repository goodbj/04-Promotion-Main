Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName UIAutomationClient

# 函数：查找文件对话框
function Find-FileDialog {
    $automation = [System.Windows.Automation.AutomationElement]::RootElement
    $windows = $automation.FindAll([System.Windows.Automation.TreeScope]::Children, [System.Windows.Automation.Condition]::TrueCondition)

    foreach ($win in $windows) {
        $title = $win.Current.Name
        if ($title -like "*打开*" -or $title -like "*Open*" -or $title -like "*选择*") {
            return $win
        }
    }
    return $null
}

# 函数：设置文件路径
function Set-FilePath($dialog, $path) {
    $editPattern = [System.Windows.Automation.ValuePattern]::Pattern
    $elements = $dialog.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)

    foreach ($el in $elements) {
        $controlType = $el.Current.ControlType.ToString()
        if ($controlType -eq "Edit") {
            $valuePattern = $el.GetCurrentPattern($editPattern)
            $valuePattern.SetValue($path)
            return $true
        }
    }
    return $false
}

# 函数：点击打开按钮
function Click-OpenButton($dialog) {
    $invokePattern = [System.Windows.Automation.InvokePattern]::Pattern
    $elements = $dialog.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)

    foreach ($el in $elements) {
        $name = $el.Current.Name
        $controlType = $el.Current.ControlType.ToString()
        if ($controlType -eq "Button" -and ($name -eq "打开" -or $name -eq "Open")) {
            $invokePattern = $el.GetCurrentPattern($invokePattern)
            $invokePattern.Invoke()
            return $true
        }
    }
    return $false
}

# 主逻辑
$filePath = "G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4"

# 等待文件对话框出现（最多10秒）
for ($i = 0; $i -lt 20; $i++) {
    $dialog = Find-FileDialog
    if ($dialog) {
        Write-Host "Found file dialog"
        Start-Sleep -Milliseconds 500

        # 设置文件路径
        if (Set-FilePath $dialog $filePath) {
            Write-Host "File path set"
            Start-Sleep -Milliseconds 500

            # 点击打开按钮
            if (Click-OpenButton $dialog) {
                Write-Host "Open button clicked"
                return
            }
        }
    }
    Start-Sleep -Milliseconds 500
}

Write-Host "File dialog not found within timeout"

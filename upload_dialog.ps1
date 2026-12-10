Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName System.Windows.Forms

# 等待文件对话框出现
Start-Sleep -Seconds 2

# 查找文件对话框窗口
$automation = [System.Windows.Automation.AutomationElement]::RootElement
$condition = [System.Windows.Automation.Condition]::TrueCondition
$windows = $automation.FindAll([System.Windows.Automation.TreeScope]::Children, $condition)

$fileDialog = $null
foreach ($win in $windows) {
    $title = $win.Current.Name
    if ($title -like "*打开*" -or $title -like "*Open*" -or $title -like "*选择*") {
        $fileDialog = $win
        Write-Host "Found dialog: $title"
        break
    }
}

if ($fileDialog) {
    # 查找文件名输入框
    $editPattern = [System.Windows.Automation.ValuePattern]::Pattern
    $editElements = $fileDialog.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)

    foreach ($el in $editElements) {
        $controlType = $el.Current.ControlType.ToString()
        if ($controlType -eq "Edit") {
            Write-Host "Found Edit control, setting file path..."
            $valuePattern = $el.GetCurrentPattern($editPattern)
            $valuePattern.SetValue("G:\SD\ComfyUI\ComfyUI_windows_portable\ComfyUI\output\T8_Director\a4f0279d\82fb2611_00001_.mp4")
            break
        }
    }

    # 查找并点击打开按钮
    Start-Sleep -Milliseconds 500
    $invokePattern = [System.Windows.Automation.InvokePattern]::Pattern
    $buttonElements = $fileDialog.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)

    foreach ($el in $buttonElements) {
        $name = $el.Current.Name
        $controlType = $el.Current.ControlType.ToString()
        if ($controlType -eq "Button" -and ($name -eq "打开" -or $name -eq "Open")) {
            Write-Host "Found Open button, clicking..."
            $invokePattern = $el.GetCurrentPattern($invokePattern)
            $invokePattern.Invoke()
            break
        }
    }
} else {
    Write-Host "File dialog not found"
}

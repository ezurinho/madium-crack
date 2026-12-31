param([int]$ProcId = 0)
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$root = [System.Windows.Automation.AutomationElement]::RootElement
$cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, $ProcId)
$wins = $root.FindAll([System.Windows.Automation.TreeScope]::Children, $cond)
Write-Output ("windows: " + $wins.Count)
foreach ($w in $wins) {
    Write-Output ("WIN name='" + $w.Current.Name + "' class='" + $w.Current.ClassName + "' rect=" + $w.Current.BoundingRectangle)
    $all = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
    Write-Output ("descendants: " + $all.Count)
    $texts = @()
    foreach ($e in $all) {
        try {
            $n = $e.Current.Name
            if ($n -and $n.Trim().Length -gt 0) { $texts += ($e.Current.ControlType.ProgrammaticName + " :: " + $n) }
        } catch {}
    }
    $texts | Select-Object -First 80 | ForEach-Object { Write-Output ("  " + $_) }
    $doc = $w.FindFirst([System.Windows.Automation.TreeScope]::Descendants, (New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Document)))
    if ($doc) {
        try {
            $tp = $doc.GetCurrentPattern([System.Windows.Automation.TextPattern]::Pattern)
            $t = $tp.DocumentRange.GetText(6000)
            Write-Output ("DOC TEXT: " + $t.Replace("`n", " | ").Substring(0, [Math]::Min(3000, $t.Length)))
        } catch { Write-Output ("doc text err: " + $_.Exception.Message) }
    } else { Write-Output "no document element" }
}

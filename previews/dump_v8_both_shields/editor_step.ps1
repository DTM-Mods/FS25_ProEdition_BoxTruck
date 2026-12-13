param([string]$Lua='measure_cab.lua')
$ErrorActionPreference='Stop'
. 'C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/Library/_FS25Knowledge/tools/ge10/ui.ps1'
$taskEditor=Get-Process editor | Select-Object -First 1
Add-Type -AssemblyName Microsoft.VisualBasic
for($attempt=0;$attempt -lt 5;$attempt++){
  [void][U]::ShowWindow($taskEditor.MainWindowHandle,3)
  [Microsoft.VisualBasic.Interaction]::AppActivate($taskEditor.Id)
  [void][U]::SetForegroundWindow($taskEditor.MainWindowHandle)
  Start-Sleep -Milliseconds 700
  if((Foreground-Title) -match '^GIANTS Editor'){break}
}
Assert-Editor
Click 1000 1320;Send '^a';Paste ('source("'+($PSScriptRoot -replace '\\','/')+'/'+$Lua+'")');Send '+{ENTER}'
Start-Sleep 3
Assert-Editor
& 'C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/Library/_FS25Knowledge/tools/ge10/mockup/cap.ps1' "$PSScriptRoot/inspection.png"
Minimize-Editor

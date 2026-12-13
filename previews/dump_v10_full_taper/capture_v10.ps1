$ErrorActionPreference='Stop'
$D=$PSScriptRoot
$T='C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/Library/_FS25Knowledge/tools/ge10'
. "$T/ui.ps1"
Add-Type -AssemblyName Microsoft.VisualBasic
$taskEditor=Get-Process editor | Select-Object -First 1
$shots=@(
@('01_small_front',"detailPose('std','rest',0);bview(9,6,10,0,2.4,.5,40)"),
@('02_full_taper_side',"bview(13,4.7,-.3,0,2.2,-.2,36)"),
@('03_full_taper_closeup',"bview(8,4.9,-.8,1.15,3.2,.05,38)")
)
for($attempt=0;$attempt -lt 5;$attempt++){
  [void][U]::ShowWindow($taskEditor.MainWindowHandle,3)
  [Microsoft.VisualBasic.Interaction]::AppActivate($taskEditor.Id)
  [void][U]::SetForegroundWindow($taskEditor.MainWindowHandle)
  Start-Sleep -Milliseconds 600
  if((Foreground-Title) -match '^GIANTS Editor'){break}
}
Assert-Editor
foreach($shot in $shots){
  Set-Content -LiteralPath "$D/shot.lua" -Value $shot[1]
  Assert-Editor;Click 1000 1320;Send '^a';Paste ('source("'+($D -replace '\\','/')+'/shot.lua")');Send '+{ENTER}';Start-Sleep 3
  Assert-Editor;& "$T/mockup/cap.ps1" "$D/$($shot[0]).png"
}
Minimize-Editor


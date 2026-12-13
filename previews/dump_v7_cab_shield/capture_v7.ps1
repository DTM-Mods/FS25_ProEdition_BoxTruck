$ErrorActionPreference='Stop'
$D=$PSScriptRoot
$T='C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/Library/_FS25Knowledge/tools/ge10'
. "$T/ui.ps1"
Add-Type -AssemblyName Microsoft.VisualBasic
$taskEditor=Get-Process editor | Select-Object -First 1
$shots=@(
@('01_front_shield',"detailPose('high','rest',0);bview(9,6,10,0,2.7,.5,40)"),
@('02_side_height',"bview(13,4.7,-.3,0,2.2,-.2,36)"),
@('03_raised_tailgate',"bview(9,6,-12,0,2.5,-1.5,36)"),
@('04_shield_top',"bview(5,10,8,0,2.3,1.4,38)"),
@('05_rear_tipped',"detailPose('high','rear',50);bview(13,7,-14,0,4.1,-1,44)"),
@('06_side_tipped',"detailPose('high','left',45);bview(12,7,-13,0,3,-1.3,40)"),
@('07_shield_closeup',"detailPose('high','rest',0);bview(6,6,7,0,3.65,2.9,38)")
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

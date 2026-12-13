$ErrorActionPreference='Stop'
$D=$PSScriptRoot
$T='C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/Library/_FS25Knowledge/tools/ge10'
. "$T/ui.ps1"
Add-Type -AssemblyName Microsoft.VisualBasic
$taskEditor=Get-Process editor | Select-Object -First 1
$shots=@(
@('01_large_closed',"detailPose('high','rest',0);bview(9,6,10,0,2.7,.5,40)"),
@('02_side_closed',"detailPose('high','rest',0);bview(13,4.7,-.3,0,2.2,-.2,36)"),
@('03_lower_door_open',"setRotation(BASE.wallL_high,0,0,math.rad(60));bview(13,4.7,-.3,0,2.2,-.2,36)"),
@('04_hinge_closeup',"bview(6,3.5,-2,1.28,2.65,-1.55,40)"),
@('05_left_tip',"detailPose('high','left',45);bview(12,7,-13,0,3,-1.3,40)"),
@('06_small_preserved',"detailPose('std','rest',0);bview(13,4.7,-.3,0,2.2,-.2,36)")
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

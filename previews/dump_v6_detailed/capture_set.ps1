$ErrorActionPreference='Stop'
$T='C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/Library/_FS25Knowledge/tools/ge10'
$D=$PSScriptRoot;. "$T/ui.ps1"
$shots=@(
@('01_standard_rear',"setVisibility(ASW,false);detailPose('std','rest',0);bview(9,5,-11,0,1.9,-1.4,34)"),
@('02_side_hardware',"detailPose('std','rest',0);bview(6,2.8,-3,1.25,2,-1.65,36)"),
@('03_tailgate',"bview(3.8,3.5,-9,0,2,-4.5,34)"),
@('04_high_body',"detailPose('high','rest',0);bview(9,5,-11,0,2,-1.4,34)"),
@('05_rear_tipping',"detailPose('std','rear',50);bview(12,6,-12,0,3.6,-1.2,44)"),
@('06_left_tipping',"detailPose('std','left',45);bview(8,5,-10,0,2,-1.8,36)"),
@('07_with_fliegl',"detailPose('std','rest',0);setVisibility(ASW,true);bview(7,8,-17,-2.6,1.6,-1.5,40)"),
@('08_volvo_body',"setVisibility(ASW,false);detailPose('std','rest',0);bview(9,4,9,0,2,0,36)"),
@('09_fliegl_details',"setVisibility(DUMP,false);setVisibility(ASW,true);bview(-.4,4.5,-8,-5.6,2,-1.5,34)"),
@('10_hydraulic',"setVisibility(ASW,false);setVisibility(DUMP,true);detailPose('std','rear',50);bview(4,2.5,2,0,1.9,-.1,38)")
)
Focus-Editor
$p=Get-Process editor | Select-Object -First 1;[void][U]::ShowWindow($p.MainWindowHandle,3)
foreach($shot in $shots){
  $name=$shot[0];$lua=$shot[1];Set-Content -LiteralPath "$D/shot.lua" -Value $lua
  Focus-Editor;Assert-Editor;Click 1000 1320;Send '^a';Paste ('source("'+($D -replace '\\','/')+'/shot.lua")');Send '+{ENTER}';Start-Sleep 2
  Assert-Editor;& "$T/mockup/cap.ps1" "$D/$name.png"
}
Minimize-Editor

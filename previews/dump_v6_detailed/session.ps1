param([string]$Mode='reference')
$ErrorActionPreference='Stop'
$T='C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/Library/_FS25Knowledge/tools/ge10'
$D=$PSScriptRoot
. "$T/ui.ps1"
if($Mode -eq 'reference') {
  if(Get-Process editor -ErrorAction SilentlyContinue){throw 'Editor already open; preserve existing work'}
  Copy-Item -LiteralPath 'C:/Users/groov/GE_work/baseChassis/v3/baseChassis_v3.i3d' -Destination "$D/scratch/baseChassis_v3.i3d"
  Copy-Item -LiteralPath 'C:/Users/groov/GE_work/baseChassis/v3/baseChassis.i3d.shapes' -Destination "$D/scratch/baseChassis.i3d.shapes"
  & "$T/mockup/ge_open.ps1" "$D/scratch/baseChassis_v3.i3d" @('C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/FS25_BoxTruck/source/preview_body_wheels.lua',"$D/reference.lua")
} else {
  Focus-Editor
  Click 1000 1320;Send '^a';Paste ('source("'+($D -replace '\\','/')+'/review.lua")');Send '+{ENTER}'
  Start-Sleep 3
}
Assert-Editor
& "$T/mockup/cap.ps1" "$D/$Mode.png"
Minimize-Editor

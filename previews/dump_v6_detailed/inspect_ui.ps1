param([string]$Action='inspect')
$ErrorActionPreference='Stop'
. 'C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/Library/_FS25Knowledge/tools/ge10/ui.ps1'
Focus-Editor
if($Action -eq 'dismiss'){Send '{ESC}';Send '{ESC}'}
if($Action -eq 'ok'){Click 1504 713}
if($Action -eq 'viewmenu'){Click 141 40}
if($Action -eq 'showmenu'){Click 176 214}
if($Action -eq 'hideguides'){Click 379 214}
if($Action -eq 'open') {Click 500 695;Send '^a';Paste "$PSScriptRoot\scratch\baseChassis_v3.i3d";Send '{ENTER}';Start-Sleep 10}
if($Action -eq 'lua') {Click 1000 1320;Send '^a';Paste ('source("'+($PSScriptRoot -replace '\\','/')+'/bootstrap.lua")');Send '+{ENTER}';Start-Sleep 12}
Add-Type -AssemblyName System.Drawing
$taskBounds=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$taskShot=New-Object System.Drawing.Bitmap $taskBounds.Width,$taskBounds.Height
$taskGraphics=[System.Drawing.Graphics]::FromImage($taskShot)
$taskGraphics.CopyFromScreen(0,0,0,0,$taskBounds.Size)
$taskShot.Save("$PSScriptRoot/full_check.png")
$taskGraphics.Dispose();$taskShot.Dispose()

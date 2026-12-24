# render_sets.ps1 - render every set's test frames and build the measured sheet.
# Usage (from the episode folder): powershell -File tools\render_sets.ps1 [-Res 540x960] [-Samples 32] [-Sets house,town]
param([string]$Res = '540x960', [int]$Samples = 32, [string[]]$Sets = @('house', 'town', 'school', 'bathroom', 'grandma'),
      [string]$Blender = $(if ($env:BLENDER) { $env:BLENDER } else { 'blender' }), [string]$Python = 'python')
$ErrorActionPreference = 'Stop'
# ffmpeg must be on the PATH
foreach ($s in $Sets) {
    & $Blender -b --factory-startup --python-exit-code 1 -P design/set_sheet.py -- $s --res $Res --samples $Samples 2>&1 |
        Select-String -Pattern 'Error|Traceback|File "|wrote' | ForEach-Object { $_.Line }
    if ($LASTEXITCODE -ne 0) { throw "set $s failed" }
}
$frames = Get-ChildItem design\out\sets\*.png | Where-Object { $_.Name -notmatch '^sheet' } | ForEach-Object { $_.FullName }
& $Python -I tools\stills.py design\out\sets\sheet.png @frames --cols 8 --tile 240x427

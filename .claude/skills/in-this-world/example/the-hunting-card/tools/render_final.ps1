# render_final.ps1 - render all 84 shots at 1080x1920 (motion blur on) into render/1080x1920/sNN/, one Blender run
# per module and set. Log per job and a summary in render/1080x1920/_final_summary.txt.
# Usage: powershell -File tools/render_final.ps1 [-Samples 32] [-Only part7_house,part5_house]
param([int]$Samples = 32, [string]$Only = '', [string]$Blender = $(if ($env:BLENDER) { $env:BLENDER } else { 'blender' }))
$ErrorActionPreference = 'Continue'
$R = Split-Path $PSScriptRoot -Parent
Set-Location $R
$out = Join-Path $R 'render\1080x1920'
New-Item -ItemType Directory -Force $out | Out-Null
$sum = Join-Path $out '_final_summary.txt'
$jobs = @(
    ,@('hook', 'town')
    ,@('hook', 'house')
    ,@('part2', 'school')
    ,@('part2', 'town')
    ,@('part2', 'bathroom')
    ,@('part2', 'grandma')
    ,@('part3', 'house')
    ,@('part4', 'house')
    ,@('part4', 'grandma')
    ,@('part5', 'house')
    ,@('part6', 'house')
    ,@('part6', 'town')
    ,@('part6', 'school')
    ,@('part6', 'bathroom')
    ,@('part7', 'house')
)
$want = if ($Only) { $Only.Split(',') } else { @() }
foreach ($j in $jobs) {
    $name = $j[0] + '_' + $j[1]
    if ($want.Count -and -not ($want -contains $name)) { continue }
    $t0 = Get-Date
    & $Blender -b --factory-startup --python-exit-code 1 -P design/render_shots.py -- $j[0] $j[1] --res 1080x1920 --samples $Samples --blur --resume *> (Join-Path $out "_log_$name.txt")
    $code = $LASTEXITCODE
    $min = [Math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    Add-Content $sum "$(Get-Date -Format 'HH:mm') $name exit $code ${min} min"
}
Add-Content $sum "$(Get-Date -Format 'HH:mm') ALL DONE"

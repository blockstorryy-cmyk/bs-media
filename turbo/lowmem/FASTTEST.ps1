# FASTTEST: same 4 seconds of a culled group rendered (a) the current way and (b) FAST (every 2nd frame at full size + RIFE in-betweens;
# FAST_RES=0.5 FAST_PRESET=lean100 for the faster soft variant). Prints the time of each and writes FASTTEST_side_by_side.mp4 (left = current,
# right = FAST) so wuka can judge the quality. Needs cull_full1080.json (run_cull.py ... --analyze-only). ~15 min.
#   powershell -ExecutionPolicy Bypass -File FASTTEST.ps1 "<path>\bsi1\bsi1.blend"
param([string]$Blend)
$BL = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"; $RF = Join-Path $PSScriptRoot 'render_fast.py'
$cj = Join-Path (Split-Path $Blend) 'cull_full1080.json'
$g = (Get-Content $cj -Raw | ConvertFrom-Json).groups[0]; $F0 = [int]$g.frames[0] + 5; $F1 = [math]::Min($F0 + 95, [int]$g.frames[1])
$OUT = Join-Path $PSScriptRoot 'FASTTEST_RESULT.txt'; "FASTTEST $Blend frames $F0-$F1  $(Get-Date)" | Set-Content $OUT
function Go($name, $dir, $envs) {
  Remove-Item $dir -Recurse -Force -EA SilentlyContinue
  foreach ($k in 'STEP', 'RES_SCALE', 'TURBO_PRESET') { Remove-Item "env:$k" -EA SilentlyContinue }
  foreach ($k in $envs.Keys) { Set-Item "env:$k" $envs[$k] }
  $env:CULL_JSON = $cj; $env:CULL_GROUP = '0'; $env:OUT_DIR = $dir; $env:FRAMES = "$F0-$F1"; $env:MEM_LIMIT_GB = '99'
  $t0 = Get-Date
  $p = Start-Process -FilePath $BL -ArgumentList @('-b', "`"$Blend`"", '--disable-autoexec', '-P', "`"$RF`"", '--', 'full1080') -PassThru -NoNewWindow -RedirectStandardOutput (Join-Path $env:TEMP "fasttest_$name.txt")
  $peak = 0; while (-not $p.HasExited) { Start-Sleep -Milliseconds 500; $p.Refresh(); try { if ($p.PrivateMemorySize64 -gt $peak) { $peak = $p.PrivateMemorySize64 } } catch {}; if ($peak -gt 13GB) { Stop-Process -Id $p.Id -Force; break } }
  $tr = ((Get-Date) - $t0).TotalSeconds; $tp = 0
  if ($envs.STEP) {
    $t1 = Get-Date; & python (Join-Path $PSScriptRoot 'fast_post.py') $dir 1080x1920
    if ($LASTEXITCODE -eq 2) {   # RIFE unusable: render the in-betweens (half size), then upscale
      Write-Host 'RIFE unusable -> rendering in-betweens'; $env:STEP = '1'
      $p2 = Start-Process -FilePath $BL -ArgumentList @('-b', "`"$Blend`"", '--disable-autoexec', '-P', "`"$RF`"", '--', 'full1080') -PassThru -NoNewWindow -Wait -RedirectStandardOutput (Join-Path $env:TEMP "fasttest_${name}_2.txt")
      & python (Join-Path $PSScriptRoot 'fast_post.py') $dir 1080x1920
    }
    $tp = ((Get-Date) - $t1).TotalSeconds
  }
  $n = $F1 - $F0 + 1
  $line = "{0,-8} render {1,6:N0} s + post {2,4:N0} s = {3,5:N2} s/frame (incl. Blender start), peak {4,4:N1} GB" -f $name, $tr, $tp, (($tr + $tp) / $n), ($peak / 1GB)
  Write-Host $line; Add-Content $OUT $line
}
# NOTE: PowerShell variables are case-insensitive ($A == $a), so the folders get their own names
$DirCur = Join-Path $env:TEMP 'fasttest_current'; $DirFast = Join-Path $env:TEMP 'fasttest_fast'
Go 'current' $DirCur @{}
$fastEnv = @{ STEP = '2'; RES_SCALE = $(if ($env:FAST_RES) { $env:FAST_RES } else { '1' }) }
if ($env:FAST_PRESET) { $fastEnv.TURBO_PRESET = $env:FAST_PRESET }
Go 'FAST' $DirFast $fastEnv
Remove-Item env:CULL_JSON, env:CULL_GROUP, env:FRAMES, env:OUT_DIR, env:STEP, env:RES_SCALE, env:TURBO_PRESET -EA SilentlyContinue
$sbs = Join-Path $PSScriptRoot 'FASTTEST_side_by_side.mp4'
ffmpeg -v error -y -framerate 24 -start_number $F0 -i "$DirCur\f_%04d.png" -framerate 24 -start_number $F0 -i "$DirFast\f_%04d.png" -filter_complex "[0][1]hstack,scale=1440:-2" -c:v libx264 -crf 18 -pix_fmt yuv420p $sbs
Write-Host "`nwynik: $OUT`nporownanie (lewo = teraz, prawo = FAST): $sbs"

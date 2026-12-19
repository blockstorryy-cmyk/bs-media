# SPEEDTEST: s/frame of the culled group with the current look vs faster presets (24 frames each, same frames).
# Needs cull_full1080.json (run_cull.py ... --analyze-only). ~15-25 min, GPU must be free.
#   powershell -ExecutionPolicy Bypass -File SPEEDTEST.ps1 "<path>\bsi1\bsi1.blend"
param([string]$Blend)
$BL = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"; $RF = Join-Path $PSScriptRoot 'render_fast.py'
$OUT = Join-Path $PSScriptRoot 'SPEEDTEST_RESULT.txt'
$cj = Join-Path (Split-Path $Blend) 'cull_full1080.json'
$g = (Get-Content $cj -Raw | ConvertFrom-Json).groups[0]; $a = [int]$g.frames[0] + 5; $b = $a + 23
$variants = @(
  @{ name = 'current look';             env = @{} },
  @{ name = 'fast100 (taa 8, light)';   env = @{ TURBO_PRESET = 'fast100' } },
  @{ name = 'lean100 (taa 6, lighter)'; env = @{ TURBO_PRESET = 'lean100' } },
  @{ name = 'fast100 + mblur off';      env = @{ TURBO_PRESET = 'fast100'; MBLUR = '0' } }
)
"SPEEDTEST $Blend frames $a-$b  $(Get-Date)" | Set-Content $OUT
foreach ($v in $variants) {
  $tmp = Join-Path $env:TEMP 'speedtest'; Remove-Item $tmp -Recurse -Force -EA SilentlyContinue
  foreach ($k in 'TURBO_PRESET', 'MBLUR') { Remove-Item "env:$k" -EA SilentlyContinue }
  foreach ($k in $v.env.Keys) { Set-Item "env:$k" $v.env[$k] }
  $env:CULL_JSON = $cj; $env:CULL_GROUP = '0'; $env:OUT_DIR = $tmp; $env:FRAMES = "$a-$b"; $env:MEM_LIMIT_GB = '99'
  $log = Join-Path $env:TEMP 'speedtest_log.txt'
  $p = Start-Process -FilePath $BL -ArgumentList @('-b', "`"$Blend`"", '--disable-autoexec', '-P', "`"$RF`"", '--', 'full1080') -PassThru -NoNewWindow -RedirectStandardOutput $log
  $peak = 0
  while (-not $p.HasExited) { Start-Sleep -Milliseconds 500; $p.Refresh(); try { if ($p.PrivateMemorySize64 -gt $peak) { $peak = $p.PrivateMemorySize64 } } catch {}; if ($peak -gt 13GB) { Stop-Process -Id $p.Id -Force; break } }
  $pngs = Get-ChildItem $tmp -Filter *.png -EA SilentlyContinue | Sort-Object LastWriteTime
  $spf = if ($pngs.Count -ge 3) { (($pngs[-1].LastWriteTime - $pngs[1].LastWriteTime).TotalSeconds / ($pngs.Count - 2)) } else { -1 }
  $line = "{0,-26} {1,5:N2} s/frame  peak {2,5:N1} GB  frames {3}" -f $v.name, $spf, ($peak / 1GB), $pngs.Count
  Write-Host $line; Add-Content $OUT $line
  if ($pngs.Count -gt 12) { Copy-Item $pngs[12].FullName (Join-Path $PSScriptRoot ("speed_" + ($v.name -replace '[^a-zA-Z0-9]+', '_') + '.png')) -Force }
}
Remove-Item env:CULL_JSON, env:CULL_GROUP, env:FRAMES, env:OUT_DIR, env:TURBO_PRESET, env:MBLUR -EA SilentlyContinue
Write-Host "`nwynik: $OUT"

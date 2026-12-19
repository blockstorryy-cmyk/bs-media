# MEMTEST2: what still costs memory inside one culled group? Renders ONE frame of group 0 per variant, peak measured
# from outside (killed at 13 GB). Needs cull_full1080.json next to the blend (run_cull.py ... --analyze-only first).
#   powershell -ExecutionPolicy Bypass -File MEMTEST2.ps1 "<path>\bsi1\bsi1.blend"
param([string]$Blend)
$BL = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"; $RF = Join-Path $PSScriptRoot 'render_fast.py'
$OUT = Join-Path $PSScriptRoot 'MEMTEST2_RESULT.txt'; $LIMIT = 13GB
$cj = Join-Path (Split-Path $Blend) 'cull_full1080.json'
$g = (Get-Content $cj -Raw | ConvertFrom-Json).groups[0]; $f = [int]$g.frames[0] + 5
$variants = @(
  @{ name = 'baseline (culled)';     env = @{} },
  @{ name = 'motion blur off';       env = @{ MBLUR = '0' } },
  @{ name = 'subdiv <=1';            env = @{ SIMPLIFY_SUBDIV = '1' } },
  @{ name = 'subdiv 0';              env = @{ SIMPLIFY_SUBDIV = '0' } },
  @{ name = 'world fog off';         env = @{ NO_VOLUME = '1' } },
  @{ name = 'ray tracing off';       env = @{ NO_RT = '1' } },
  @{ name = 'textures 512/256';      env = @{ TEX_CAP = '512'; TEX_CAP_SMALL = '256' } },
  @{ name = 'mblur off + subdiv<=1'; env = @{ MBLUR = '0'; SIMPLIFY_SUBDIV = '1' } }
)
"MEMTEST2 $Blend frame $f  $(Get-Date)" | Set-Content $OUT
foreach ($v in $variants) {
  $tmp = Join-Path $env:TEMP 'memtest2'; Remove-Item $tmp -Recurse -Force -EA SilentlyContinue
  foreach ($k in 'MBLUR', 'SIMPLIFY_SUBDIV', 'NO_VOLUME', 'NO_RT', 'TEX_CAP', 'TEX_CAP_SMALL') { Remove-Item "env:$k" -EA SilentlyContinue }
  foreach ($k in $v.env.Keys) { Set-Item "env:$k" $v.env[$k] }
  $env:CULL_JSON = $cj; $env:CULL_GROUP = '0'; $env:OUT_DIR = $tmp; $env:MEM_LIMIT_GB = '99'
  $env:FRAMES = "$f-$f"
  $t0 = Get-Date
  $p = Start-Process -FilePath $BL -ArgumentList @('-b', "`"$Blend`"", '--disable-autoexec', '-P', "`"$RF`"", '--', 'full1080') -PassThru -NoNewWindow -RedirectStandardOutput (Join-Path $env:TEMP 'memtest2_log.txt')
  $peak = 0; $killed = $false
  while (-not $p.HasExited) { Start-Sleep -Milliseconds 500; $p.Refresh(); try { if ($p.PrivateMemorySize64 -gt $peak) { $peak = $p.PrivateMemorySize64 } } catch {}; if ($peak -gt $LIMIT) { Stop-Process -Id $p.Id -Force; $killed = $true; break } }
  $png = Get-ChildItem $tmp -Filter *.png -EA SilentlyContinue | Select-Object -First 1
  $line = "{0,-24} peak {1,5:N1} GB  {2,-9} {3,5:N0} s" -f $v.name, ($peak / 1GB), $(if ($killed) { 'KILLED' } elseif ($png) { 'frame OK' } else { 'no frame' }), ((Get-Date) - $t0).TotalSeconds
  Write-Host $line; Add-Content $OUT $line
  if ($png) { Copy-Item $png.FullName (Join-Path $PSScriptRoot ("memtest2_" + ($v.name -replace '[^a-zA-Z0-9]+', '_') + '.png')) -Force }
}
Remove-Item env:CULL_JSON, env:CULL_GROUP, env:FRAMES, env:OUT_DIR -EA SilentlyContinue
Write-Host "`nwynik: $OUT"

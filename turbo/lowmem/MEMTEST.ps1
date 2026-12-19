# MEMTEST: renders frame 1 of one .blend at full1080 with lowmem render_fast.py in several variants and reports the
# PEAK private memory of each (measured from outside Blender, killed at 12.5 GB so the PC never freezes). ~10-20 min.
#   powershell -ExecutionPolicy Bypass -File MEMTEST.ps1 "E:\BLOCK STORY\HORROR_V2_dl\HORROR_V2\bsi1\bsi1.blend"
param([string]$Blend)
$BL  = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$RF  = Join-Path $PSScriptRoot 'render_fast.py'
$OUT = Join-Path $PSScriptRoot 'MEMTEST_RESULT.txt'
$LIMIT = 12.5GB
$variants = @(
  @{ name = 'opengl  tex1024/512';          backend = '';       env = @{} },
  @{ name = 'VULKAN  tex1024/512';          backend = 'vulkan'; env = @{} },
  @{ name = 'opengl  tex512/256';           backend = '';       env = @{ TEX_CAP = '512'; TEX_CAP_SMALL = '256' } },
  @{ name = 'VULKAN  tex512/256';           backend = 'vulkan'; env = @{ TEX_CAP = '512'; TEX_CAP_SMALL = '256' } },
  @{ name = 'VULKAN  tex512/256 subdiv0';   backend = 'vulkan'; env = @{ TEX_CAP = '512'; TEX_CAP_SMALL = '256'; SIMPLIFY_SUBDIV = '0' } }
)
"MEMTEST $Blend  $(Get-Date)" | Set-Content $OUT
foreach ($v in $variants) {
  $tmp = Join-Path $env:TEMP 'memtest_frames'; Remove-Item $tmp -Recurse -Force -EA SilentlyContinue
  $env:FRAMES = '1-1'; $env:OUT_DIR = $tmp; $env:MEM_LIMIT_GB = '99'
  foreach ($k in 'TEX_CAP', 'TEX_CAP_SMALL', 'SIMPLIFY_SUBDIV') { Remove-Item "env:$k" -EA SilentlyContinue }
  foreach ($k in $v.env.Keys) { Set-Item "env:$k" $v.env[$k] }
  $args = @()
  if ($v.backend) { $args += '--gpu-backend', $v.backend }
  $args += '-b', "`"$Blend`"", '--disable-autoexec', '-P', "`"$RF`"", '--', 'full1080'
  $log = Join-Path $env:TEMP 'memtest_log.txt'
  $t0 = Get-Date
  $p = Start-Process -FilePath $BL -ArgumentList $args -PassThru -NoNewWindow -RedirectStandardOutput $log
  $peak = 0; $killed = $false
  while (-not $p.HasExited) {
    Start-Sleep -Milliseconds 500; $p.Refresh()
    try { $m = $p.PrivateMemorySize64; if ($m -gt $peak) { $peak = $m } } catch {}
    if ($peak -gt $LIMIT) { Stop-Process -Id $p.Id -Force; $killed = $true; break }
  }
  $ok = Test-Path (Join-Path $tmp 'f_0001.png')
  $diet = (Select-String $log -Pattern 'TEXTURE DIET' -EA SilentlyContinue | Select-Object -First 1).Line
  $line = "{0,-28} peak {1,5:N1} GB  {2,-10} {3,5:N0} s   {4}" -f $v.name, ($peak / 1GB), $(if ($killed) { 'KILLED' } elseif ($ok) { 'frame OK' } else { 'no frame' }), ((Get-Date) - $t0).TotalSeconds, $diet
  Write-Host $line; Add-Content $OUT $line
  if ($ok) { Copy-Item (Join-Path $tmp 'f_0001.png') (Join-Path $PSScriptRoot ("memtest_" + ($v.name -replace '[^a-zA-Z0-9]+', '_') + '.png')) -Force }
}
Write-Host "`nwynik: $OUT"

# One-click unattended render: 3:07 season 2 + The Babysitter Rules. Resume-safe; one Blender at a time.
# Started by F:\BLOCK STORY\START_RENDER.bat. Log: F:\BLOCK STORY\render_log.txt
$ErrorActionPreference = 'Continue'
$R    = "E:\BLOCK STORY\HORROR_V2_dl\HORROR_V2"
$BL   = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$RF   = "F:\BLOCK STORY\_render\render_fast.py"
$LOG  = "F:\BLOCK STORY\render_log.txt"
$O307 = "F:\BLOCK STORY\HORROR\3-07"
$OBS  = "F:\BLOCK STORY\HORROR\Babysitter Rules"
$TMP  = "E:\BLOCK STORY\HORROR_V2_dl\_finals_tmp"
$SKIP = @()
$CULL = "F:\BLOCK STORY\_turbo\turbo\lowmem\run_cull.py"
$MEMLIM = $(if ($env:MEM_LIMIT_GB) { [double]$env:MEM_LIMIT_GB * 1GB } else { 13GB })   # 16 GB PC: stop Blender before Windows freezes      # keys left out after QC (filled in by Claude before handing over)
New-Item -ItemType Directory -Force $O307, $OBS, $TMP | Out-Null
# Log must NOT write to the pipeline: inside Do-Key that output became part of the return value (failed keys looked "done", Concat got log lines as file names)
function Log($m) { $s = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $m"; Write-Host $s; Add-Content -Path $LOG -Value $s }
function Dur($f) { try { [double](ffprobe -v error -show_entries format=duration -of csv=p=0 $f) } catch { 0 } }
# VIDEO length only (an audio-only mp4 made by -shortest from 0 frames used to pass the old check as "ok")
function DurV($f) {
  if (-not (Test-Path $f)) { return 0 }
  try { $n = [double](ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $f); return $n / 24.0 } catch { 0 }
}

# Render one key (vertical "full1080" -> frames, horizontal "land1080" -> frames_land) and mux it with audio + captions.
function Do-Key($k, $mode) {
  $land = $mode -eq 'land1080'
  $out = "$TMP\$k" + $(if ($land) { '_land.mp4' } else { '_vert.mp4' })
  $aud = Dur "$R\$k\audio.flac"
  if ((Test-Path $out) -and [math]::Abs((DurV $out) - $aud) -lt 0.6) { Log "skip $k $mode (done)"; return $out }
  if (Test-Path $out) { Remove-Item $out -Force; Log "removed incomplete $out" }
  Copy-Item $RF "$R\$k\render_fast.py" -Force
  Copy-Item (Join-Path (Split-Path $RF) 'memwatch.py') "$R\$k\memwatch.py" -Force -ErrorAction SilentlyContinue
  Set-Location "$R\$k"
  Log "render $k $mode ..."
  # an interrupted render leaves 0-byte placeholder PNGs (use_placeholder) that Blender then skips and ffmpeg stops at -> remove them first
  $fd0 = "$R\$k\" + $(if ($land) { 'frames_land' } else { 'frames' })
  Get-ChildItem $fd0 -Filter *.png -ErrorAction SilentlyContinue | Where-Object { $_.Length -eq 0 } | ForEach-Object { Remove-Item $_.FullName -Force; Log "removed empty frame $k\$($_.Name)" }
  # SHOT CULLING (2026-12-19): one Blender per group of shots, each loads only the set its cameras see; watched from
  # outside and killed at MEM_LIMIT_GB (default 13) instead of freezing the PC. Same frames\ output as before.
  # FAST=1: every 2nd frame at FULL size and the normal settings, RIFE makes the in-betweens (fast_post.py), qc_fast re-renders
  # any shot whose in-betweens are not as good as a real frame (rain, fast motion). FAST_RES=0.5 / FAST_PRESET=lean100 = faster
  # but softer textures (AI upscale), off by default because the quality rule wins.
  if ($env:FAST -eq '1') { $env:STEP = $(if ($env:FAST_STEP) { $env:FAST_STEP } else { 'auto' }); $env:RES_SCALE = $(if ($env:FAST_RES) { $env:FAST_RES } else { '1' }); if ($env:FAST_PRESET) { $env:TURBO_PRESET = $env:FAST_PRESET } }
  # OPTIMIZE (default on, OPTIMIZE=0 = off): invisible optimizer (fewer polygons only on objects that stay tiny on screen, nothing removed), switched on
  # per group only where opt_check.py proved the frames identical (SSIM >= 0.99). Report: $k\opt_$mode.txt
  Remove-Item env:OPT_JSON -ErrorAction SilentlyContinue
  if ($env:OPTIMIZE -ne '0') {
    $oj = "$R\$k\opt_$mode.json"
    if (-not (Test-Path $oj)) {
      & python $CULL "$R\$k\$k.blend" $mode --analyze-only *>> "$R\$k\run_cull_$mode.log"
      & python (Join-Path (Split-Path $CULL) 'opt_check.py') "$R\$k\$k.blend" $mode *>> "$R\$k\run_cull_$mode.log"
    }
    if (Test-Path $oj) { $env:OPT_JSON = $oj }
  }
  & python $CULL "$R\$k\$k.blend" $mode *>> "$R\$k\run_cull_$mode.log"
  if ($env:FAST -eq '1') {
    $wh = if ($land) { '1920x1080' } else { '1080x1920' }
    $fdir = "$R\$k\$(if ($land) { 'frames_land' } else { 'frames' })"
    & python (Join-Path (Split-Path $CULL) 'fast_post.py') $fdir $wh *>> "$R\$k\run_cull_$mode.log"
    if ($LASTEXITCODE -eq 2) {   # RIFE not usable on this GPU/driver: render the in-between frames too (still half size), then upscale
      Log "RIFE unusable -> rendering in-betweens for $k $mode"
      $st0 = $env:STEP; $env:STEP = '1'; & python $CULL "$R\$k\$k.blend" $mode *>> "$R\$k\run_cull_$mode.log"; $env:STEP = $st0
      & python (Join-Path (Split-Path $CULL) 'fast_post.py') $fdir $wh *>> "$R\$k\run_cull_$mode.log"
    }
    Log "fast_post $k $mode exit $LASTEXITCODE"
    # quality gate: each shot vs one real full-quality frame; shots below MIN_SSIM are re-rendered the normal way
    & python (Join-Path (Split-Path $CULL) 'qc_fast.py') "$R\$k\$k.blend" $mode "$R\$k\$(if ($land) { 'frames_land' } else { 'frames' })" *>> "$R\$k\run_cull_$mode.log"
    Log "qc_fast $k $mode exit $LASTEXITCODE (report: $k\qc_fast_$mode.txt)"
  }
  Log "run_cull $k $mode exit $LASTEXITCODE (details: $k\run_cull_$mode.log)"
  $fd = if ($land) { 'frames_land' } else { 'frames' }
  $need = [math]::Floor($aud * 24) - 12
  $have = @(Get-ChildItem "$R\$k\$fd" -Filter *.png -ErrorAction SilentlyContinue | Where-Object { $_.Length -gt 0 }).Count
  if ($have -lt $need) { Log "FAILED $k $mode (only $have of $need frames rendered, Blender exit $LASTEXITCODE - see render_$mode.log) - rerun to resume"; return $null }
  $ass = if ($land) { 'captions_horizontal.ass' } else { 'captions_vertical.ass' }
  ffmpeg -hide_banner -loglevel error -y -framerate 24 -i "$fd\f_%04d.png" -i audio.flac -vf "noise=alls=6:allf=t,vignette=angle=PI/4.5,ass=${ass}:fontsdir=." -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -shortest $out
  $d = DurV $out
  if ([math]::Abs($d - $aud) -lt 0.6) { Remove-Item "$R\$k\$fd" -Recurse -Force -Confirm:$false; Log "ok $k $mode $([math]::Round($d,1)) s" ; return $out }
  Log "FAILED $k $mode (video $d s vs audio $aud s) - frames kept, rerun START_RENDER.bat to resume"; return $null
}
function Concat($files, $dest) {
  if ((Test-Path $dest) -and (Get-Item $dest).Length -gt 1MB) { Log "skip $(Split-Path $dest -Leaf) (exists)"; return }
  if ($files -contains $null -or $files.Count -eq 0) { Log "NOT MADE $(Split-Path $dest -Leaf) (missing input)"; return }
  $lst = "$TMP\list.txt"; ($files | % { "file '$($_.Replace('\','/'))'" }) | Set-Content $lst -Encoding ascii
  ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i $lst -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 $dest
  Log "made $(Split-Path $dest -Leaf) $([math]::Round((Dur $dest),1)) s"
}

Log "=== START ==="
# S2 rebuild with the fixed code (a61f94f) if last night's queue did not finish
$S2ST = "$R\s2d_status.txt"
if (-not ((Test-Path $S2ST) -and (Select-String $S2ST -Pattern 'S2D DONE' -Quiet))) {
  Copy-Item "E:\BLOCK STORY\HORROR_V2_dl\fix_s2d\film_307s2.py" "$R\eng\build\film_307s2.py" -Force
  Set-Location $R
  foreach ($k in 'h307e', 'h307f', 'h307g', 'h307h') {
    Log "rebuild $k"
    & $BL -b --factory-startup --python-exit-code 1 -P "$R\eng\build\film_307s2.py" -- $k *> "$R\$k\build_log.txt"
    if ($LASTEXITCODE -ne 0) { $SKIP += $k; Log "BUILD FAILED $k - skipped" }
    Remove-Item "$R\$k\frames", "$R\$k\frames_land" -Recurse -Force -EA SilentlyContinue
  }
  "S2D DONE (by render_all) $(Get-Date -Format T)" | Out-File $S2ST -Append
}
# --- 3:07 season 2 ---
$n = 5
foreach ($k in 'h307e', 'h307f', 'h307g', 'h307h') {
  if ($SKIP -contains $k) { Log "SKIPPED $k (QC)"; $n++; continue }
  $v = Do-Key $k 'full1080'
  if ($v) { $dst = "$O307\307_part$n.mp4"; if (-not (Test-Path $dst)) { Copy-Item $v $dst }; Log "final $dst" }
  $n++
}
$l = @(); foreach ($k in 'h307e', 'h307f', 'h307g', 'h307h') { if ($SKIP -notcontains $k) { $l += (Do-Key $k 'land1080') } }
Concat $l "$O307\307_s2_full_16x9.mp4"

# --- The Babysitter Rules (hook bsiN + part) ---
$pairs = @(@('bsi1', 'bsa'), @('bsi2', 'bsb'), @('bsi3', 'bsc'), @('bsi4', 'bsd'))
$i = 1
foreach ($p in $pairs) {
  if ($SKIP -contains $p[0] -or $SKIP -contains $p[1]) { Log "SKIPPED bs_part$i (QC)"; $i++; continue }
  $a = Do-Key $p[0] 'full1080'; $b = Do-Key $p[1] 'full1080'
  Concat @($a, $b) "$OBS\bs_part$i.mp4"; $i++
}
$l = @(); foreach ($k in 'bsi1', 'bsa', 'bsb', 'bsc', 'bsd') { if ($SKIP -notcontains $k) { $l += (Do-Key $k 'land1080') } }
Concat $l "$OBS\bs_full_16x9.mp4"

Log "=== DONE === files:"
Get-ChildItem $O307, $OBS -Filter *.mp4 | % { Log ("  {0}  {1:N1} s  {2:N0} MB" -f $_.FullName, (Dur $_.FullName), ($_.Length / 1MB)) }

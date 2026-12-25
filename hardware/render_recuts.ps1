# The two re-cuts, run now. No waiting on the dead 4K batch.
#
# ORDER MATTERS, and not the way the first version had it. That one did
# each film at 1080p then 4K before moving to the next, so a 4K failure
# on part nine would have taken the contents fix down with it - and 4K
# is exactly what ran out of memory at 22:56. So:
#
#   1  both re-cuts at 1080p        the actual content fixes
#   2  delivery pack + index        while specs.js still holds contents
#   3  both at 4K, concurrency 3    a bonus; failure here costs nothing
#   4  spec, index, captions        always runs
#
# Part nine must still precede the contents film: the contents film
# names sidetwo_v3.mp4 on screen.
#
# Nothing is replaced. sidetwo.mp4, sidetwo_v2.mp4, contents.mp4 and
# contents_4k.mp4 all stay under their own names.

$HW   = 'C:\Users\willa\Hologram01\ESP-FLY\hardware'
$OUT  = Join-Path $HW 'video\comic'
$LOGS = Join-Path $OUT '_4k_logs'
$LOG  = Join-Path $LOGS 'recuts.log'

function Write-Log($msg) {
    Add-Content -Path $LOG -Encoding utf8 -Value ('{0}  {1}' -f (Get-Date -Format 'HH:mm:ss'), $msg)
}

function Run-Step($name, $scale, $conc, $argv) {
    $env:COMIC_SCALE = $scale
    $env:COMIC_CONCURRENCY = $conc
    $o = Join-Path $LOGS "recut_$name.log"
    $e = Join-Path $LOGS "recut_$name.err.log"
    $t0 = Get-Date
    $p = Start-Process -FilePath 'python' -ArgumentList $argv -WorkingDirectory $HW -NoNewWindow -Wait -PassThru -RedirectStandardOutput $o -RedirectStandardError $e
    $m = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    Write-Log ("{0,-16} exit {1} in {2} min" -f $name, $p.ExitCode, $m)
    return $p.ExitCode
}

Write-Log '================ RE-CUTS: START ================'

# ---- 1. the content fixes, at 1080p ---------------------------------
$a = Run-Step 'sidetwo_1080' '1' '8' @('-u','build_comic.py','sidetwo','--suffix=_v3')
if ($a -ne 0 -or -not (Test-Path (Join-Path $OUT 'sidetwo_v3.mp4'))) {
    Write-Log 'part nine FAILED - stopping. The contents film names its file, so it cannot go first. Nothing changed.'
    exit 1
}
$b = Run-Step 'contents_1080' '1' '8' @('-u','build_comic.py','contents','--suffix=_v2')
$contentsOk = ($b -eq 0 -and (Test-Path (Join-Path $OUT 'contents_v2.mp4')))
if (-not $contentsOk) { Write-Log 'the contents film FAILED - part nine still lands on its own' }

# ---- 2. paperwork, while specs.js still holds the contents film -----
if ($contentsOk) { Run-Step 'delivery_pack' '1' '8' @('-u','update_contents_delivery.py') | Out-Null }
Run-Step 'point_sidetwo' '1' '8' @('-u','point_index.py','sidetwo') | Out-Null
if ($contentsOk) { Run-Step 'point_contents' '1' '8' @('-u','point_index.py','contents') | Out-Null }
Write-Log 'content fixes are in - everything from here is a bonus'

# ---- 3. 4K, quietly, at a concurrency this machine can carry --------
# Eight is what ran out of memory last night. Three leaves room.
Run-Step 'sidetwo_4k' '2' '3' @('-u','build_comic.py','sidetwo','--suffix=_v3_4k') | Out-Null
if ($contentsOk) { Run-Step 'contents_4k' '2' '3' @('-u','build_comic.py','contents','--suffix=_v2_4k') | Out-Null }

# ---- 4. always ------------------------------------------------------
$ids = Get-Content (Join-Path $HW 'comic_all_ids.txt')
Run-Step 'restore_spec' '1' '8' (@('-u','build_comic.py') + $ids + @('--no-render')) | Out-Null
Run-Step 'index'        '1' '8' @('-u','make_comic_index.py')                        | Out-Null
Run-Step 'captions'     '1' '8' @('-u','make_captions.py')                           | Out-Null

Write-Log '================ RE-CUTS: DONE ================'

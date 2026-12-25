# 19 Dec 2026 - the SIDE ORDER re-cut.
#
# What changed in make_comic.py: the machine runs the BOTTOM side first,
# on a bare flat board, then the top. Four statements said top-only and
# are now false; why_by_hand lost its "side one is not flat" reason,
# which bottom-first makes untrue, leaving the paste as the one real
# blocker - which is still true, SAC305 is still not bought.
#
# Nothing is replaced. sidetwo_v3.mp4 and contents_v2.mp4 stay.
# New names: sidetwo_v4.mp4, contents_v3.mp4.
#
# ORDER: part nine FIRST. toc_p9 prints "sidetwo_v4.mp4" on screen, so
# the contents film is only honest once that file exists.
#
#   1  both re-cuts at 1080p        the content fix - this is the deliverable
#   2  delivery pack + index        while specs.js still holds contents
#   3  both at 4K, concurrency 3    bonus; failure here costs nothing
#   4  spec, index, captions        always runs

$HW   = 'C:\Users\willa\Hologram01\ESP-FLY\hardware'
$OUT  = Join-Path $HW 'video\comic'
$LOGS = Join-Path $OUT '_4k_logs'
$LOG  = Join-Path $LOGS 'sideorder.log'

function Write-Log($msg) {
    Add-Content -Path $LOG -Encoding utf8 -Value ('{0}  {1}' -f (Get-Date -Format 'HH:mm:ss'), $msg)
}

function Run-Step($name, $scale, $conc, $argv) {
    $env:COMIC_SCALE = $scale
    $env:COMIC_CONCURRENCY = $conc
    $o = Join-Path $LOGS "so_$name.log"
    $e = Join-Path $LOGS "so_$name.err.log"
    $t0 = Get-Date
    $p = Start-Process -FilePath 'python' -ArgumentList $argv -WorkingDirectory $HW -NoNewWindow -Wait -PassThru -RedirectStandardOutput $o -RedirectStandardError $e
    $m = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    Write-Log ("{0,-16} exit {1} in {2} min" -f $name, $p.ExitCode, $m)
    return $p.ExitCode
}

Write-Log '============ SIDE ORDER RE-CUT: START ============'

# ---- 1. the content fix, at 1080p -----------------------------------
$a = Run-Step 'sidetwo_1080' '1' '8' @('-u','build_comic.py','sidetwo','--suffix=_v4')
if ($a -ne 0 -or -not (Test-Path (Join-Path $OUT 'sidetwo_v4.mp4'))) {
    Write-Log 'part nine FAILED - stopping. The contents film names sidetwo_v4.mp4, so it cannot go first. Nothing changed.'
    exit 1
}
$b = Run-Step 'contents_1080' '1' '8' @('-u','build_comic.py','contents','--suffix=_v3')
$contentsOk = ($b -eq 0 -and (Test-Path (Join-Path $OUT 'contents_v3.mp4')))
if (-not $contentsOk) { Write-Log 'the contents film FAILED - part nine still lands on its own' }

# ---- 2. paperwork, while specs.js still holds the contents film -----
if ($contentsOk) { Run-Step 'delivery_pack' '1' '8' @('-u','update_contents_delivery.py') | Out-Null }
Run-Step 'point_sidetwo' '1' '8' @('-u','point_index.py','sidetwo') | Out-Null
if ($contentsOk) { Run-Step 'point_contents' '1' '8' @('-u','point_index.py','contents') | Out-Null }
Write-Log 'content fix is in - everything from here is a bonus'

# ---- 3. 4K, at a concurrency this machine carries -------------------
Run-Step 'sidetwo_4k' '2' '3' @('-u','build_comic.py','sidetwo','--suffix=_v4_4k') | Out-Null
if ($contentsOk) { Run-Step 'contents_4k' '2' '3' @('-u','build_comic.py','contents','--suffix=_v3_4k') | Out-Null }

# ---- 4. always ------------------------------------------------------
$ids = Get-Content (Join-Path $HW 'comic_all_ids.txt')
Run-Step 'restore_spec' '1' '8' (@('-u','build_comic.py') + $ids + @('--no-render')) | Out-Null
Run-Step 'index'        '1' '8' @('-u','make_comic_index.py')                        | Out-Null
Run-Step 'captions'     '1' '8' @('-u','make_captions.py')                           | Out-Null

Write-Log '============ SIDE ORDER RE-CUT: DONE ============'

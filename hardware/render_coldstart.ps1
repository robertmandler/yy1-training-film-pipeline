# 19 Dec - part ONE re-cut, plus the 4K pass the stopped chain owed.
#
# WHY THIS EXISTS: board_map - the orientation panel, the first thing a
# viewer is told about which side is which - is in coldstart, NOT in
# sidetwo. Its caption read "TOP - the machine does this side. BOTTOM -
# you do by hand." The source was fixed at 09:54; the film was not.
#
# The 4K pass for part nine was stopped at 752/13314 to put this first.
# Content before bonus, same rule the last chain used.
#
# Nothing is replaced. coldstart_v4.mp4 stays.

$HW   = 'C:\Users\willa\Hologram01\ESP-FLY\hardware'
$OUT  = Join-Path $HW 'video\comic'
$LOGS = Join-Path $OUT '_4k_logs'
$LOG  = Join-Path $LOGS 'coldstart.log'

function Write-Log($msg) {
    Add-Content -Path $LOG -Encoding utf8 -Value ('{0}  {1}' -f (Get-Date -Format 'HH:mm:ss'), $msg)
}
function Run-Step($name, $scale, $conc, $argv) {
    $env:COMIC_SCALE = $scale
    $env:COMIC_CONCURRENCY = $conc
    $o = Join-Path $LOGS "cs_$name.log"
    $e = Join-Path $LOGS "cs_$name.err.log"
    $t0 = Get-Date
    $p = Start-Process -FilePath 'python' -ArgumentList $argv -WorkingDirectory $HW -NoNewWindow -Wait -PassThru -RedirectStandardOutput $o -RedirectStandardError $e
    $m = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    Write-Log ("{0,-16} exit {1} in {2} min" -f $name, $p.ExitCode, $m)
    return $p.ExitCode
}

Write-Log '========== PART ONE RE-CUT: START =========='

$a = Run-Step 'coldstart_1080' '1' '8' @('-u','build_comic.py','coldstart','--suffix=_v5')
if ($a -eq 0 -and (Test-Path (Join-Path $OUT 'coldstart_v5.mp4'))) {
    Run-Step 'point_coldstart' '1' '8' @('-u','point_index.py','coldstart') | Out-Null
    Write-Log 'PART ONE IS IN - all three content fixes now on disk'
} else {
    Write-Log 'part one FAILED - parts nine and contents are unaffected and still good'
}

# ---- 4K, the bonus the last chain did not get to --------------------
Run-Step 'coldstart_4k' '2' '3' @('-u','build_comic.py','coldstart','--suffix=_v5_4k') | Out-Null
Run-Step 'sidetwo_4k'   '2' '3' @('-u','build_comic.py','sidetwo',  '--suffix=_v4_4k') | Out-Null
Run-Step 'contents_4k'  '2' '3' @('-u','build_comic.py','contents', '--suffix=_v3_4k') | Out-Null

# ---- always ---------------------------------------------------------
$ids = Get-Content (Join-Path $HW 'comic_all_ids.txt')
Run-Step 'restore_spec' '1' '8' (@('-u','build_comic.py') + $ids + @('--no-render')) | Out-Null
Run-Step 'index'        '1' '8' @('-u','make_comic_index.py')                        | Out-Null
Run-Step 'captions'     '1' '8' @('-u','make_captions.py')                           | Out-Null

Write-Log '========== PART ONE RE-CUT: DONE =========='

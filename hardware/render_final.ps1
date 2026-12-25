# 19 Dec - the corrected part one, and the contents film that names it.
#
# coldstart_v5.mp4 is a BAD RENDER, kept but never used: its board_map
# asserted bottom-first as present procedure, which contradicts part
# seven (pastes the top) and part eight (loads YY1_TOP.csv). v6 says
# the capability and names bottom-first as the planned order instead.
#
# contents must follow part one: toc_p1 prints coldstart_v6.mp4 on screen.
#
# 1080p ONLY. 4K comes later; it must not hold up the post.

$HW   = 'C:\Users\willa\Hologram01\ESP-FLY\hardware'
$OUT  = Join-Path $HW 'video\comic'
$LOGS = Join-Path $OUT '_4k_logs'
$LOG  = Join-Path $LOGS 'final.log'

function Write-Log($msg) {
    Add-Content -Path $LOG -Encoding utf8 -Value ('{0}  {1}' -f (Get-Date -Format 'HH:mm:ss'), $msg)
}
function Run-Step($name, $scale, $conc, $argv) {
    $env:COMIC_SCALE = $scale
    $env:COMIC_CONCURRENCY = $conc
    $o = Join-Path $LOGS "fin_$name.log"
    $e = Join-Path $LOGS "fin_$name.err.log"
    $t0 = Get-Date
    $p = Start-Process -FilePath 'python' -ArgumentList $argv -WorkingDirectory $HW -NoNewWindow -Wait -PassThru -RedirectStandardOutput $o -RedirectStandardError $e
    $m = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    Write-Log ("{0,-16} exit {1} in {2} min" -f $name, $p.ExitCode, $m)
    return $p.ExitCode
}

Write-Log '========== FINAL CUT: START =========='

$a = Run-Step 'coldstart_1080' '1' '8' @('-u','build_comic.py','coldstart','--suffix=_v6')
if ($a -ne 0 -or -not (Test-Path (Join-Path $OUT 'coldstart_v6.mp4'))) {
    Write-Log 'part one FAILED - stopping. contents names coldstart_v6.mp4, so it cannot go first.'
    exit 1
}
$b = Run-Step 'contents_1080' '1' '8' @('-u','build_comic.py','contents','--suffix=_v4')
$ok = ($b -eq 0 -and (Test-Path (Join-Path $OUT 'contents_v4.mp4')))

if ($ok) {
    Run-Step 'delivery_pack'   '1' '8' @('-u','update_contents_delivery.py') | Out-Null
    Run-Step 'point_coldstart' '1' '8' @('-u','point_index.py','coldstart')  | Out-Null
    Run-Step 'point_contents'  '1' '8' @('-u','point_index.py','contents')   | Out-Null
    Write-Log 'ALL FOUR AGREE - ready to post'
} else {
    Write-Log 'contents FAILED - do not post, part one and the master disagree'
}

$ids = Get-Content (Join-Path $HW 'comic_all_ids.txt')
Run-Step 'restore_spec' '1' '8' (@('-u','build_comic.py') + $ids + @('--no-render')) | Out-Null
Run-Step 'index'        '1' '8' @('-u','make_comic_index.py')                        | Out-Null
Run-Step 'captions'     '1' '8' @('-u','make_captions.py')                           | Out-Null

Write-Log '========== FINAL CUT: DONE =========='

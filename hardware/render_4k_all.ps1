# ---------------------------------------------------------------------
# Take the whole comic programme to 4K.
#
# Written 17 Dec 2026 for a 15:31 start, on Robert's "4k them all".
# Run by the scheduled task  ESPFLY-4K-ALL  (see RUNBOOK.md).
#
# THE NAMING TRAP THIS SCRIPT EXISTS TO AVOID
# -------------------------------------------
# build_comic.py writes  OUT\<spec id><SUFFIX>.mp4 , and the spec id is
# `lane53`, not `lane53_motion8`. So `--suffix=_4k lane53` would write
# lane53_4k.mp4 - while the index links lane53_motion8.mp4 and looks for
# lane53_motion8_4k.mp4 beside it. The file would be perfect and nothing
# would ever play it. The suffix must therefore carry the whole tail of
# the LIVE cut's name, which differs per film:
#
#     coldstart   -> coldstart_v4.mp4       -> --suffix=_v4_4k
#     calibrate   -> calibrate_v2.mp4       -> --suffix=_v2_4k
#     nozzles     -> nozzles_v3.mp4         -> --suffix=_v3_4k
#     carrier     -> carrier.mp4            -> --suffix=_4k
#     lane53..62  -> lane53_motion8.mp4     -> --suffix=_motion8_4k
#     lane53..62  -> lane53_solo.mp4        -> --solo --suffix=_solo_4k
#
# That mapping was not typed from memory: it was derived by matching
# every spec id in make_comic.py against every file in
# make_comic_index.PARTS, and it came back with nothing unmatched.
#
# ORDER. Most valuable first, so that stopping this early still leaves
# the best of it done. The five films carrying the serif drop-cap defect
# (bare bar where a capital I belongs) come first, because for those the
# re-render is a legibility FIX and the 4K is a bonus.
#
# Each group is its own build_comic.py run. One long process would be
# cheaper by a couple of minutes of webpack start-up per group, and far
# more fragile: a failure in hour twenty would take the rest with it.
# Separate runs mean a failed group is logged and the next one starts.
# ---------------------------------------------------------------------

$HW   = 'C:\Users\willa\Hologram01\ESP-FLY\hardware'
$LOGS = Join-Path $HW 'video\comic\_4k_logs'
New-Item -ItemType Directory -Force -Path $LOGS | Out-Null
$MASTER = Join-Path $LOGS 'master.log'

function Write-Log($msg) {
    $line = '{0}  {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg
    Add-Content -Path $MASTER -Value $line -Encoding utf8
}

# Keep the machine awake for as long as this script runs, and no longer.
# ES_CONTINUOUS (0x80000000) | ES_SYSTEM_REQUIRED (0x00000001). This
# changes no power setting of Robert's: when the process exits, Windows
# drops the request by itself. It does NOT defeat closing the lid.
Add-Type -Namespace Win32 -Name Power -MemberDefinition @'
[DllImport("kernel32.dll", SetLastError = true)]
public static extern uint SetThreadExecutionState(uint esFlags);
'@
# 17 Dec: the first run of this script threw here and carried on without
# the keep-awake. PowerShell parses a hex literal as Int32, so 0x80000001
# becomes -2147483647 - the same bits read as signed - and the [uint32]
# parameter refuses it: "Value was either too large or too small for a
# UInt32." The error is non-terminating, so the script runs on and the
# machine is simply never pinned. Give the value in decimal and cast it,
# so no signed type is ever in the middle.
$ES_CONTINUOUS      = [uint32]2147483648   # 0x80000000
$ES_SYSTEM_REQUIRED = [uint32]1            # 0x00000001
[Win32.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) | Out-Null

$env:COMIC_SCALE       = '2'
$env:COMIC_CONCURRENCY = '8'

$LANES = @('lane53','lane54','lane55','lane56','lane57','lane58',
           'lane59','lane60','lane61','lane62')

# name, suffix, [film ids], extra args
$GROUPS = @(
  # The new appendix first: it is the film Robert asked for today, it
  # is the shortest thing in the list, and putting it first means it
  # is finished and watchable about an hour in rather than a day in.
  @{ n='0 appendix';      s='_4k';         f=@('missingpart');                        x=@() },
  @{ n='1 defective _v2'; s='_v2_4k';      f=@('calibrate','pickheight','makeitfly'); x=@() },
  @{ n='2 defective _v3'; s='_v3_4k';      f=@('nozzles');                            x=@() },
  @{ n='3 defective _4k'; s='_4k';         f=@('runit');                              x=@() },
  @{ n='4 coldstart';     s='_v4_4k';      f=@('coldstart');                          x=@() },
  @{ n='5 plain _4k';     s='_4k';         f=@('carrier','traycheck');                x=@() },
  @{ n='6 rest _v2';      s='_v2_4k';      f=@('reels','pasteboard','sidetwo');       x=@() },
  @{ n='7 lanes';         s='_motion8_4k'; f=$LANES;                                  x=@() },
  @{ n='8 solo lanes';    s='_solo_4k';    f=$LANES;                                  x=@('--solo') }
)

Write-Log '================ 4K ALL: START ================'
Write-Log ('groups: {0}' -f $GROUPS.Count)

$OUT     = Join-Path $HW 'video\comic'
$failed  = @()
$started = Get-Date
foreach ($g in $GROUPS) {
    $tag = ($g.n -replace '[^a-zA-Z0-9]','_')
    $log = Join-Path $LOGS "$tag.log"
    $err = Join-Path $LOGS "$tag.err.log"
    $argv = @('-u','build_comic.py') + $g.f + $g.x + @("--suffix=$($g.s)")
    Write-Log ("START  {0}  ->  {1}" -f $g.n, ($argv -join ' '))
    $t0 = Get-Date
    # Start-Process, not `& python ... *> file`. The call operator routes a
    # native program's stderr through PowerShell's error stream, which wraps
    # every line in a NativeCommandError record and sets $? to false even on
    # a clean exit. Remotion writes its progress to stderr, so that would
    # have turned a day's log into thousands of wrapped records. Exit codes
    # were correct either way - this is about the log being readable at
    # four in the morning by someone who did not write it.
    $proc = Start-Process -FilePath 'python' -ArgumentList $argv `
            -WorkingDirectory $HW -NoNewWindow -Wait -PassThru `
            -RedirectStandardOutput $log -RedirectStandardError $err
    $code = $proc.ExitCode
    $mins = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)

    # An exit code is not a file on disk. On 17 Dec a render was reported
    # as exit 0 by the shell wrapper around it while having produced
    # nothing at all - a missing image had failed it, and the zero came
    # from the last command in the pipeline rather than from python.
    # Start-Process gives the real exit code, so that particular hole is
    # closed; this asks the stronger question anyway, because the thing
    # we actually want to know is whether the film exists.
    $want = $g.f | ForEach-Object { Join-Path $OUT ($_ + $g.s + '.mp4') }
    $gone = @($want | Where-Object { -not (Test-Path $_) })

    if ($code -eq 0 -and $gone.Count -eq 0) {
        Write-Log ("OK     {0}  in {1} min  ({2} file(s))" -f $g.n, $mins, $g.f.Count)
    } elseif ($code -eq 0) {
        $failed += $g.n
        Write-Log ("WRONG  {0}  exit 0 after {1} min but {2} file(s) MISSING: {3}" -f `
                   $g.n, $mins, $gone.Count, (($gone | Split-Path -Leaf) -join ', '))
    } else {
        $failed += $g.n
        Write-Log ("FAILED {0}  exit {1} after {2} min - see {3}" -f $g.n, $code, $mins, $err)
    }
}

# Leave the bench tidy for whoever opens it next:
#   - specs.js back to the FULL programme, not just the last group. The
#     last run left it holding ten solo lane films, and make_captions.py
#     reads specs.js, so captions would otherwise cover only those.
#   - the index and the player, which pick up a *_4k.mp4 automatically.
#   - captions last, because they check themselves against the films on
#     disk and that check is only meaningful once the films are there.
function Run-Tail($name, $argv) {
    $o = Join-Path $LOGS "$name.log"; $e = Join-Path $LOGS "$name.err.log"
    $p = Start-Process -FilePath 'python' -ArgumentList $argv `
         -WorkingDirectory $HW -NoNewWindow -Wait -PassThru `
         -RedirectStandardOutput $o -RedirectStandardError $e
    Write-Log ("{0} exit {1}" -f $name, $p.ExitCode)
}
Write-Log 'restoring the full spec'
Run-Tail '9_restore_spec' (@('-u','build_comic.py') + (Get-Content (Join-Path $HW 'comic_all_ids.txt')) + @('--no-render'))
Write-Log 'regenerating index and player'
Run-Tail '9_index'    @('-u','make_comic_index.py')
Write-Log 'regenerating captions'
Run-Tail '9_captions' @('-u','make_captions.py')

$tot = [math]::Round(((Get-Date) - $started).TotalHours, 2)
if ($failed.Count -eq 0) {
    Write-Log 'ALL GROUPS OK - every film asked for is on disk'
} else {
    Write-Log ("{0} GROUP(S) DID NOT PRODUCE THEIR FILMS: {1}" -f $failed.Count, ($failed -join '; '))
    Write-Log 'read the matching .err.log in this folder'
}
Write-Log ("================ 4K ALL: DONE in {0} h ================" -f $tot)

# Release the keep-awake explicitly rather than relying on process exit.
[Win32.Power]::SetThreadExecutionState($ES_CONTINUOUS) | Out-Null

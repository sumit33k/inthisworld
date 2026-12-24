# make_parts.ps1 - the sound parts of the full film (shots 11-84), made with the earshot CLI into sound/parts/.
# The hook parts (music box notes, pad, wind, card sounds) were made before; this adds the rest.
$e = if ($env:EARSHOT) { $env:EARSHOT } else { 'earshot' }   # the earshot CLI (or set EARSHOT to its path)
$P = Join-Path (Split-Path $PSScriptRoot -Parent) 'sound\parts'
$log = Join-Path $P '_make.log'
function Make-Part($name, $want, [string[]]$opts) {
    $out = Join-Path $P "$name.wav"
    $r = & $e make $want -o $out @opts 2>&1 | Out-String
    Add-Content $log "== $name : $want $($opts -join ' ')`n$r"
}
Remove-Item $log -ErrorAction SilentlyContinue
# knocks
Make-Part 'knock_wood' 'one knuckle knock on a wooden door' @('--sound', 'door/knock', '--n', '3', '--events', '1')
Make-Part 'knock_soft' 'a small soft knock low on a wooden door' @('--sound', 'knock/soft', '--n', '3')
Make-Part 'knock_glass' 'a fingernail knocking on a frosty glass window' @('--sound', 'glass/knock')
# heart, drone, tension
Make-Part 'heart' 'a heartbeat, a low lub-dub' @('--sound', 'heartbeat/pulse', '--no-loop')
Make-Part 'heart_close' 'a heart beating up close' @('--sound', 'heart/beat')
Make-Part 'drone' 'a dark low synthesizer drone' @('--sound', 'drone/dark', '--dur', '60')
# house at night
Make-Part 'phone_buzz' 'a phone vibrating on a mattress' @('--sound', 'phone/vibrate')
Make-Part 'roof_scratch' 'long claws scratching slowly across wooden roof shingles' @('--dur', '1.6')
Make-Part 'power_down' 'an electric hum cutting out as the power fails, a click' @()
Make-Part 'lock' 'a key turned in a door lock' @('--sound', 'lock/key')
Make-Part 'rustle' 'a blanket rustling as someone pulls it over their head' @('--sound', 'cloth/rustle')
Make-Part 'clock_tick' 'one tick of a mechanical clock' @('--sound', 'clock/tick')
Make-Part 'clock_loop' 'a mechanical clock ticking' @('--sound', 'clock/ticktock', '--dur', '12')
Make-Part 'wind_window' 'wind howling through a gap in a window' @('--sound', 'wind/window', '--dur', '60')
Make-Part 'wind_gale' 'a winter gale blowing snow through an open door' @('--sound', 'wind/gale', '--dur', '40')
Make-Part 'door_open' 'a wooden front door creaking open with a latch click' @('--sound', 'door/open')
Make-Part 'run_floor' 'a child running fast on a wooden floor' @('--sound', 'step/floorboard', '--events', '5', '--dur', '0.9')
Make-Part 'run_stairs' 'a child running fast down wooden stairs' @('--sound', 'step/wood', '--events', '7', '--dur', '1.1')
# the creature
Make-Part 'snow_step' 'a heavy footstep in fresh snow' @('--sound', 'step/powder', '--n', '3')
Make-Part 'creak' 'a tree branch creaking as it bends slowly' @('--dur', '1.4', '--n', '3')
Make-Part 'boom_wide' 'a wide low impact' @('--sound', 'boom/wide')
Make-Part 'boom_deep' 'a deep heavy thud with a short swell into it' @('--sound', 'boom/deep')
Make-Part 'whoosh_deep' 'a deep low whoosh' @('--sound', 'whoosh/deep')
Make-Part 'whoosh_soft' 'a soft short whoosh' @('--sound', 'whoosh/soft', '--n', '3')
# world-building (school, bathroom, Grandma, Krampus)
Make-Part 'school_amb' 'a school hallway, distant kids chatter and lockers' @('--dur', '12')
Make-Part 'fire' 'a fireplace crackling softly' @('--dur', '20')
Make-Part 'chain' 'a metal chain rattled' @('--sound', 'chain/rattle')
Make-Part 'sack' 'a heavy sack dropped' @('--sound', 'drop/sack')
Make-Part 'locker' 'a metal school locker door closing' @()
# the ending: felt piano notes
foreach ($n in 'A2', 'E3', 'F2', 'C3', 'G2', 'A3', 'C4', 'E4', 'F3', 'G3', 'B3', 'D4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F4', 'Gs3') {
    Make-Part "fp_$n" 'a soft felt piano note' @('--sound', 'note/felt_piano', '--pitch', $n.Replace('s', '#'))
}
Add-Content $log 'ALL DONE'

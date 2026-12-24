"""mix_full.py - the sound of the whole film (0-140 s), built like mix_hook.py from earshot parts in sound/parts/.

Music: our music-box lullaby (A minor) for the world (0-33 s), a dark drone from the Skinwalker card on, the lullaby
again slow and far away in the flashbacks and on the red cap, a heartbeat from the first knock on that speeds up
with the chase. Everything drops out after "I answer anyway." (120.92 s) and stays silent through "Dad?"; soft felt piano carries the ending.
Effects come from what the picture does (frames from the shot scripts: t = (frame - 1) / 30). Music and ambience
duck under the voice. Master -14 LUFS. Writes sound/full_mix.wav (+ full_raw.wav).
"""
import csv
import os
import random
import subprocess

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'sound', 'parts')
FF = os.environ.get('FFMPEG', 'ffmpeg')
SR = 48000
END = 140.0
N = int(END * SR) + SR


def read(name):
    path = name if os.path.isabs(name) else os.path.join(P, name + '.wav')
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def db(x):
    return 10 ** (x / 20)


def fr(f):
    return (f - 1) / 30


def shot_starts():
    with open(os.path.join(ROOT, 'voice', 'shots.tsv'), encoding='utf-8') as f:
        return {int(r['shot']): float(r['start']) for r in csv.DictReader(f, delimiter='\t')}


ST = shot_starts()


def f0(n):
    return int(round(ST[n] * 30)) + 1


def put(track, x, t, gain_db=0.0, pan=0.0, fade_in=0.0, fade_out=0.0):
    i = int(round(t * SR))
    if i < 0:
        x, i = x[-i:], 0
    x = x[:max(0, track.shape[1] - i)] * db(gain_db)
    if len(x) == 0:
        return
    x = x.copy()
    if fade_in:
        k = min(len(x), int(fade_in * SR))
        x[:k] *= np.linspace(0, 1, k)
    if fade_out:
        k = min(len(x), int(fade_out * SR))
        x[-k:] *= np.linspace(1, 0, k)
    lg, rg = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    track[0, i:i + len(x)] += x * lg * np.sqrt(2)
    track[1, i:i + len(x)] += x * rg * np.sqrt(2)


def peak(x):
    return int(np.argmax(np.abs(x)))


def hit(track, x, t, gain_db=0.0, pan=0.0, pre=0.04, post=None):
    """Place a one-shot so its loudest moment lands on t (trimmed to pre..post seconds around it)."""
    p = peak(x)
    a = max(0, p - int(pre * SR))
    b = len(x) if post is None else min(len(x), p + int(post * SR))
    seg = x[a:b].copy()
    k = min(len(seg), int(0.004 * SR))
    seg[:k] *= np.linspace(0, 1, k)
    put(track, seg, t - (p - a) / SR, gain_db, pan, fade_out=0.03 if post else 0.0)


def pitch(x, semis):
    """Resample: lower = slower and darker (one-shots only)."""
    r = 2 ** (semis / 12)
    n = int(len(x) / r)
    return np.interp(np.arange(n) * r, np.arange(len(x)), x).astype(np.float32)


def loop(x, dur, xf=0.5):
    """Repeat x with crossfades to at least dur seconds."""
    n, k = int(dur * SR), int(xf * SR)
    out = np.zeros(n + len(x), np.float32)
    i = 0
    ramp_in, ramp_out = np.linspace(0, 1, k), np.linspace(1, 0, k)
    while i < n:
        seg = x.copy()
        seg[:k] *= ramp_in
        seg[-k:] *= ramp_out
        out[i:i + len(seg)] += seg
        i += len(seg) - k
    return out[:n]


def bed(track, x, a, b, gain_db, fade=0.4, pan=0.0):
    seg = loop(x, b - a + 0.1) if len(x) < (b - a + 0.1) * SR else x[:int((b - a + 0.1) * SR)]
    seg = seg[:int((b - a) * SR)]
    put(track, seg, a, gain_db, pan, fade_in=fade, fade_out=fade)


def reverb(x, secs=1.8, wet=0.35, seed=3):
    rng = np.random.default_rng(seed)
    n = int(secs * SR)
    ir = rng.standard_normal(n).astype(np.float32) * np.exp(-np.linspace(0, 7, n)).astype(np.float32)
    ir /= np.sqrt((ir ** 2).sum())
    m = len(x) + n
    L = 1 << (m - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[:m].astype(np.float32)
    out = np.pad(x, (0, n)) * (1 - wet) + y * wet * 0.6
    return out


def envelope(points):
    """Gain curve in dB from [(t, dB), ...] (linear in dB between points) -> linear gain per sample."""
    t = np.arange(N) / SR
    ts, vs = zip(*points)
    return db(np.interp(t, ts, vs)).astype(np.float32)


# ---------------------------------------------------------------- music
BARS = [['A4', 'C5', 'E5', 'A5', 'E5', 'C5', 'A4', 'C5'], ['A4', 'C5', 'E5', 'G5', 'E5', 'C5', 'A4', 'C5'],
        ['A4', 'C5', 'F5', 'A5', 'F5', 'C5', 'A4', 'C5'], ['Gs4', 'B4', 'E5', 'B4', 'Gs4', 'B4', 'E5', 'D5'],
        ['A4', 'C5', 'E5', 'A5', 'E5', 'C5', 'A4', 'C5'], ['D5', 'F5', 'A5', 'F5', 'D5', 'A4', 'D5', 'F5'],
        ['Gs4', 'B4', 'E5', 'D5', 'B4', 'Gs4', 'B4', 'E5']]
BASS = ['A3', 'A3', 'F3', 'E3', 'A3', 'D4', 'E3']          # one octave down when played


def music_box(music, notes, t0, t_end, step=0.3, gain=0.0, bars=BARS, rnd=None, detune=0.0):
    rnd = rnd or random.Random(7)
    t = t0
    for bar in bars:
        for k, nt in enumerate(bar):
            if t >= t_end:
                return t
            g = -6.0 if k == 0 else (-10.0 if k % 2 == 0 else -12.5)
            x = notes[nt] if not detune else pitch(notes[nt], detune)
            put(music, x, t + rnd.uniform(-0.008, 0.008), g + gain + rnd.uniform(-1, 1), pan=0.35 * (1 if k % 2 else -1))
            t += step
    return t


def main():
    rnd = random.Random(7)
    music, sfx, amb, heart, drone_t, piano = (np.zeros((2, N), np.float32) for _ in range(6))
    notes = {k: read(f'mb_{k}') for k in ('A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'Gs4')}
    fp = {k: read(f'fp_{k}') for k in ('E3', 'F2', 'C3', 'G2', 'A3', 'C4', 'E4', 'F3', 'G3', 'B3', 'D4', 'G4', 'A4', 'B4',
                                       'C5', 'D5', 'E5', 'F4', 'Gs3')}
    fp['A2'] = pitch(fp['A3'], -12)
    fp['E2'] = pitch(fp['E3'], -12)
    fp['D3'] = pitch(fp['D4'], -12)

    # ---- 0-33.03: the music-box lullaby twice (the first pass is note for note the hook's), pad, bass on pass 2
    t = music_box(music, notes, 0.05, 33.03, rnd=rnd)
    t = music_box(music, notes, t, 33.03, rnd=rnd)
    for b, nt in enumerate(BASS):                                  # pass 2 (shots 11-20): a soft felt-piano bass
        tb = 16.85 + b * 2.4
        if tb < 32.6:
            put(music, fp[nt[:-1] + str(int(nt[-1]) - 1)] if nt[:-1] + str(int(nt[-1]) - 1) in fp else pitch(fp[nt], -12),
                tb, -15.0)
    pad = read('pad_A3')
    bed(music, pad, 0.0, 33.10, -16.0, fade=0.12)
    cut = int(33.03 * SR)                                         # the dark card: the lullaby stops dead
    k = int(0.12 * SR)
    music[:, cut:cut + k] *= np.linspace(1, 0, k)
    music[:, cut + k:] = 0.0

    # ---- flashbacks and memories: the lullaby slow, a semitone down, far away
    mem = np.zeros((2, N), np.float32)
    music_box(mem, notes, ST[25] + 0.1, ST[29] - 0.6, step=0.55, gain=-3.0, bars=BARS[:2], rnd=rnd, detune=-1)
    music_box(mem, notes, ST[64] + 0.3, ST[67] - 0.2, step=0.5, gain=-4.0, bars=[BARS[0], BARS[2]], rnd=rnd)
    music_box(mem, notes, ST[69], ST[70] - 0.05, step=0.45, gain=-5.0, bars=[BARS[3]], rnd=rnd, detune=-1)
    for ch in range(2):
        mem[ch] = reverb(mem[ch], 2.2, 0.5, seed=ch)[:N]
    music += mem

    # ---- the drone (33.03 -> 122.10) and its gain story
    dr = loop(read('drone'), 92.0, xf=2.0)
    put(drone_t, dr, 33.03, 0.0)
    drone_t *= envelope([(0, -60), (33.03, -60), (34.6, -16), (ST[25] - 0.3, -16), (ST[25] + 0.5, -23), (ST[29], -23),
                         (ST[29] + 0.6, -18), (ST[38], -17), (ST[38] + 0.4, -13), (84.70, -13), (84.80, -40), (85.50, -40),
                         (86.2, -13), (ST[57], -12), (96.6, -12), (96.75, -8), (98.5, -12), (ST[67], -12), (ST[68], -10),
                         (ST[71], -11), (120.90, -7), (120.96, -80), (END, -80)])

    # ---- the piano ending: Am F C G | Am F C(E) | Am, rolled chords, the lullaby's first phrase on top
    chords = [(126.0, ['A2', 'E3', 'A3', 'C4', 'E4']), (128.4, ['F2', 'C3', 'F3', 'A3', 'C4']),
              (130.8, ['C3', 'G3', 'C4', 'E4', 'G4']), (133.2, ['G2', 'D3', 'G3', 'B3', 'D4']),
              (135.6, ['A2', 'E3', 'A3', 'C4', 'E4']), (137.4, ['F2', 'C3', 'F3', 'A3', 'C4']),
              (138.5, ['A2', 'E3', 'A3', 'C4', 'E4', 'A4'])]
    for tc, ch in chords:
        for i, nt in enumerate(ch):
            put(piano, fp[nt], tc + i * 0.07, (-9.0 if i == 0 else -13.0) + rnd.uniform(-0.8, 0.8), pan=-0.25 + 0.12 * i)
    for i, nt in enumerate(['A4', 'C5', 'E5', 'D5', 'C5', 'B4', 'A4']):          # goodnight: the lullaby, slow
        put(piano, fp[nt], 134.3 + i * 0.6, -13.5, pan=0.2)
    for ch in range(2):
        piano[ch] = reverb(piano[ch], 2.6, 0.3, seed=10 + ch)[:N]

    # ---- heartbeat (from the first knock on), bpm per stretch
    hb = read('heart')
    hb = hb[max(0, peak(hb) - int(0.05 * SR)):]
    plan = [(60.25, 78.10, 60), (78.10, 84.65, 74), (85.60, 90.22, 92), (90.22, 96.60, 124), (97.80, 107.49, 66),
            (107.49, 115.57, 76), (115.57, 120.90, 96)]
    for a, b, bpm in plan:
        t = a
        while t < b:
            frac = (t - a) / max(0.01, b - a)
            g = -9.0 if bpm < 100 else -7.0
            put(heart, hb, t, g + (3.0 * frac if (a, b) == (115.57, 120.90) else 0.0))
            rate = bpm + ((150 - bpm) * frac if (a, b) == (115.57, 120.90) else 0)
            t += 60.0 / rate
    put(heart, hb, 123.55, -12.0)                                # one beat in the silence after "Dad?"

    # ---- ambience
    wind = read('wind')
    gale = np.roll(read('wind'), int(17.0 * SR))                  # the hook's wind (gale/mountain read as rain or cloth)
    winw = read('wind_window')
    room = read('room_tone')
    for a, b in ((0.0, 1.30), (9.53, 12.29), (13.93, 15.95)):     # the hook's outdoor shots
        seg = wind[int(a * SR):int(b * SR)].copy()
        put(amb, seg, a, -8.0, fade_in=0.08, fade_out=0.08)
    bed(amb, read('school_amb'), ST[11], ST[15], -28.0, fade=0.15)
    fire = read('fire')
    bed(amb, fire, ST[17], ST[18], -22.0, fade=0.1)
    bed(amb, fire, ST[19], ST[21], -22.0, fade=0.1)
    bed(amb, gale, ST[23], ST[24], -12.0, fade=0.15)               # the woods
    bed(amb, winw, ST[24], ST[49], -24.0, fade=0.3)                # inside at night: the wind outside the walls
    bed(amb, room, ST[29], ST[49], -22.0, fade=0.3)
    bed(amb, gale, ST[49], ST[50], -10.0, fade=0.1)                # outside, the second floor
    bed(amb, winw, ST[50], ST[57] - 0.3, -22.0, fade=0.2)
    bed(amb, gale, ST[57] - 0.3, 121.00, -9.0, fade=0.5)           # the open door: wind and snow until "anyway."
    bed(amb, gale, 123.30, ST[81], -20.0, fade=0.8)
    bed(amb, winw, ST[81], ST[84], -26.0, fade=0.3)
    bed(amb, gale, ST[84], END, -17.0, fade=0.6)
    a65 = int(ST[65] * SR)                                       # the match cut and flashback stay quiet
    a67 = int(ST[67] * SR)
    amb[:, a65:a67] *= db(-10)
    a69, a70 = int(ST[69] * SR), int(ST[70] * SR)
    amb[:, a69:a70] *= db(-10)

    # ---- effects
    S = {k: read(k) for k in ('blow', 'slide', 'card_slide', 'flip', 'hit_deep', 'swell_dark', 'shimmer', 'claw_whoosh',
                              'zap', 'spark', 'cut_whoosh', 'hit_short', 'lock', 'rustle', 'clock_tick', 'phone_buzz',
                              'switch_lamp', 'boom_wide', 'boom_deep', 'boom_short', 'whoosh_deep', 'door_open', 'chain',
                              'sack', 'rev_dark', 'suck', 'run_floor', 'run_stairs')}
    for k in ('knock_wood', 'knock_soft', 'knock_glass1', 'snow_step', 'creak', 'floor_creak', 'whoosh_soft', 'sweep'):
        for i in (1, 2, 3):
            S[f'{k}{i}'] = read(f'{k}_{i}')
    cues = [                                                     # the hook
        ('cut_whoosh', 1.30 - 0.30, -12, 0), ('blow', fr(68) - 0.25, -6, 0),
        ('slide', fr(93), -4, -0.2), ('card_slide', fr(93) + 0.25, -6, -0.1), ('slide', fr(93) + 0.55, -9, 0),
        ('flip', fr(130) + 0.13 - 0.15, -4, 0), ('swell_dark', fr(136) - 0.25, -6, 0), ('hit_deep', fr(144) - 0.21, -4, 0),
        ('cut_whoosh', 5.49 - 0.30, -14, 0), ('card_slide', 6.75, -12, 0.2), ('cut_whoosh', 9.53 - 0.30, -12, 0),
        ('slide', fr(291), -6, -0.4), ('slide', fr(313), -6, 0.0), ('slide', fr(335), -6, 0.4), ('shimmer', 12.40, -12, 0),
        ('claw_whoosh', fr(435) - 0.45, -5, 0.3), ('hit_short', fr(435) - 0.18, -6, 0), ('zap', fr(435) - 0.07, -8, 0),
        ('spark', fr(435), -10, 0.1),
    ]
    for k, t, g, pan in cues:
        put(sfx, S[k], t, g, pan)
    # whooshes on the cuts of the world-building part (busy like the format), soft
    for i, n in enumerate((11, 12, 15, 17, 18, 19, 21)):
        hit(sfx, S[f'whoosh_soft{i % 3 + 1}'], ST[n] - 0.02, -17.0, pan=(-0.3, 0.3)[i % 2])
    # 12: Mia's card flips
    ff = f0(12) + 6
    put(sfx, S['flip'], fr(ff) - 0.02, -6, 0)
    put(sfx, S['shimmer'], fr(ff + 5), -15, 0.1)
    # 13: the statue jumps on every flicker of the lights (stone scrape)
    n13 = int(round(ST[14] * 30)) - f0(13)
    for f in [f0(13) + n13 // 4, f0(13) + n13 // 2, f0(13) + 3 * n13 // 4]:
        hit(sfx, pitch(S['sweep2'], -7), fr(f), -9.0, 0.1)
        hit(sfx, S['switch_lamp'], fr(f) - 0.08, -20.0, -0.2)
    # 18: Krampus, the sack, chains
    hit(sfx, S['chain'], ST[18] + 0.25, -14.0, -0.2)
    hit(sfx, S['sack'], ST[18] + 0.85, -8.0, 0.1)
    hit(sfx, S['rustle'], ST[18] + 0.5, -14.0, 0.0)
    hit(sfx, S['chain'], ST[20] + 0.6, -20.0, 0.4)
    # 21: the Skinwalker card
    ff = f0(21) + 8
    put(sfx, S['flip'], fr(ff + 2) - 0.13, -5, 0)
    put(sfx, S['swell_dark'], fr(ff + 6) - 0.25, -5, 0)
    hit(sfx, S['hit_deep'], fr(ff + 6), -3.0)
    hit(sfx, S['shimmer'], ST[22] + 0.3, -18.0)
    hit(sfx, S['creak2'], ST[23] + 0.6, -20.0, -0.3)               # something tall between the trees
    # 27: Dad walks to the door (flashback, muffled by distance)
    hit(sfx, S['door_open'], ST[28] - 0.25, -16.0, 0.2)
    # 29-31: Leo's card
    put(sfx, S['card_slide'], fr(f0(29) + 10) - 0.05, -7, -0.2)
    put(sfx, S['slide'], fr(f0(29) + 14), -11, -0.1)
    put(sfx, S['flip'], fr(f0(30) + 13) - 0.13, -6, 0.1)
    put(sfx, S['swell_dark'], fr(f0(30) + 22) - 0.25, -8, 0)
    hit(sfx, S['boom_deep'], ST[31] + 0.05, -6.0)
    hit(sfx, S['hit_short'], fr(f0(31) + 4), -10.0)
    hit(sfx, S['hit_short'], fr(f0(31) + 13), -8.0)
    # 34-37: the lock, the blanket, the clock
    hit(sfx, S['lock'], fr(f0(34) + 20), -7.0, 0.2)
    hit(sfx, S['rustle'], ST[35] + 0.25, -9.0)
    tick = S['clock_tick']
    t = ST[36]
    while t < ST[38] - 0.1:
        hit(sfx, tick, t, -24.0 if t < ST[37] else -19.0, 0.3)
        t += 1.0
    f37 = f0(37) + int((int(round(ST[38] * 30)) - f0(37)) * 0.55)
    hit(sfx, pitch(tick, -5), fr(f37), -9.0, 0.3)                 # 2:59 -> 3:00
    # 38: three knocks; 39-46: the voices at the door
    for i, f in enumerate((f0(38) + 3, f0(38) + 10, f0(38) + 17)):
        hit(sfx, S[f'knock_wood{i + 1}'], fr(f), -1.0, 0.0)
    hit(sfx, S['phone_buzz'], fr(f0(41) + 8), -7.0, -0.1)
    hit(sfx, S['rev_dark'], ST[44] + 0.02, -12.0)
    hit(sfx, S['floor_creak1'], ST[44] + 0.55, -12.0, 0.2)
    for i, f in enumerate((f0(45) + 8, f0(45) + 16, f0(45) + 24, f0(45) + 36)):
        hit(sfx, S[f'knock_soft{i % 3 + 1}'], fr(f), -3.0, 0.0)
    hit(sfx, S['floor_creak2'], ST[47] + 0.2, -14.0, -0.3)
    for i, f in enumerate((f0(48) + 8, f0(48) + 16, f0(48) + 24)):    # the long finger on the window
        hit(sfx, S[f'knock_glass1{i + 1}'], fr(f), -4.0, -0.2, post=0.45)
    # 50: claws across the roof
    for i, t in enumerate((ST[50] + 0.1, ST[50] + 0.55, ST[50] + 1.0)):
        hit(sfx, pitch(S[f'sweep{i + 1}'], -9), t, -5.0, -0.4 + 0.4 * i)
        hit(sfx, pitch(S[f'floor_creak{i + 1}'], -4), t + 0.1, -12.0, 0.0)
    # 51: the lights go out
    fo = f0(51) + int((int(round(ST[52] * 30)) - f0(51)) * 0.4)
    hit(sfx, pitch(S['switch_lamp'], -6), fr(fo - 1), -8.0, 0.2)
    hit(sfx, S['boom_short'], fr(fo + 1), -14.0)
    # 53-54: the eyes under the bed, his own voice
    fe = f0(53) + 10
    hit(sfx, S['rev_dark'], fr(fe), -9.0)
    hit(sfx, S['hit_short'], fr(fe + 1), -10.0)
    put(sfx, S['whoosh_deep'], ST[54] - 0.1, -12.0)
    # 55-58: the run, the open door
    put(sfx, S['run_floor'], ST[55] + 0.05, -6.0, -0.1)
    put(sfx, S['run_stairs'], ST[56] + 0.02, -5.0, 0.1)
    hit(sfx, S['whoosh_soft2'], ST[56] - 0.02, -12.0)
    put(sfx, S['whoosh_deep'], ST[57] - 0.35, -10.0)              # the gust through the open door
    # 59-63: the reveal
    hit(sfx, S['suck'], 96.60, -12.0)
    hit(sfx, S['boom_wide'], ST[60] + 0.02, -2.0)
    hit(sfx, pitch(S['creak1'], -5), ST[61] + 0.35, -11.0, -0.2)
    hit(sfx, pitch(S['creak3'], -6), ST[62] + 0.3, -10.0, 0.25)
    hit(sfx, pitch(S['creak2'], -4), ST[63] + 0.4, -12.0, 0.0)
    put(sfx, S['cut_whoosh'], ST[65] - 0.30, -15.0)
    # 68: every monster was once a person (three snap cuts)
    a68 = int(round(ST[68] * 30)) + 1
    n68 = int(round(ST[69] * 30)) - a68 + 1
    for i in range(3):
        t = fr(a68 + n68 * i // 3)
        hit(sfx, S['hit_short'], t + 0.01, -9.0, (-0.2, 0.0, 0.2)[i])
    hit(sfx, S['chain'], fr(a68) + 0.15, -18.0, -0.2)
    hit(sfx, S['door_open'], ST[69] + 0.35, -11.0, 0.1)          # Dad opens the door
    for i, f in enumerate((f0(70) + 6, f0(70) + 16, f0(70) + 26)):   # the long finger on the door frame
        hit(sfx, S[f'knock_wood{i + 1}'], fr(f), -3.0, 0.1)
    # 71-74: it steps closer, the claws
    for i, t in enumerate((ST[71] + 0.15, ST[71] + 0.6)):
        hit(sfx, pitch(S[f'snow_step{i + 1}'], -8), t, -3.0, 0.0)
        hit(sfx, S['boom_short'], t + 0.01, -13.0)
    hit(sfx, pitch(S['creak3'], -5), ST[72] + 0.25, -9.0, 0.2)
    put(sfx, S['claw_whoosh'], ST[72] + 0.9, -10.0, 0.2)
    hit(sfx, pitch(S['creak1'], -3), ST[74] + 0.3, -15.0, -0.2)
    # 77: the warm glow in the skull
    fw = f0(77) + int((int(round(ST[78] * 30)) - f0(77)) * 0.3)
    put(sfx, S['shimmer'], fr(fw) - 0.1, -14.0)
    # 79-82: it walks away; the clock; three soft knocks
    hit(sfx, pitch(S['creak2'], -5), ST[79] + 0.3, -14.0)
    for i, t in enumerate(np.arange(ST[80] + 0.3, ST[81] - 0.2, 0.62)):
        hit(sfx, pitch(S[f'snow_step{i % 3 + 1}'], -7), t, -8.0 - 2.2 * i, 0.1)
    hit(sfx, tick, ST[81] + 0.2, -16.0, 0.3)
    hit(sfx, tick, ST[81] + 1.2, -18.0, 0.3)
    for i, f in enumerate((f0(82) + 6, f0(82) + 14, f0(82) + 22)):
        hit(sfx, S[f'knock_wood{i + 1}'], fr(f), -9.0, 0.0)

    # ---- voice, ducking, the silence before "Dad?"
    voice = read(os.path.join(ROOT, 'voice', 'voice.wav'))[:N]
    voice = np.pad(voice, (0, N - len(voice)))
    hop = SR // 100
    env = np.sqrt(np.convolve(voice ** 2, np.ones(hop * 5) / (hop * 5), 'same'))
    active = (env > db(-38)).astype(np.float32)
    k = int(0.25 * SR)
    duck = np.convolve(active, np.ones(k) / k, 'same')
    mgain = 1.0 - 0.5 * duck                                   # about -6 dB under the voice
    agin = 1.0 - 0.3 * duck
    silence = envelope([(0, 0), (120.92, 0), (120.98, -90), (123.12, -90), (123.50, 0), (END, 0)])    # "anyway." .. "Dad?" .. silence
    mix = (music * mgain * db(-3) + drone_t * mgain + piano * mgain * db(-1) + amb * agin + heart * db(-1) + sfx * db(-2)) * silence
    mix[0] += voice
    mix[1] += voice
    mix = mix[:, :int(END * SR)]
    fade = int(1.2 * SR)
    mix[:, -fade:] *= np.linspace(1, 0, fade)
    raw = os.path.join(ROOT, 'sound', 'full_raw.wav')
    p = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', raw], stdin=subprocess.PIPE)
    p.communicate(mix.T.astype(np.float32).tobytes())
    out = os.path.join(ROOT, 'sound', 'full_mix.wav')
    subprocess.run([FF, '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), out], check=True)
    print('wrote', out)


if __name__ == '__main__':
    main()

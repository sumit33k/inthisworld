"""mix_hook.py - the sound of shots 1-10 (0-15.95 s): a music-box lullaby in A minor (our own melody from single
earshot notes), a soft pad, wind in the outdoor shots, effects on the frames where things happen in the picture,
the voice on top. The music ducks under the voice. Master -14 LUFS. Writes sound/hook_mix.wav.

Cue times come from the shot frames in shots/hook.py: t = (frame - 1) / 30.
"""
import os
import random
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'sound', 'parts')
FF = os.environ.get('FFMPEG', 'ffmpeg')
SR = 48000
END = 15.95


def read(path):
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def db(x):
    return 10 ** (x / 20)


def put(track, x, t, gain_db=0.0, pan=0.0, fade_out=None):
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    x = x[:max(0, track.shape[1] - i)] * db(gain_db)
    if fade_out:
        n = min(len(x), int(fade_out * SR))
        x = x.copy()
        x[-n:] *= np.linspace(1, 0, n)
    lg, rg = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    track[0, i:i + len(x)] += x * lg * np.sqrt(2)
    track[1, i:i + len(x)] += x * rg * np.sqrt(2)


def frame(f):
    return (f - 1) / 30


def main():
    n = int(END * SR) + SR
    music, sfx, amb = (np.zeros((2, n), np.float32) for _ in range(3))
    # ---- music box lullaby, 100 bpm eighths, Am Am F E Am Dm E
    notes = {k: read(os.path.join(P, f'mb_{k}.wav')) for k in ('A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'Gs4')}
    bars = [['A4', 'C5', 'E5', 'A5', 'E5', 'C5', 'A4', 'C5'], ['A4', 'C5', 'E5', 'G5', 'E5', 'C5', 'A4', 'C5'],
            ['A4', 'C5', 'F5', 'A5', 'F5', 'C5', 'A4', 'C5'], ['Gs4', 'B4', 'E5', 'B4', 'Gs4', 'B4', 'E5', 'D5'],
            ['A4', 'C5', 'E5', 'A5', 'E5', 'C5', 'A4', 'C5'], ['D5', 'F5', 'A5', 'F5', 'D5', 'A4', 'D5', 'F5'],
            ['Gs4', 'B4', 'E5', 'D5', 'B4', 'Gs4', 'B4', 'E5']]
    rnd = random.Random(7)
    step = 60 / 100 / 2
    t = 0.05
    for b, bar in enumerate(bars):
        for k, nt in enumerate(bar):
            g = -6.0 if k == 0 else (-10.0 if k % 2 == 0 else -12.5)
            put(music, notes[nt], t + rnd.uniform(-0.008, 0.008), g + rnd.uniform(-1, 1), pan=0.35 * (1 if k % 2 else -1))
            t += step
    pad = read(os.path.join(P, 'pad_A3.wav'))
    put(music, pad, 0.0, -16.0)
    # ---- ambience: wind in the outdoor shots (1, 8, 10)
    wind = read(os.path.join(P, 'wind.wav'))
    for a, b in ((0.0, 1.30), (9.53, 12.29), (13.93, 15.95)):
        seg = wind[int(a * SR):int(b * SR)].copy()
        k = int(0.08 * SR)
        seg[:k] *= np.linspace(0, 1, k)
        seg[-k:] *= np.linspace(1, 0, k)
        put(amb, seg, a, -8.0)
    # ---- effects (times from the animation in shots/hook.py)
    S = {k: read(os.path.join(P, k + '.wav')) for k in ('blow', 'slide', 'card_slide', 'flip', 'hit_deep', 'swell_dark',
                                                         'shimmer', 'claw_whoosh', 'zap', 'spark', 'cut_whoosh', 'hit_short')}
    cues = [
        ('cut_whoosh', 1.30 - 0.30, -12, 0),            # cut to the cake
        ('blow', frame(68) - 0.25, -6, 0),               # Leo blows the candles out
        ('slide', frame(93), -4, -0.2), ('card_slide', frame(93) + 0.25, -6, -0.1), ('slide', frame(93) + 0.55, -9, 0),
        ('flip', frame(130) + 0.13 - 0.15, -4, 0),       # the card flips
        ('swell_dark', frame(136) - 0.25, -6, 0),        # red glow
        ('hit_deep', frame(144) - 0.21, -4, 0),          # snap zoom, the eyes
        ('cut_whoosh', 5.49 - 0.30, -14, 0),
        ('card_slide', 6.75, -12, 0.2),                  # the card in his hands
        ('cut_whoosh', 9.53 - 0.30, -12, 0),
        ('slide', frame(291), -6, -0.4), ('slide', frame(313), -6, 0.0), ('slide', frame(335), -6, 0.4),
        ('shimmer', 12.40, -12, 0),                      # RULE: glows
        ('claw_whoosh', frame(435) - 0.45, -5, 0.3),     # the claw reaches
        ('hit_short', frame(435) - 0.18, -6, 0), ('zap', frame(435) - 0.07, -8, 0), ('spark', frame(435), -10, 0.1),
    ]
    for k, t, g, pan in cues:
        put(sfx, S[k], t, g, pan)
    # ---- voice and ducking
    voice = read(os.path.join(ROOT, 'voice', 'voice.wav'))[:n]
    voice = np.pad(voice, (0, n - len(voice)))
    hop = SR // 100
    env = np.sqrt(np.convolve(voice ** 2, np.ones(hop * 5) / (hop * 5), 'same'))
    active = (env > db(-38)).astype(np.float32)
    k = int(0.25 * SR)
    duck = np.convolve(active, np.ones(k) / k, 'same')
    mgain = 1.0 - 0.5 * duck                                  # about -6 dB under the voice
    mix = music * mgain * db(-3) + amb + sfx * db(-2)
    mix[0] += voice
    mix[1] += voice
    mix = mix[:, :int(END * SR)]
    fade = int(0.3 * SR)
    mix[:, -fade:] *= np.linspace(1, 0.6, fade)
    raw = os.path.join(ROOT, 'sound', 'hook_raw.wav')
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    p = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', raw], stdin=subprocess.PIPE)
    p.communicate(mix.T.astype(np.float32).tobytes())
    out = os.path.join(ROOT, 'sound', 'hook_mix.wav')
    subprocess.run([FF, '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), out], check=True)
    print('wrote', out)


if __name__ == '__main__':
    main()

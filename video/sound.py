"""Music and sound effects for the Slipkey film, made from nothing but numpy. No samples, no licences.
   sound.py events.json out.wav [voice folder]"""
import json, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; ev = {e['name']: e['t'] for e in json.load(open(sys.argv[1]))}; END = ev['end']; N = int(END * SR); rng = np.random.default_rng(7)
music, fx, wet = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2)); BEAT = .5
f = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR
def filt(x, kind, hz, order=2): return sosfilt(butter(order, hz, kind, fs=SR, output='sos'), x, axis=0)
def env(d, a, r): t = tt(d); return np.minimum(1, t / a) * np.minimum(1, np.maximum(0, d - t) / r)
def put(bus, x, t, gain=1., pan=0., send=0.):
    i = int(round(t * SR)); x = np.column_stack([x, x]) if x.ndim == 1 else x
    if i < 0: x, i = x[-i:], 0
    x = x[:max(0, N - i)] * gain * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414
    bus[i:i + len(x)] += x
    if send: wet[i:i + len(x)] += x * send

# ---------- instruments ----------
def mallet(m, d=1.1, bright=.5):   # soft wooden key: warm body, a quick knock on top
    t, h = tt(d), f(m); return (np.sin(2 * np.pi * h * t) * np.exp(-4.2 * t) + bright * .32 * np.sin(2 * np.pi * h * 3.93 * t) * np.exp(-17 * t) + .16 * np.sin(2 * np.pi * h * 2 * t) * np.exp(-8 * t)) * np.minimum(1, t / .003)
def pad(notes, d):
    t = tt(d); o = np.zeros((len(t), 2))
    for m in notes:
        for k, c in enumerate((-7, 5, 0)):
            h = f(m) * 2 ** (c / 1200); p = rng.random() * 6.28; w = sum(np.sin(2 * np.pi * h * n * t + p * n) / n ** 1.7 for n in range(1, 7)); o += np.outer(w, [(1.2, .5), (.5, 1.2), (.8, .8)][k])
    return filt(o, 'low', 1500) * env(d, .5, .6)[:, None]
def bass(m, d): t, h = tt(d), f(m); return np.tanh(1.5 * (np.sin(2 * np.pi * h * t) + .28 * np.sin(4 * np.pi * h * t))) * env(d, .012, .09) * np.exp(-1.1 * t)
def kick(): t = tt(.34); return np.sin(2 * np.pi * (47 * t + 62 / 34 * (1 - np.exp(-34 * t)))) * np.exp(-10 * t) * np.minimum(1, t / .002)
def hat(d=.05): t = tt(d * 4); return filt(rng.normal(size=len(t)), 'high', 7500) * np.exp(-t / d * 1.6) * np.minimum(1, t / .001)
def clap(): t = tt(.26); return filt(rng.normal(size=len(t)), 'band', [1100, 4200]) * sum(np.exp(-55 * np.maximum(0, t - k)) * (t >= k) for k in (0, .011, .023)) * .6
def shake(): t = tt(.09); return filt(rng.normal(size=len(t)), 'band', [4200, 9000]) * np.sin(np.pi * t / .09) ** 2

# ---------- sound effects ----------
def whoosh(d, lo=250, hi=2200, peak=.55):   # air that opens up as the shape speeds up and closes as it lands
    t = tt(d); u = t / d; k = np.where(u < peak, (u / peak) ** 2.2, np.maximum(0, (1 - u) / (1 - peak)) ** 1.7); n = rng.normal(size=(len(t), 2)); out = np.zeros_like(n); bands = np.geomspace(lo, hi, 6)
    for j, b in enumerate(bands): out += filt(n, 'band', [b * .72, b * 1.4]) * (k * np.exp(-((k * 5 - j) / 1.5) ** 2))[:, None]
    return out / (np.abs(out).max() + 1e-9)
def pop(m=74, up=5): t = tt(.16); h = f(m) * 2 ** (up / 12 * (1 - np.exp(-60 * t))); return np.sin(2 * np.pi * np.cumsum(h) / SR) * np.exp(-26 * t) * np.minimum(1, t / .002)
def thud(hz=92): t = tt(.3); n = filt(rng.normal(size=len(t)), 'low', 900); return (np.sin(2 * np.pi * (hz * t + 1.4 * (1 - np.exp(-30 * t)))) * np.exp(-15 * t) + n * .5 * np.exp(-60 * t)) * np.minimum(1, t / .002)
def tick(hz=2100): t = tt(.05); return (np.sin(2 * np.pi * hz * t) * .6 + filt(rng.normal(size=len(t)), 'band', [1500, 5000]) * .5) * np.exp(-95 * t) * np.minimum(1, t / .001)
def riser(d): t = tt(d); u = t / d; return whoosh(d, 400, 5200, .97) * (u ** 1.5)[:, None]

# ---------- the song: D minor while the threats pass, D major once the keys slip. 120 beats a minute ----------
CH = {'Dm': ([38, 50, 57, 60, 65], 38, [62, 69, 65, 69, 60, 69, 65, 57]), 'Bb': ([46, 53, 58, 62, 65], 34, [62, 70, 65, 70, 58, 70, 65, 62]), 'Gm': ([43, 55, 58, 62, 65], 31, [62, 70, 67, 70, 58, 67, 62, 55]), 'A': ([45, 52, 57, 62, 64], 33, [61, 69, 64, 69, 57, 69, 64, 61]),
      'D': ([50, 57, 61, 64, 66], 38, [74, 69, 66, 73, 76, 69, 73, 66]), 'G': ([43, 55, 59, 62, 66], 31, [74, 67, 71, 66, 78, 71, 74, 67]), 'Bm': ([47, 54, 57, 61, 66], 35, [74, 66, 69, 73, 78, 69, 73, 66]), 'A2': ([45, 57, 59, 64, 69], 33, [76, 69, 71, 64, 73, 69, 76, 71])}
PLAN = [(0, 'Dm'), (3, 'Bb'), (6, 'Gm'), (9, 'Dm'), (12, 'A'), (14, 'D'), (16, 'G'), (18, 'Bm'), (20, 'G'), (22, 'A2'), (24.2, 'D')]
at = lambda t: [c for s, c in PLAN if s <= t + 1e-6][-1]
for i, (s, c) in enumerate(PLAN):
    e = PLAN[i + 1][0] if i + 1 < len(PLAN) else END; put(music, pad(CH[c][0], e - s + .5), s, .044 if s < 14 else .036, 0, .25)
groove = lambda t: 14 <= t < 22.99
step = 0
while (t := step * BEAT / 2) < 23.6:
    c = CH[at(t)]; beat = step % 2 == 0
    if t < 14:                                      # tense: a low pulse and a dry clock, a little fuller with each threat
        if t < 13.4: put(music, bass(c[1], .22), t, .13 + .05 * (t > 6) if beat else .07); put(music, tick(2600 if beat else 1900), t, .02 + .003 * t, .3 * (-1) ** step, .1)
        if step % 4 == 0 and t < 13.4: put(music, kick(), t, .3)
        if t > 3 and t < 13.4: put(music, mallet(c[2][step % 8], .5, .25), t, .055 + .003 * t, .4 * (-1) ** step, .3)
    else:
        put(music, mallet(c[2][step % 8], 1.1, .7), t, .14, .45 * (-1) ** step, .35)
        if groove(t):
            if beat: put(music, kick(), t, .4)
            if beat and (step // 2) % 2: put(music, clap(), t, .15, 0, .25)
            put(music, hat(.018 if beat else .034), t, .05 if beat else .09, .25); put(music, shake(), t + BEAT / 4, .06, -.35)
            if step % 8 in (0, 3, 6): put(music, bass(c[1] + 12 if step % 8 == 6 else c[1], .5), t, .2)
    step += 1
for k, m in enumerate([50, 57, 62, 66, 69, 73, 74, 78]): put(music, mallet(m, 3.2, .6), ev['word'] + k * .045, .15, (k - 3.5) / 6, .6)
put(music, bass(38, 2.6), ev['word'], .22); put(music, kick(), ev['word'], .42)
duck = np.ones(N)
for s in range(0, int(END / BEAT)):
    if groove(s * BEAT): i = int(s * BEAT * SR); u = tt(.32); duck[i:i + len(u)] = np.minimum(duck[i:i + len(u)], 1 - .28 * np.exp(-9 * u))[:len(duck[i:i + len(u)])]
music *= duck[:, None]

# ---------- effects, placed by the picture ----------
def dive(name, land, g=.26): put(fx, whoosh(land - ev[name] + .35, 180, 3000, .78), ev[name], g, 0, .3); put(fx, thud(70), land, .26, 0, .3)
put(fx, whoosh(1.3, 200, 1600, .3), ev['wake'], .18, 0, .3); put(fx, tick(1200), .36, .1, -.2, .2); put(fx, tick(1500), ev['look'], .12, .1, .2); put(fx, thud(110), ev['dilate'], .2, 0, .3); dive('dive1', 2.95)
wh = lambda s: s - 1.6 + 1.6 * (1 - ((np.arange(0, 32)) / 32) ** (1 / 2.4))     # one click for each number that passes
for i in range(4):
    [put(fx, tick(1500 + 140 * i), w, .035, -.3 + .2 * i, .1) for w in wh(ev[f'stop{i}']) if w > 2.7]; put(fx, thud(150 + 12 * i), ev[f'stop{i}'], .26, -.3 + .2 * i, .15); put(fx, tick(1100), ev[f'stop{i}'], .14, -.3 + .2 * i, .15)
put(fx, tick(900), ev['open'], .26, 0, .3); put(fx, thud(130), ev['open'] + .02, .3, 0, .3); put(fx, whoosh(1.0, 220, 2800, .6), ev['through'] - .55, .27, 0, .3)
dive('dive3', 8.95, .22)
for i, m in enumerate([57, 60, 65]): put(fx, pop(m + 12, 4), 8.62 + i * .09, .13, -.3 + .3 * i, .3)
put(fx, whoosh(1.1, 250, 1800, .35), ev['window'], .16, 0, .3); [put(fx, thud(170 + 8 * i), ev[f'key{i}'], .2, 0, .1) or put(fx, tick(1300 + 90 * i), ev[f'key{i}'], .18, 0, .15) for i in range(3)]
dive('dive4', 11.95); [put(fx, whoosh(.9, 200, 1300, .6), ev['crowd'] + .22 * i, .13, [-.6, -.3, .6, .4][i], .2) for i in range(4)]; put(fx, riser(1.35), 12.6, .13, 0, .3)
put(fx, whoosh(1.1, 300, 3600, .22), ev['throw'] - .12, .36, 0, .4); put(fx, thud(62), ev['throw'], .42, 0, .4); [put(fx, tick(1700 + 90 * i), ev['slip'] + .12 + i * .08, .07, -.3 + i * .07, .2) for i in range(10)]
put(fx, whoosh(1.5, 220, 2200, .7), ev['dive5'], .2, 0, .3); put(fx, whoosh(.9, 260, 2400, .5), ev['mv1'], .22, 0, .3); [put(fx, tick(1700 + 60 * i), ev[k] + .3 + i * .045, .07, -.4 + .09 * i, .2) for k in ('mv1', 'mv2') for i in range(10)]; put(fx, whoosh(.7, 300, 2600, .5), ev['mv2'], .18, 0, .3)
put(fx, whoosh(.9, 220, 3000, .5), ev['port'], .24, 0, .3); [put(fx, tick(1500 + 40 * i), ev['port'] + .45 + i * .042, .08, -.2 + .04 * i, .15) for i in range(11)]
put(fx, tick(900), ev['shut'], .3, 0, .3); put(fx, thud(125), ev['shut'] + .01, .38, 0, .3)
put(fx, whoosh(.9, 240, 2200, .5), ev['pan1'], .22, 0, .3); put(fx, pop(69, 4), ev['ask'] + .05, .14, -.3, .3); put(fx, pop(76, 5), ev['say'] + .05, .16, .3, .3); [put(fx, mallet(m, 1.3, .6), ev['say'] + .16 + k * .06, .11, .3, .5) for k, m in enumerate([78, 81])]
put(fx, whoosh(.9, 240, 2200, .5), ev['pan2'], .22, 0, .3); put(fx, whoosh(.35, 400, 3400, .85), ev['hit'] - .3, .26, 0, .2); put(fx, thud(78), ev['hit'], .46, 0, .35); put(fx, tick(1000), ev['hit'], .16, 0, .2)
put(fx, whoosh(.95, 260, 2300, .7), ev['fold'], .25, 0, .3); put(fx, thud(84), ev['fold'] + .72, .34, 0, .3); put(fx, whoosh(.9, 300, 3200, .45), ev['pills'], .24, 0, .35); [put(fx, tick(1300 + 200 * i), ev['pills'] + .5 + .06 * i, .14, .2 * (-1) ** i, .25) for i in range(2)]

# ---------- room, balance, level ----------
u = tt(1.9); ir = rng.normal(size=(len(u), 2)) * np.exp(-3.6 * u)[:, None]; ir = filt(filt(ir, 'low', 5200), 'high', 260); ir /= np.sqrt((ir ** 2).sum(0)); room = np.column_stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)])
dry = music + fx * 1.6 + room * .4; mix = filt(dry + .5 * filt(dry, 'high', 3200, 1), 'high', 32); t = np.arange(N) / SR; mix *= (np.minimum(1, t / .03) * np.clip((END - t) / 1.3, 0, 1) ** 1.3)[:, None]
def loud(x):                                        # ITU loudness: K-weighting and gated 400 ms blocks
    from scipy.signal import lfilter
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0); w, h = int(.4 * SR), int(.1 * SR); z = np.array([(y[i:i + w] ** 2).mean(0).sum() for i in range(0, len(y) - w, h)]); l = -.691 + 10 * np.log10(z + 1e-12); z = z[l > -70]; g = -.691 + 10 * np.log10(z.mean()) - 10; return -.691 + 10 * np.log10(z[-.691 + 10 * np.log10(z) > g].mean())
mix *= 10 ** ((-15 - loud(mix)) / 20); lim = 10 ** (-2 / 20)
if len(sys.argv) > 3:                               # the voice sits on top, and the music steps back while it speaks
    from scipy.ndimage import uniform_filter1d
    vo, talk = np.zeros((N, 2)), np.zeros(N)
    for i, l in enumerate(json.load(open(f'{sys.argv[3]}/lines.json'))):
        x = filt(wavfile.read(f'{sys.argv[3]}/{i}.wav')[1].astype(float), 'high', 85); x += .25 * filt(x, 'high', 3500, 1); e = np.sqrt(uniform_filter1d(x ** 2, 960)); x *= (np.maximum(e, .02) / .1) ** -.35
        x *= 10 ** ((-15.5 - loud(np.column_stack([x, x]))) / 20); k = int(l['t'] * SR); vo[k:k + len(x)] += x[:, None]; talk[max(0, k - int(.12 * SR)):k + len(x) + int(.1 * SR)] = 1
    talk = uniform_filter1d(talk, int(.28 * SR)); echo = np.column_stack([fftconvolve(vo[:, c], ir[:, c])[:N] for c in (0, 1)]); bed = mix * (10 ** ((-1.5 - 9.5 * talk) / 20))[:, None]
    on = talk > .99; print(f'voice over music while speaking: {20 * np.log10(vo[on].std() / bed[on].std()):.1f} dB'); mix = bed + vo + echo * .05
pk = np.abs(mix).max(1); need = np.minimum(1, lim / np.maximum(pk, 1e-9)); from scipy.ndimage import minimum_filter1d, uniform_filter1d
mix *= uniform_filter1d(minimum_filter1d(need, 481), 241)[:, None]
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print(f'loudness {loud(mix):.1f} LUFS, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS, most limiting {20 * np.log10(need.min()):.1f} dB, music vs effects {20 * np.log10(music.std() / fx.std() / 1.6):.1f} dB')
for a, b in [(0, 3), (3, 6), (6, 9), (9, 12), (12, 14), (14, 17), (17, 22), (22, END)]:
    x = mix[int(a * SR):int(b * SR)]; print(f'{a:>5}-{b:<5} {20 * np.log10(x.std()):6.1f} dB')

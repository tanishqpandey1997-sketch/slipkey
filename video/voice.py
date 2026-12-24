"""The voiceover, spoken by Kokoro (open model, Apache 2.0). uv run --with kokoro-onnx --with scipy voice.py outdir [voice]"""
import os, sys, json, numpy as np
from kokoro_onnx import Kokoro
from scipy.io import wavfile
from scipy.signal import resample_poly
# start, latest end, speed, words
LINES = [(.45, 2.4, .92, 'A.I. can watch you type.'), (3.2, 5.2, .92, 'It can guess your password.'), (6.25, 8.2, .9, 'It can copy a voice.'), (9.35, 11.4, 1.0, 'And it can run scripts on your computer.'), (12.6, 14.6, .88, 'So, give it the slip.'),
         (17.05, 18.3, .92, 'Moving keys.'), (18.4, 19.7, .92, 'A code check.'), (19.8, 21.5, .92, 'A family safe word.'), (21.6, 23.0, .92, 'And a script check.'),
         (24.2, 25.3, .85, 'Slipkey.'), (25.4, 27.6, .9, 'Nothing you type leaves your device.')]
if __name__ == '__main__':
    d = sys.argv[1]; v = sys.argv[2] if len(sys.argv) > 2 else 'af_heart'; os.makedirs(d, exist_ok=True); c = os.path.expanduser('~/.cache/kokoro/')
    k = Kokoro(c + 'kokoro-v1.0.onnx', c + 'voices-v1.0.bin'); meta = []
    for i, (t, end, sp, s) in enumerate(LINES):
        x, sr = k.create(s, voice=v, speed=sp, lang='en-gb' if v[0] == 'b' else 'en-us'); on = np.where(np.abs(x) > .012)[0]; x = x[max(0, on[0] - int(.02 * sr)):on[-1] + int(.12 * sr)]; x[-int(.05 * sr):] *= np.linspace(1, 0, int(.05 * sr))
        wavfile.write(f'{d}/{i}.wav', 48000, resample_poly(x, 2, 1).astype(np.float32)); n = len(x) / sr; meta.append({'t': t, 'dur': n, 'text': s}); print(f'{t:6.2f} to {t + n:6.2f} (room until {end}) {"OK " if t + n <= end else "LONG"} {s}')
    json.dump(meta, open(f'{d}/lines.json', 'w'))

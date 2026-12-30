import math, os, subprocess, random
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
A = S + 'assets/'
W, H, FPS, SR = 1080, 1920, 30, 24000

_fonts = {}
def font(size, weight=800):
    k = (size, weight)
    if k not in _fonts:
        f = ImageFont.truetype(A + 'Rubik.ttf', size)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
        _fonts[k] = f
    return _fonts[k]

_em = {}
def emoji(code, size, style='e2'):
    k = (code, size, style)
    if k not in _em:
        _em[k] = Image.open(f'{A}{style}/{code}.png').convert('RGBA').resize((size, size), Image.LANCZOS)
    return _em[k]

def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ''
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_img(text, size, fill, stroke=None, sw=0, maxw=900, weight=800, lh=1.12, shadow=False):
    """Render centered multi-line text to an RGBA image."""
    f = font(size, weight)
    lines = wrap(text, f, maxw)
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    widths = [d.textlength(l, font=f) for l in lines]
    lw = int(max(widths)) + 2 * sw + 20
    lhp = int(size * lh)
    hh = lhp * len(lines) + 2 * sw + 20
    im = Image.new('RGBA', (lw, hh), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (lw - widths[i]) / 2
        y = sw + 6 + i * lhp
        if shadow:
            dr.text((x + 4, y + 6), l, font=f, fill=(0, 0, 0, 70), stroke_width=sw, stroke_fill=(0, 0, 0, 70))
        dr.text((x, y), l, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im

def bubble_img(text, size, fill_text, bg, maxw=820, pad=(34, 20), radius=26, weight=700, border=None):
    t = text_img(text, size, fill_text, maxw=maxw, weight=weight)
    bw, bh = t.width + pad[0] * 2, t.height + pad[1] * 2 - 10
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, bw - 1, bh - 1), radius, fill=bg, outline=border, width=6 if border else 0)
    im.alpha_composite(t, (pad[0], pad[1] - 8))
    return im

def ease_back(t):
    t = max(0.0, min(1.0, t))
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def pop_scale(t, dur=0.35):
    return ease_back(t / dur) if t < dur else 1.0

def paste_center(canvas, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.01:
        return
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 1:
        im = im.copy(); a = im.getchannel('A').point(lambda v: int(v * alpha)); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def paste_bottom(canvas, im, cx, by, scale=1.0):
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(by - im.height)))

def cloud(dr, x, y, s, col=(255, 255, 255, 255)):
    for dx, dy, r in [(0, 0, 50), (55, -25, 60), (115, 0, 50), (55, 15, 50)]:
        dr.ellipse((x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s), fill=col)

def flower(dr, x, y, r, petal, center=(255, 214, 60)):
    for i in range(5):
        a = i * 2 * math.pi / 5
        px, py = x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9
        dr.ellipse((px - r * 0.7, py - r * 0.7, px + r * 0.7, py + r * 0.7), fill=petal)
    dr.ellipse((x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5), fill=center)

# ---------------- audio ----------------
_kok = None
def tts(text, voice, speed=1.0):
    global _kok
    if _kok is None:
        from kokoro_onnx import Kokoro
        _kok = Kokoro(S + 'tts/kokoro.onnx', S + 'tts/voices.bin')
    samples, sr = _kok.create(text, voice=voice, speed=speed, lang='en-us' if voice[0] == 'a' else 'en-gb')
    assert sr == SR
    samples = np.asarray(samples, dtype=np.float32)
    # trim silence
    idx = np.where(np.abs(samples) > 0.01)[0]
    if len(idx):
        samples = samples[max(0, idx[0] - 600): idx[-1] + 1200]
    pk = np.max(np.abs(samples)) or 1
    return samples / pk * 0.85

def tone(freq, dur, vol=0.12, kind='mallet'):
    n = int(SR * dur); t = np.arange(n) / SR
    if kind == 'mallet':
        w = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t) + 0.1 * np.sin(6 * np.pi * freq * t)
        env = np.exp(-t * 6) * np.minimum(1, t * 200)
    else:  # soft pad bass
        w = np.sin(2 * np.pi * freq * t)
        env = np.minimum(1, t * 30) * np.exp(-t * 2.5)
    return (w * env * vol).astype(np.float32)

NOTE = {'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23, 'G4': 392.0, 'A4': 440.0, 'B4': 493.88,
        'C5': 523.25, 'D5': 587.33, 'E5': 659.25, 'G5': 783.99, 'C3': 130.81, 'F3': 174.61, 'G3': 196.0, 'A3': 220.0}

def music(total, melody, bpm=112, vol=0.10):
    """Loop a simple melody (list of (note, beats)) with a bass line for `total` seconds."""
    out = np.zeros(int(SR * (total + 2)), dtype=np.float32)
    beat = 60 / bpm
    pos = 0.0
    bass = ['C3', 'C3', 'F3', 'G3']
    while pos < total:
        bar_start = pos
        for nm, b in melody:
            if pos >= total: break
            if nm:
                s = tone(NOTE[nm], min(b * beat * 1.6, 1.2), vol)
                i = int(pos * SR); out[i:i + len(s)] += s[:len(out) - i]
            pos += b * beat
        # bass per bar of 4 beats
        p = bar_start; k = 0
        while p < pos and p < total:
            s = tone(NOTE[bass[k % 4]], beat * 4, vol * 0.9, 'pad')
            i = int(p * SR); out[i:i + len(s)] += s[:len(out) - i]
            p += beat * 4; k += 1
    out = out[:int(SR * total)]
    fade = int(SR * 1.0)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out

def sfx_pop(vol=0.25):
    n = int(SR * 0.12); t = np.arange(n) / SR
    f = 500 + 1400 * t / 0.12
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * vol).astype(np.float32)

def sfx_sparkle(vol=0.12):
    out = np.zeros(int(SR * 0.6), dtype=np.float32)
    for k, fr in enumerate([1568, 2093, 2637, 3136]):
        s = tone(fr, 0.4, vol); i = int(k * 0.07 * SR); out[i:i + len(s)] += s[:len(out) - i]
    return out

# ---------------- timeline ----------------
def build_timeline(scenes, gap=0.35, lead=0.4):
    """scenes: list of dict with 'lines': [(text, voice, speed, who)], optional 'min', 'tail'.
    Fills scene['t0'], ['t1'], line timings ['spans'] and returns (scenes, voice_audio)."""
    t = 0.0
    chunks = []
    for sc in scenes:
        sc['t0'] = t
        tt = t + sc.get('lead', lead)
        sc['spans'] = []
        for (txt, voice, speed, who) in sc['lines']:
            a = tts(txt, voice, speed)
            d = len(a) / SR
            chunks.append((tt, a))
            sc['spans'].append((tt, tt + d, who, a))
            tt += d + gap
        end = max(tt + sc.get('tail', 0.25), t + sc.get('min', 0))
        sc['t1'] = end
        t = end
    total = t
    voice = np.zeros(int(SR * (total + 1)), dtype=np.float32)
    for st, a in chunks:
        i = int(st * SR); voice[i:i + len(a)] += a
    return scenes, voice[:int(SR * total)], total

def mouth_open(spans, t):
    """Return set of 'who' currently talking with open mouth (amplitude-driven)."""
    res = set()
    for (a0, a1, who, a) in spans:
        if a0 <= t < a1:
            i = int((t - a0) * SR)
            win = a[i:i + 800]
            if len(win) and np.sqrt(np.mean(win ** 2)) > 0.06:
                res.add(who)
    return res

def render(path, total, draw_frame, audio):
    wav = path.replace('.mp4', '.wav')
    sf.write(wav, np.clip(audio, -1, 1), SR)
    nfr = int(round(total * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2',
                          '-shortest', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for f in range(nfr):
        im = draw_frame(f / FPS)
        p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
    os.remove(wav)
    return path

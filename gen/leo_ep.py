"""Little Leo episode generator v2 (14.12 rules).
- 20-25 s, hook in the first second (Leo big + first sung line), no intro card.
- Song to the tune of "Here We Go Round the Mulberry Bush" ("This is the way we ...", public domain).
- A cut or zoom punch about every 2 s.
- No goodbye / logo: the last frame returns to the first so the Short loops.
Usage: python3 -I leo_ep.py <out.mp4> render <ep>     (or: <out> 0.5,3,7 <ep> for preview frames)
Old version: leo_ep_v1.py
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
import leo_chars
from leo_eps import EPS

GV, LV, NV = 'bf_emma', 'af_sky', 'af_heart'   # Grandma Rosie, Leo, singer
NAVY = (43, 57, 144, 255)
BUBBLE = (35, 37, 99, 245)
YEL = (255, 228, 92, 255)
lib.NOTE.update({'B3': 246.94, 'A3': 220.0})

EP = EPS[sys.argv[3] if len(sys.argv) > 3 else 'ep02']
WAY = EP['way']

SPR = {}
for who, fn in (('leo', leo_chars.leo), ('gran', leo_chars.grandma)):
    for m in (False, True):
        for b in (False, True):
            SPR[(who, m, b)] = fn(mouth=m, blink=b)
rooster = emoji('1f413', 230, 'e2').transpose(Image.FLIP_LEFT_RIGHT)


def make_bg():
    arr = np.zeros((H, W, 4), np.uint8); arr[..., 3] = 255
    night = EP.get('night')
    top, bot = (np.array([30, 35, 90]), np.array([90, 90, 160])) if night else (np.array([119, 198, 254]), np.array([190, 230, 254]))
    g = np.linspace(0, 1, 1450)[:, None]
    arr[:1450, :, :3] = (top * (1 - g) + bot * g).astype(np.uint8)[:, None, :]
    arr[1450:, :, :3] = bot
    bg = Image.fromarray(arr, 'RGBA'); dr = ImageDraw.Draw(bg)
    if night:
        rs = random.Random(5)
        for _ in range(60):
            x, y, r = rs.randint(0, W), rs.randint(0, 1300), rs.choice([2, 3, 4])
            dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 200, 255))
        dr.ellipse((60, 170, 240, 350), fill=(255, 240, 170, 255))
        dr.ellipse((110, 150, 290, 330), fill=tuple(top) + (255,))
        cc = (200, 200, 235, 255)
    else:
        dr.ellipse((60, 170, 240, 350), fill=(253, 224, 90, 255))
        cc = (255, 255, 255, 255)
    cloud(dr, 470, 270, 1.1, cc); cloud(dr, 820, 520, 0.95, cc); cloud(dr, 210, 620, 0.7, cc); cloud(dr, 900, 150, 0.6, cc)
    hill = (70, 140, 70, 255) if night else (124, 216, 85, 255)
    dr.ellipse((-600, 1380, 900, 2200), fill=hill)
    dr.ellipse((400, 1400, 1800, 2200), fill=hill)
    dr.rectangle((700, 1270, 975, 1560), fill=(214, 52, 48, 255))
    dr.polygon([(670, 1275), (838, 1160), (1005, 1275)], fill=(160, 35, 35, 255))
    dr.rectangle((790, 1400, 885, 1560), fill=(255, 255, 255, 255))
    dr.rectangle((800, 1410, 875, 1560), fill=(214, 52, 48, 255))
    dr.line((800, 1410, 875, 1560), fill=(255, 255, 255, 255), width=8)
    dr.line((875, 1410, 800, 1560), fill=(255, 255, 255, 255), width=8)
    fc, fo = (240, 220, 178, 255), (165, 132, 90, 255)
    for y in (1575, 1635):
        dr.rectangle((0, y, W, y + 26), fill=fc, outline=fo, width=3)
    for x in range(-20, W + 40, 92):
        dr.rounded_rectangle((x, 1535, x + 34, 1700), 12, fill=fc, outline=fo, width=3)
    dr.rectangle((0, 1690, W, H), fill=(50, 115, 50, 255) if night else (78, 173, 62, 255))
    rnd = random.Random(3)
    cols = [(255, 120, 160), (255, 255, 255), (190, 120, 255), (255, 160, 60)]
    for _ in range(24):
        flower(dr, rnd.randint(20, 1060), rnd.randint(1730, 1900), rnd.randint(13, 18), rnd.choice(cols))
    t = text_img("Little Leo's Farm Friends", 48, (224, 112, 53, 255), weight=700)
    pw = t.width + 70
    dr.rounded_rectangle((540 - pw // 2, 192, 540 + pw // 2, 272), 40, fill=(255, 255, 255, 255), outline=(224, 112, 53, 255), width=6)
    bg.alpha_composite(t, (540 - t.width // 2, 200))
    return bg


# ---------------- script ----------------
friend_name, friend_code, friend_line = EP['friend']
sound = friend_line.rstrip('!').split('.')[-1].strip() or 'Hello'
_fn = friend_name.split(' THE ')
who_name = _fn[0].title() + (' the ' + _fn[1].lower() if len(_fn) > 1 else '')
L = lambda txt, who='leo', v=NV, sp=0.95: (txt, v, sp, who)
scenes = [
    dict(kind='hook', lines=[L(f"This is the way we {WAY},")], lead=0.08, gap=0.1, tail=0.15),
    dict(kind='refrain', lines=[L(f"{WAY}, {WAY}!")], lead=0.05, tail=0.15),
] + [dict(kind='song', i=i, code=c, lines=[L(t)], lead=0.05, tail=0.12) for i, (c, t) in enumerate(EP['song'])] + [
    dict(kind='sing', lines=[L(EP['sing'])], lead=0.05, tail=0.15),
    dict(kind='friend', lines=[L(f"{who_name} says {sound}!", 'n', NV, 1.0)], lead=0.05, tail=0.15),
    dict(kind='end', lines=[L(f"This is the way we {WAY}, every single day!")], lead=0.05, tail=0.55),
]

BG = make_bg()
scenes, voice, total = build_timeline(scenes, gap=0.12, lead=0.05)
assert 18 <= total <= 26, total
# sway / bounce frequencies chosen so they complete whole cycles over the clip (seamless loop)
SW = 2 * math.pi * max(1, round(total * 0.38)) / total
BO = 2 * math.pi * max(1, round(total * 0.80)) / total

_cache = {}
def C(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def bubble(s):
    return C(('b', s), lambda: bubble_img(s, 60, YEL, BUBBLE, maxw=860, weight=700))

def label(s):
    return C(('n', s), lambda: text_img(s, 84, (255, 255, 255, 255), NAVY, 8, weight=800))

def char(im, who, x, by, scale, talking, t):
    m = who in talking and (int(t * 10) % 2 == 0)
    b = (t % 3.4) < 0.13 and 0.3 < t < total - 0.3
    sway = math.sin(t * SW + (1 if who == 'gran' else 0)) * 6
    paste_bottom(im, SPR[(who, m, b)], x, by + sway, scale)

def zoom(im, z, cx, cy):
    if abs(z - 1) < 1e-3:
        return im
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))

def smooth(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def hook_layout(im, t, talking, wob):
    char(im, 'leo', 330, 1870, 1.35, talking, t)
    paste_center(im, emoji(EP['song'][0][0], 400, 'e2'), 720, 820, wob)
    paste_bottom(im, rooster, 900, 1840, 0.7)

def frame(t):
    im = BG.copy()
    sc = next((s for s in scenes if s['t0'] <= t < s['t1']), scenes[-1])
    lt, dur = t - sc['t0'], sc['t1'] - sc['t0']
    talking = mouth_open(sc['spans'], t)
    line = sc['lines'][0][0]
    k = sc['kind']
    wob = 1 + 0.04 * math.sin(t * BO)
    z, fx, fy = 1.0, 540, 960
    if k in ('hook', 'end'):
        hook_layout(im, t, talking, wob)
        if k == 'hook':
            a = smooth(lt / 0.25)  # bubble pops in at the very start
            if a > 0: paste_center(im, bubble(line), 540, 420, a * (0.6 + 0.4 * a))
            z, fx, fy = 1.12 - 0.12 * smooth(lt / dur), 440, 1100   # zoom out from Leo
        else:
            a = 1 - smooth((lt - (dur - 0.55)) / 0.35)   # bubble fully gone ~0.2 s before the loop point
            if a > 0.02: paste_center(im, bubble(line), 540, 420, pop_scale(lt) * (0.6 + 0.4 * a))
            half = dur / 2
            # first half: punch-in on the action, second half: settle back to the opening framing
            if lt < half:
                z, fx, fy = 1.0 + 0.10 * smooth(lt / 0.4), 700, 900
            else:
                z, fx, fy = 1.10 + 0.02 * smooth((lt - half) / (dur - half - 0.05)), 440 + 260 * (1 - smooth((lt - half) / 0.8)), 1100 - 200 * (1 - smooth((lt - half) / 0.8))
    elif k == 'refrain':
        paste_center(im, emoji(EP['song'][0][0], 640, 'e2'), 540, 900, pop_scale(lt) * wob)
        paste_center(im, bubble(line), 540, 420, 1)
        char(im, 'leo', 190, 1860, 0.55, talking, t)
        z, fx, fy = 1.0 + 0.08 * smooth(lt / dur), 540, 900
    elif k == 'song':
        code = sc['code']
        if sc['i'] % 2 == 0:
            paste_center(im, emoji(code, 480, 'e2'), 560, 860, pop_scale(lt) * wob)
            char(im, 'leo', 200, 1860, 0.6, talking, t)
            z, fx, fy = 1.08 - 0.08 * smooth(lt / dur), 560, 860
        else:
            paste_center(im, emoji(code, 420, 'e2'), 730, 900, pop_scale(lt) * wob)
            char(im, 'leo', 320, 1880, 1.0, talking, t)
            z, fx, fy = 1.0 + 0.08 * smooth(lt / dur), 500, 1100
        paste_center(im, bubble(line), 540, 420, pop_scale(lt - 0.05))
        paste_bottom(im, rooster, 930, 1830, 0.55)
    elif k == 'sing':
        jump = abs(math.sin(lt * 5.5)) * 40
        paste_center(im, bubble(line), 540, 440, pop_scale(lt))
        char(im, 'leo', 340, 1830 - jump, 1.05, talking, t)
        char(im, 'gran', 790, 1760, 0.95, set(), t)
        half = dur / 2
        z, fx, fy = (1.0, 540, 1300) if lt < half else (1.12, 360, 1350)   # cut-in on Leo mid-line
    elif k == 'friend':
        hop = abs(math.sin(lt * 6)) * 40
        paste_center(im, label(friend_name), 540, 450, pop_scale(lt))
        paste_center(im, emoji(friend_code, 600, 'e2'), 540, 930 - hop, pop_scale(lt - 0.05))
        paste_center(im, bubble(line), 540, 1400, 1)
        z, fx, fy = 1.06, 540, 930
    return zoom(im, z, fx, fy)

# ---------------- audio ----------------
# "Here We Go Round the Mulberry Bush" (traditional), 6/8 feel, in C
mel = [('C4', 1), ('C4', .5), ('C4', 1), ('E4', .5), ('G4', 1), ('G4', .5), ('E4', 1), ('C4', .5),
       ('D4', 1), ('D4', .5), ('D4', 1.5), ('B3', 1), ('G3', .5), ('G3', 1.5),
       ('C4', 1), ('C4', .5), ('C4', 1), ('E4', .5), ('G4', 1), ('G4', .5), ('E4', 1), ('C4', .5),
       ('D4', 1.5), ('G3', 1.5), ('C4', 3)]
audio = music(total + 1.0, mel, bpm=132, vol=0.075)[:int(total * SR)]
fl = int(SR * 0.08)
audio[:fl] *= np.linspace(0, 1, fl); audio[-fl:] *= np.linspace(1, 0, fl)   # no clicks at the loop point
audio[:len(voice)] += voice
for s in scenes:
    if s['kind'] in ('song', 'friend', 'refrain'):
        p = sfx_pop(); i = int(s['t0'] * SR); audio[i:i + len(p)] += p[:len(audio) - i]

if __name__ == '__main__':
    print('total', round(total, 2), [(round(s['t0'], 2), s['kind']) for s in scenes])
    if len(sys.argv) > 2 and sys.argv[2] != 'render':
        for tt in sys.argv[2].split(','):
            frame(float(tt)).convert('RGB').save(S + f'out/leo2_{sys.argv[3]}_prev_{tt}.png')
    else:
        render(sys.argv[1], total, frame, audio)

import os
import sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import leo_chars

OUT = sys.argv[1] if len(sys.argv) > 1 else S + 'out/little_leo_ep02_brush_teeth.mp4'
GV, LV, NV = 'bf_emma', 'af_sky', 'af_heart'   # Grandma Rosie, Leo, singer
NAVY = (43, 57, 144, 255)
BUBBLE = (35, 37, 99, 245)
YEL = (255, 228, 92, 255)

SPR = {}
for who, fn in (('leo', leo_chars.leo), ('gran', leo_chars.grandma)):
    for m in (False, True):
        for b in (False, True):
            SPR[(who, m, b)] = fn(mouth=m, blink=b)
rooster = emoji('1f413', 230, 'e2').transpose(Image.FLIP_LEFT_RIGHT)

def make_bg():
    arr = np.zeros((H, W, 4), np.uint8); arr[..., 3] = 255
    top, bot = np.array([119, 198, 254]), np.array([190, 230, 254])
    g = np.linspace(0, 1, 1450)[:, None]
    arr[:1450, :, :3] = (top * (1 - g) + bot * g).astype(np.uint8)[:, None, :]
    arr[1450:, :, :3] = bot
    bg = Image.fromarray(arr, 'RGBA'); dr = ImageDraw.Draw(bg)
    dr.ellipse((60, 170, 240, 350), fill=(253, 224, 90, 255))
    cloud(dr, 470, 270, 1.1); cloud(dr, 820, 520, 0.95); cloud(dr, 210, 620, 0.7); cloud(dr, 900, 150, 0.6)
    # hills
    dr.ellipse((-600, 1380, 900, 2200), fill=(124, 216, 85, 255))
    dr.ellipse((400, 1400, 1800, 2200), fill=(124, 216, 85, 255))
    # barn
    OL = (90, 30, 30, 255)
    dr.rectangle((700, 1270, 975, 1560), fill=(214, 52, 48, 255))
    dr.polygon([(670, 1275), (838, 1160), (1005, 1275)], fill=(160, 35, 35, 255))
    dr.rectangle((790, 1400, 885, 1560), fill=(255, 255, 255, 255))
    dr.rectangle((800, 1410, 875, 1560), fill=(214, 52, 48, 255))
    dr.line((800, 1410, 875, 1560), fill=(255, 255, 255, 255), width=8)
    dr.line((875, 1410, 800, 1560), fill=(255, 255, 255, 255), width=8)
    # fence
    fc, fo = (240, 220, 178, 255), (165, 132, 90, 255)
    for y in (1575, 1635):
        dr.rectangle((0, y, W, y + 26), fill=fc, outline=fo, width=3)
    for x in range(-20, W + 40, 92):
        dr.rounded_rectangle((x, 1535, x + 34, 1700), 12, fill=fc, outline=fo, width=3)
    # ground
    dr.rectangle((0, 1690, W, H), fill=(78, 173, 62, 255))
    rnd = random.Random(3)
    cols = [(178, 120, 240, 255), (255, 120, 160, 255), (255, 255, 255, 255), (255, 140, 60, 255)]
    for _ in range(24):
        flower(dr, rnd.randint(20, 1060), rnd.randint(1730, 1900), rnd.randint(13, 18), rnd.choice(cols))
    # header pill
    t = text_img("Little Leo's Farm Friends", 48, (224, 112, 53, 255), weight=700)
    pw = t.width + 70
    dr.rounded_rectangle((540 - pw // 2, 192, 540 + pw // 2, 272), 40, fill=(255, 255, 255, 255), outline=(224, 112, 53, 255), width=6)
    bg.alpha_composite(t, (540 - t.width // 2, 200))
    return bg

BG = make_bg()

scenes = [
    dict(kind='duo', title='Brush Your Teeth!', lines=[("Leo! It's time to brush your teeth!", GV, 0.9, 'gran')]),
    dict(kind='duo', title='Brush Your Teeth!', lines=[("Why do we brush, Grandma?", LV, 1.0, 'leo'),
                                                       ("To keep your smile happy and strong!", GV, 0.9, 'gran')]),
    dict(kind='friend', name='DAISY THE COW', code='1f404', lines=[("Even Daisy the cow likes a clean smile. Moo!", NV, 0.95, 'n')]),
    dict(kind='song', code='1faa5', lines=[("Brush, brush, brush your teeth.", NV, 0.85, 'n')]),
    dict(kind='song', code='1f9b7', lines=[("Up and down, and round and round.", NV, 0.85, 'n')]),
    dict(kind='song', code='1f4a7', lines=[("Rinse with water, splish, splash!", NV, 0.85, 'n')]),
    dict(kind='song', code='1f601', lines=[("Now show me your shiny smile!", NV, 0.85, 'n')]),
    dict(kind='sing', lines=[("Brush, brush, brush your teeth, in the morning and at night!", NV, 0.85, 'leo')], tail=0.4),
    dict(kind='end', lines=[("What a shiny smile, Leo! See you tomorrow!", GV, 0.9, 'gran')], tail=1.3),
]
scenes, voice, total = build_timeline(scenes, lead=0.35)

_cache = {}
def C(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def title(s):
    return C(('t', s), lambda: text_img(s, 92, (255, 217, 59, 255), (154, 74, 16, 255), 9, weight=800, maxw=960))
def caption(s):
    return C(('c', s), lambda: text_img(s, 70, (255, 255, 255, 255), NAVY, 8, weight=800, maxw=880))
def bubble(s):
    return C(('b', s), lambda: bubble_img(s, 60, YEL, BUBBLE, maxw=820, weight=700))

def blinking(t, off=0.0):
    return ((t + off) % 3.4) < 0.13

def char(im, who, x, by, scale, talking, t):
    m = who in talking and (int(t * 10) % 2 == 0)
    b = blinking(t, 1.1 if who == 'gran' else 0)
    sway = math.sin(t * 2.4 + (1 if who == 'gran' else 0)) * 6
    paste_bottom(im, SPR[(who, m, b)], x, by + sway, scale)

def notes(im, t, xs=(850, 960), y0=900):
    for i, x in enumerate(xs):
        ph = (t * 0.6 + i * 0.5) % 1
        paste_center(im, emoji('1f3b5', 90, 'e2'), x, y0 - ph * 260, 1, alpha=math.sin(ph * math.pi))

def frame(t):
    im = BG.copy()
    sc = next((s for s in scenes if s['t0'] <= t < s['t1']), scenes[-1])
    lt = t - sc['t0']
    talking = mouth_open(sc['spans'], t)
    cur = next((sp for sp in sc['spans'] if sp[0] - 0.2 <= t), sc['spans'][0])
    for sp in sc['spans']:
        if t >= sp[0] - 0.2: cur = sp
    line = sc['lines'][sc['spans'].index(cur)][0]
    k = sc['kind']
    if k in ('duo', 'end'):
        char(im, 'leo', 330, 1800, 1.0, talking, t)
        char(im, 'gran', 770, 1725, 1.0, talking, t)
        paste_bottom(im, rooster, 560, 1815, 0.9)
        if k == 'duo':
            paste_center(im, title(sc['title']), 540, 425, pop_scale(lt) if sc is scenes[0] else 1)
            paste_center(im, caption(line), 540, 630, 1)
        else:
            sub = C('sub', lambda: text_img('SUBSCRIBE for more songs!', 56, (229, 51, 63, 255), (255, 255, 255, 255), 6, weight=800))
            paste_center(im, sub, 540, 400, pop_scale(lt))
            paste_center(im, caption(line), 540, 560, 1)
    elif k == 'friend':
        nm = C(('n', sc['name']), lambda: text_img(sc['name'], 84, (255, 255, 255, 255), NAVY, 8, weight=800))
        paste_center(im, nm, 540, 470, pop_scale(lt))
        hop = abs(math.sin(lt * 4)) * 30
        paste_center(im, emoji(sc['code'], 420, 'e2'), 540, 860 - hop, pop_scale(lt - 0.1))
        paste_center(im, caption(line), 540, 1250, 1)
        char(im, 'leo', 200, 1830, 0.45, talking, t)
        paste_bottom(im, rooster, 920, 1820, 0.6)
    elif k == 'song':
        wob = 1 + 0.05 * math.sin(lt * 7)
        paste_center(im, emoji(sc['code'], 400, 'e2'), 540, 760, pop_scale(lt) * wob)
        paste_center(im, bubble(line), 540, 1130, pop_scale(lt - 0.1))
        notes(im, t)
        char(im, 'leo', 200, 1830, 0.45, {'leo'} if talking else set(), t)
        paste_bottom(im, rooster, 920, 1820, 0.6)
    elif k == 'sing':
        sa = C('sa', lambda: text_img('Sing along!', 92, (255, 217, 59, 255), (154, 74, 16, 255), 9, weight=800))
        paste_center(im, sa, 540, 420, pop_scale(lt))
        paste_center(im, bubble(line), 540, 640, 1)
        jump = abs(math.sin(lt * 5)) * 40
        char(im, 'leo', 470, 1760 - jump, 0.95, talking, t)
        paste_bottom(im, rooster, 810, 1800 - abs(math.sin(lt * 5 + 1)) * 30, 0.95)
        notes(im, t, (150, 930), y0=1250)
    return im

mel = [('C4', 1), ('C4', 1), ('G4', 1), ('G4', 1), ('A4', 1), ('A4', 1), ('G4', 2),
       ('F4', 1), ('F4', 1), ('E4', 1), ('E4', 1), ('D4', 1), ('D4', 1), ('C4', 2)]
audio = music(total, mel, bpm=116, vol=0.06)
audio[:len(voice)] += voice
for s in scenes:
    if s['kind'] in ('song', 'friend'):
        p = sfx_pop(); i = int(s['t0'] * SR); audio[i:i + len(p)] += p[:len(audio) - i]
    if s['kind'] in ('sing', 'end'):
        p = sfx_sparkle(); i = int(s['t0'] * SR); audio[i:i + len(p)] += p[:len(audio) - i]

if __name__ == '__main__':
    if len(sys.argv) > 2:
        print([(round(s['t0'], 2), s['kind']) for s in scenes], total)
        for tt in sys.argv[2].split(','):
            frame(float(tt)).convert('RGB').save(S + f'out/leo_prev_{tt}.png')
    else:
        render(OUT, total, frame, audio)
        print('total', total, [(round(s['t0'], 2), s['kind']) for s in scenes])

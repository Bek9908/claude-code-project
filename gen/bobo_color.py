import os
import sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

COLORS = {
 'blue':   dict(fill=(59,130,246,255), dark=(30,64,175,255), ring=(96,165,250,255),
                items=[('1f433','blue whale','A blue whale! Splash, splash!'),('1fad0','blueberries','Yummy blueberries!'),('1f699','blue car','A blue car! Beep, beep!')]),
 'yellow': dict(fill=(250,204,21,255), dark=(161,98,7,255), ring=(253,224,71,255),
                items=[('1f34c','yellow banana','A yellow banana! Yum, yum!'),('1f424','yellow chick','A little yellow chick! Peep, peep!'),('1f33b','yellow sunflower','A big yellow sunflower!')]),
 'green':  dict(fill=(34,197,94,255), dark=(21,128,61,255), ring=(74,222,128,255),
                items=[('1f438','green frog','A green frog! Ribbit, ribbit!'),('1f34f','green apple','A crunchy green apple!'),('1f966','green broccoli','Green broccoli! Like a little tree!')]),
 'orange': dict(fill=(249,115,22,255), dark=(194,65,12,255), ring=(251,146,60,255),
                items=[('1f34a','orange','A juicy orange!'),('1f955','orange carrot','A crunchy orange carrot!'),('1f98a','orange fox','An orange fox! Hello, fox!')]),
 'purple': dict(fill=(147,51,234,255), dark=(88,28,135,255), ring=(192,132,252,255),
                items=[('1f347','purple grapes','Sweet purple grapes!'),('1f346','purple eggplant','A big purple eggplant!'),('2602','purple umbrella','A purple umbrella! Drip, drop!')]),
}
COLOR = sys.argv[3] if len(sys.argv) > 3 else 'blue'
CFG = COLORS[COLOR]
OUT = sys.argv[1] if len(sys.argv) > 1 else S + f'out/Bobo_Short_Color_{COLOR.title()}.mp4'
V = 'af_heart'
NAVY = (43, 57, 144, 255)
BLUE = CFG['fill']
DARKBLUE = CFG['dark']

bobo = Image.open(A + 'bobo_raw.png').convert('RGBA')

# ---------- static background ----------
def make_bg():
    bg = Image.new('RGBA', (W, H))
    top, bot = np.array([253, 213, 120]), np.array([254, 236, 190])
    g = np.linspace(0, 1, 1450)[:, None]
    grad = (top * (1 - g) + bot * g).astype(np.uint8)
    arr = np.zeros((H, W, 4), np.uint8); arr[..., 3] = 255
    arr[:1450, :, :3] = grad[:, None, :]
    arr[1450:, :, :3] = bot
    bg = Image.fromarray(arr, 'RGBA')
    dr = ImageDraw.Draw(bg)
    dr.ellipse((800, 150, 1000, 350), fill=(253, 224, 90, 255))
    cloud(dr, 140, 270, 1.15); cloud(dr, 580, 180, 1.0); cloud(dr, 840, 520, 0.85); cloud(dr, 110, 650, 0.7)
    # hills
    dr.ellipse((-500, 1400, 800, 2300), fill=(140, 213, 109, 255))
    dr.ellipse((500, 1420, 1700, 2300), fill=(140, 213, 109, 255))
    dr.ellipse((-700, 1560, 1800, 2700), fill=(90, 169, 70, 255))
    rnd = random.Random(7)
    cols = [(178, 120, 240, 255), (255, 120, 160, 255), (255, 255, 255, 255), (255, 140, 60, 255)]
    for _ in range(26):
        x, y = rnd.randint(20, 1060), rnd.randint(1640, 1890)
        flower(dr, x, y, rnd.randint(13, 18), rnd.choice(cols))
    head = text_img('Bobo & Friends', 54, (123, 92, 214, 255), (255, 255, 255, 255), 7, weight=800)
    bg.alpha_composite(head, (W // 2 - head.width // 2, 195))
    return bg

BG = make_bg()

items = CFG['items']

scenes = [
    dict(kind='intro', title=f'Color {COLOR}!', lines=[(f"Hi friends! It's me, Bobo! Today's color is {COLOR}!", V, 0.95, 'bobo')]),
    dict(kind='big', title='Learn colors!', lines=[(f"{COLOR.title()}! Can you say {COLOR}?", V, 0.9, 'n')], tail=0.4),
]
for code, label, line in items:
    scenes.append(dict(kind='item', code=code, label=label, lines=[(line, V, 0.95, 'n')], tail=0.35))
scenes.append(dict(kind='outro', title=f'Find something {COLOR}!', lines=[(f"Now you try! Find something {COLOR}! Bye-bye!", V, 0.95, 'bobo')], tail=1.2))

scenes, voice, total = build_timeline(scenes, lead=0.35)

ring_cache = {}
def item_card(code):
    if code not in ring_cache:
        c = Image.new('RGBA', (640, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
        d.ellipse((0, 0, 639, 639), fill=(239, 75, 75, 0))
        d.ellipse((0, 0, 639, 639), fill=CFG['ring'])
        d.ellipse((26, 26, 613, 613), fill=(255, 255, 255, 255))
        e = emoji(code, 430, 'e3'); c.alpha_composite(e, (105, 105))
        ring_cache[code] = c
    return ring_cache[code]

big_blue = Image.new('RGBA', (500, 500), (0, 0, 0, 0))
d = ImageDraw.Draw(big_blue); d.ellipse((0, 0, 499, 499), fill=(255, 255, 255, 255)); d.ellipse((14, 14, 485, 485), fill=BLUE)
t = text_img(COLOR.upper(), 120 if len(COLOR) < 6 else 96, (255, 255, 255, 255), DARKBLUE, 8, weight=900)
big_blue.alpha_composite(t, (250 - t.width // 2, 250 - t.height // 2))

titles = {}
def title_img(s):
    if s not in titles:
        titles[s] = text_img(s, 84, NAVY, (255, 255, 255, 255), 8, maxw=880, weight=800)
    return titles[s]
sub = text_img('SUBSCRIBE for more!', 50, (229, 51, 63, 255), (255, 255, 255, 255), 6, weight=800)
labels = {code: text_img(label, 92, (255, 255, 255, 255), NAVY, 9, weight=800) for code, label, _ in items}

def frame(t):
    im = BG.copy()
    sc = next((s for s in scenes if s['t0'] <= t < s['t1']), scenes[-1])
    lt = t - sc['t0']
    talking = mouth_open(sc['spans'], t)
    bob = math.sin(t * 2 * math.pi * 0.9) * 10
    k = sc['kind']
    if k in ('intro', 'outro'):
        sc_ = 0.95 + (0.03 * math.sin(t * 14) if 'bobo' in talking else 0)
        paste_bottom(im, bobo, 540, 1800 + bob, sc_ * pop_scale(lt + (0.35 if k == 'outro' else 0)))
        ti = title_img(sc['title'])
        paste_center(im, ti, 540, 400 + ti.height / 2 - 50, pop_scale(lt))
        if k == 'outro':
            paste_center(im, sub, 540, 420 + ti.height + 20, pop_scale(lt - 0.5))
            # sparkles
            for i, (x, y) in enumerate([(170, 900), (900, 980), (220, 1300), (880, 1350)]):
                ph = (t * 1.5 + i * 0.25) % 1
                paste_center(im, emoji('2728', 90, 'e3'), x, y, 0.6 + 0.4 * math.sin(ph * math.pi), 1)
    else:
        paste_bottom(im, bobo, 190, 1840 + bob, 0.42)
        if k == 'big':
            paste_center(im, title_img(sc['title']), 540, 410, pop_scale(lt))
            pulse = 1 + 0.04 * math.sin(lt * 6)
            paste_center(im, big_blue, 540, 960, pop_scale(lt - 0.15) * pulse)
        else:
            wob = math.sin(lt * 3) * 0.02
            paste_center(im, item_card(sc['code']), 540, 900, pop_scale(lt) * (1 + wob))
            paste_center(im, labels[sc['code']], 540, 1370, pop_scale(lt - 0.25))
    return im

# audio mix
mel = [('E4', 1), ('G4', 1), ('C5', 1), ('G4', 1), ('A4', 1), ('G4', 1), ('E4', 2),
       ('D4', 1), ('E4', 1), ('G4', 1), ('E4', 1), ('D4', 1), ('C4', 1), ('D4', 2)]
audio = music(total, mel, bpm=108, vol=0.06)
audio[:len(voice)] += voice
for s in scenes:
    p = sfx_pop() if s['kind'] in ('item', 'big') else sfx_sparkle()
    i = int(s['t0'] * SR); audio[i:i + len(p)] += p[:len(audio) - i]

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] != 'render':
        for tt in sys.argv[2].split(','):
            frame(float(tt)).convert('RGB').save(S + f'out/bobo_{COLOR}_prev_{tt}.png')
    else:
        os.makedirs(S + 'out', exist_ok=True)
        render(OUT, total, frame, audio)
        print('total', total, [(round(s['t0'], 2), s['kind']) for s in scenes])

import os
import sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import leo_chars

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
    # hills
    hill = (70, 140, 70, 255) if night else (124, 216, 85, 255)
    dr.ellipse((-600, 1380, 900, 2200), fill=hill)
    dr.ellipse((400, 1400, 1800, 2200), fill=hill)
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
    dr.rectangle((0, 1690, W, H), fill=(50, 115, 50, 255) if night else (78, 173, 62, 255))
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


EPS = {
 'ep02': dict(file='little_leo_ep02_brush_teeth', title='Brush Your Teeth!',
   intro=[("Leo! It's time to brush your teeth!", 'gran')],
   ask=[("Why do we brush, Grandma?", 'leo'), ("To keep your smile happy and strong!", 'gran')],
   friend=('DAISY THE COW', '1f404', "Even Daisy the cow likes a clean smile. Moo!"),
   song=[('1faa5', "Brush, brush, brush your teeth."), ('1f9b7', "Up and down, and round and round."),
         ('1f4a7', "Rinse with water, splish, splash!"), ('1f601', "Now show me your shiny smile!")],
   sing="Brush, brush, brush your teeth, in the morning and at night!",
   end="What a shiny smile, Leo! See you tomorrow!"),
 'ep03': dict(file='little_leo_ep03_wash_hands', title='Wash Your Hands!',
   intro=[("Leo, your hands are muddy! Let's wash them!", 'gran')],
   ask=[("Why do we wash our hands, Grandma?", 'leo'), ("To wash the tiny germs away!", 'gran')],
   friend=('PIP THE PIG', '1f416', "Pip the pig loves mud, but he washes too. Oink!"),
   song=[('1f6b0', "Turn on the water, nice and slow."), ('1f9fc', "Soap, soap, bubbles grow!"),
         ('1f450', "Scrub your fingers, one, two, three."), ('2728', "Clean little hands, look at me!")],
   sing="Wash, wash, wash your hands, before you eat and after play!",
   end="Clean hands, happy Leo! See you tomorrow!"),
 'ep04': dict(file='little_leo_ep04_eat_veggies', title='Eat Your Veggies!',
   intro=[("Lunch time, Leo! Look at all these yummy veggies!", 'gran')],
   ask=[("Why do we eat veggies, Grandma?", 'leo'), ("They help you grow big and strong!", 'gran')],
   friend=('BENNY THE BUNNY', '1f407', "Benny the bunny loves his crunchy carrots!"),
   song=[('1f955', "Crunchy carrots, crunch, crunch, crunch!"), ('1f966', "Little green trees for my lunch!"),
         ('1f345', "Red tomatoes, round and sweet."), ('1f4aa', "Veggies make me big and strong!")],
   sing="Yum, yum, eat your veggies, every color every day!",
   end="Great job, Leo! A clean plate! See you tomorrow!"),
 'ep05': dict(file='little_leo_ep05_bath_time', title='Bath Time!',
   intro=[("Splish splash, Leo! It's bath time!", 'gran')],
   ask=[("Can my duck come too, Grandma?", 'leo'), ("Of course! Bath time is fun time!", 'gran')],
   friend=('DOTTIE THE DUCK', '1f986', "Dottie the duck loves the water. Quack, quack!"),
   song=[('1f6c1', "Warm water in the tub."), ('1fae7', "Bubbles, bubbles, rub-a-dub!"),
         ('1f9fd', "Wash your tummy, wash your toes."), ('1f60a', "Clean and fresh from head to nose!")],
   sing="Splish, splash, bath time, bubbles all around!",
   end="All clean and cozy, Leo! See you tomorrow!"),
 'ep06': dict(file='little_leo_ep06_bedtime', title='Bedtime!', night=True,
   intro=[("The moon is up, Leo. Time for bed!", 'gran')],
   ask=[("Can we read a story first, Grandma?", 'leo'), ("Yes, one little story, then sleep!", 'gran')],
   friend=('OLLIE THE OWL', '1f989', "Ollie the owl says: hoo, hoo, good night!"),
   song=[('1f4d6', "Read a story, nice and slow."), ('1f9f8', "Hug your teddy, off we go."),
         ('2b50', "Twinkle, twinkle, stars so bright."), ('1f4a4', "Close your eyes, and say good night.")],
   sing="Good night, good night, sleep tight, see you in the morning light!",
   end="Sweet dreams, Leo! Good night, friends!"),
 'ep07': dict(file='little_leo_ep07_drink_water', title='Drink Your Water!',
   intro=[("Phew, Leo! After playing, let's drink some water!", 'gran')],
   ask=[("Why do we drink water, Grandma?", 'leo'), ("Water helps your body feel happy and strong!", 'gran')],
   friend=('GERTY THE GOAT', '1f410', "Gerty the goat drinks her water too. Maa!"),
   song=[('1f964', "Take a cup and fill it up."), ('1f4a7', "Drip, drop, water drop!"),
         ('1f95b', "Sip, sip, sip it slow."), ('1f4aa', "Water helps me run and grow!")],
   sing="Glug, glug, drink your water, every single day!",
   end="Ahh, that feels good, Leo! See you tomorrow!"),
 'ep08': dict(file='little_leo_ep08_tidy_up', title='Tidy Up Time!',
   intro=[("Oh my, Leo! Toys everywhere! It's tidy up time!", 'gran')],
   ask=[("Do I have to, Grandma?", 'leo'), ("Yes! And we can make it a game!", 'gran')],
   friend=('SAMMY THE SHEEP', '1f411', "Sammy the sheep helps tidy up the barn. Baa!"),
   song=[('1f9f8', "Teddy goes back on the bed."), ('1f9fa', "Blocks go in the basket, red!"),
         ('1f4da', "Books go on the shelf so neat."), ('2728', "Tidy room, now that's a treat!")],
   sing="Tidy up, tidy up, everybody help to tidy up!",
   end="Wow, so clean! Great job, Leo! See you tomorrow!"),
 'ep09': dict(file='little_leo_ep09_please_thank_you', title='Please and Thank You!',
   intro=[("Leo, what are the magic words?", 'gran')],
   ask=[("Please and thank you, Grandma!", 'leo'), ("Yes! Kind words make everyone smile!", 'gran')],
   friend=('HENNY THE HEN', '1f414', "Henny the hen always says thank you. Cluck, cluck!"),
   song=[('1f36a', "May I have a cookie, please?"), ('1f64f', "Thank you, thank you, if you please!"),
         ('1f91d', "Help a friend and share a hand."), ('1f49b', "Kind words are the best in the land!")],
   sing="Please and thank you, magic words, say them every day!",
   end="You are so kind, Leo! See you tomorrow!"),
 'ep10': dict(file='little_leo_ep10_get_dressed', title='Get Dressed!',
   intro=[("Good morning, Leo! Let's get dressed for the farm!", 'gran')],
   ask=[("Can I do it all by myself, Grandma?", 'leo'), ("Of course! One piece at a time!", 'gran')],
   friend=('POLLY THE PONY', '1f434', "Polly the pony is ready to go. Neigh!"),
   song=[('1f455', "Shirt goes over, pop your head."), ('1f456', "Pants go on, one leg, two legs!"),
         ('1f9e6', "Socks on feet, so soft and warm."), ('1f45f', "Shoes on, ready for the farm!")],
   sing="Shirt, pants, socks and shoes, I can get dressed by myself!",
   end="You did it all by yourself, Leo! See you tomorrow!"),
 'ep11': dict(file='little_leo_ep11_move_and_play', title='Move and Play!',
   intro=[("The sun is shining, Leo! Let's go play outside!", 'gran')],
   ask=[("Can Rocky play with us, Grandma?", 'leo'), ("Yes! Moving makes us strong and happy!", 'gran')],
   friend=('ROCKY THE DOG', '1f415', "Rocky the dog loves to run and play. Woof, woof!"),
   song=[('1f3c3', "Run, run, run around."), ('1f938', "Jump up high, then touch the ground!"),
         ('26bd', "Kick the ball, one, two, three."), ('2600', "Playing in the sun with me!")],
   sing="Run and jump and play outside, moving makes us strong!",
   end="What a fun day, Leo! See you tomorrow!"),
 'ep12': dict(file='little_leo_ep12_sharing', title='Sharing Is Caring!',
   intro=[("Leo, Kitty wants to play too. Can you share?", 'gran')],
   ask=[("Why should I share, Grandma?", 'leo'), ("Because sharing makes friends happy!", 'gran')],
   friend=('KITTY THE CAT', '1f408', "Kitty the cat loves to play with friends. Meow!"),
   song=[('1f34e', "One for you and one for me."), ('1f388', "Share the balloon, happy as can be!"),
         ('1f9f8', "Take a turn and pass it on."), ('1f917', "Sharing friends, we sing along!")],
   sing="Sharing is caring, share with your friends today!",
   end="You are a great friend, Leo! See you tomorrow!"),
 'ep13': dict(file='little_leo_ep13_say_sorry', title='Say Sorry!',
   intro=[("Oops! Leo bumped into Frankie's block tower!", 'gran')],
   ask=[("What should I say, Grandma?", 'leo'), ("Say sorry, and help to fix it!", 'gran')],
   friend=('FRANKIE THE FROG', '1f438', "Frankie the frog says: that's okay! Ribbit!"),
   song=[('1f622', "Oh no, my friend is sad."), ('1f4ac', "Say I'm sorry, I feel bad."),
         ('1f91d', "Help to fix it, hand in hand."), ('1f917', "Now we're friends again, so grand!")],
   sing="I'm sorry, I'm sorry, let's be friends again!",
   end="That was so kind, Leo! See you tomorrow!"),
 'ep14': dict(file='little_leo_ep14_cover_sneeze', title='Cover Your Sneeze!',
   intro=[("Ah... ah... achoo! Leo, cover your sneeze!", 'gran')],
   ask=[("How do I do it, Grandma?", 'leo'), ("Sneeze into your elbow, like this!", 'gran')],
   friend=('MILO THE MOUSE', '1f401', "Milo the mouse covers his tiny sneeze. Squeak!"),
   song=[('1f927', "Ah, ah, ah, achoo!"), ('1f4aa', "Cover with your elbow, that's what we do!"),
         ('1f9fb', "Use a tissue, throw it away."), ('1f9fc', "Wash your hands, hip hip hooray!")],
   sing="Cover your sneeze, cover your cough, keep the germs away!",
   end="Bless you, Leo! See you tomorrow!"),
 'ep15': dict(file='little_leo_ep15_wait_your_turn', title='Wait Your Turn!',
   intro=[("Look, Leo! Everyone wants to go down the slide!", 'gran')],
   ask=[("But I want to go first, Grandma!", 'leo'), ("Let's wait our turn, one by one!", 'gran')],
   friend=('CHIRPY THE CHICK', '1f425', "Chirpy the chick waits his turn too. Cheep, cheep!"),
   song=[('1f6dd', "One friend goes down the slide."), ('23f3', "Wait, wait, stand aside."),
         ('1f64b', "Now it's my turn, here I go!"), ('1f44f', "Taking turns is fun, you know!")],
   sing="Wait your turn, wait your turn, everyone gets a go!",
   end="Great waiting, Leo! See you tomorrow!"),
 'ep16': dict(file='little_leo_ep16_helping', title='Little Helper!',
   intro=[("Leo, can you help me set the table?", 'gran')],
   ask=[("Yes! I'm a big helper, Grandma!", 'leo'), ("Helping makes everyone happy!", 'gran')],
   friend=('OZZIE THE OX', '1f402', "Ozzie the ox is a big farm helper. Moo!"),
   song=[('1f37d', "Plates and spoons go on the table."), ('1f9f9', "Sweep the floor, I am able!"),
         ('1f33b', "Water the flowers, drip, drop."), ('1f49d', "Helping hands, we never stop!")],
   sing="I can help, I can help, helping hands every day!",
   end="Thank you, my little helper! See you tomorrow!"),
}
EP = EPS[sys.argv[3] if len(sys.argv) > 3 else 'ep02']
VO = {'gran': (GV, 0.9), 'leo': (LV, 1.0)}
scenes = [
    dict(kind='duo', title=EP['title'], lines=[(t, VO[w][0], VO[w][1], w) for t, w in EP['intro']]),
    dict(kind='duo', title=EP['title'], lines=[(t, VO[w][0], VO[w][1], w) for t, w in EP['ask']]),
    dict(kind='friend', name=EP['friend'][0], code=EP['friend'][1], lines=[(EP['friend'][2], NV, 0.95, 'n')]),
] + [dict(kind='song', code=c, lines=[(t, NV, 0.85, 'n')]) for c, t in EP['song']] + [
    dict(kind='sing', lines=[(EP['sing'], NV, 0.85, 'leo')], tail=0.4),
    dict(kind='end', lines=[(EP['end'], GV, 0.9, 'gran')], tail=1.3),
]
BG = make_bg()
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
    if len(sys.argv) > 2 and sys.argv[2] != 'render':
        print([(round(s['t0'], 2), s['kind']) for s in scenes], total)
        for tt in sys.argv[2].split(','):
            frame(float(tt)).convert('RGB').save(S + f'out/leo_{sys.argv[3]}_prev_{tt}.png')
    else:
        render(sys.argv[1], total, frame, audio)
        print('total', total, [(round(s['t0'], 2), s['kind']) for s in scenes])

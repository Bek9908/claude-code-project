import os
from PIL import Image, ImageDraw

F = 3  # supersampling
OL = (70, 50, 45, 255)
SKIN = (253, 217, 184, 255)
CHEEK = (247, 161, 168, 255)

def _s(pts):
    return [(x * F, y * F) for x, y in pts]

def _box(b):
    return tuple(v * F for v in b)

def _eye(d, cx, cy, rx, ry, closed, ir=None):
    if closed:
        d.arc(_box((cx - rx, cy - ry * 0.6, cx + rx, cy + ry * 0.6)), 20, 160, fill=OL, width=5 * F)
        return
    d.ellipse(_box((cx - rx, cy - ry, cx + rx, cy + ry)), fill=(255, 255, 255, 255), outline=OL, width=3 * F)
    ir = ir or rx * 0.78
    d.ellipse(_box((cx - ir, cy - ir + 3, cx + ir, cy + ir + 3)), fill=(75, 48, 35, 255))
    p = ir * 0.55
    d.ellipse(_box((cx - p, cy - p + 3, cx + p, cy + p + 3)), fill=(15, 10, 10, 255))
    h = ir * 0.33
    d.ellipse(_box((cx - h - 6, cy - h - 4, cx + h - 6, cy + h - 4)), fill=(255, 255, 255, 255))

def _mouth(d, cx, cy, w, open_):
    if open_:
        d.chord(_box((cx - w * 0.45, cy - 18, cx + w * 0.45, cy + 30)), 0, 180, fill=(170, 40, 55, 255), outline=OL, width=3 * F)
        d.chord(_box((cx - w * 0.25, cy + 8, cx + w * 0.25, cy + 30)), 180, 360, fill=(250, 120, 130, 255))
        d.line(_s([(cx - w * 0.45, cy + 6), (cx + w * 0.45, cy + 6)]), fill=OL, width=3 * F)
    else:
        d.arc(_box((cx - w / 2, cy - 22, cx + w / 2, cy + 18)), 25, 155, fill=OL, width=5 * F)

def leo(mouth=False, blink=False):
    w, h = 400, 860
    im = Image.new('RGBA', (w * F, h * F), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ow = 4 * F
    # boots & legs
    d.rectangle(_box((120, 690, 300, 760)), fill=(60, 110, 190, 255), outline=OL, width=ow)
    d.rounded_rectangle(_box((100, 745, 200, 848)), 14 * F, fill=(225, 45, 45, 255), outline=OL, width=ow)
    d.rounded_rectangle(_box((220, 745, 320, 842)), 14 * F, fill=(225, 45, 45, 255), outline=OL, width=ow)
    d.rectangle(_box((104, 749, 196, 770)), fill=(245, 90, 90, 255))
    d.rectangle(_box((224, 749, 316, 770)), fill=(245, 90, 90, 255))
    # arms (sleeves) + hands
    d.polygon(_s([(95, 430), (35, 605), (75, 620), (125, 515)]), fill=(247, 200, 67, 255), outline=OL, width=ow)
    d.polygon(_s([(305, 430), (365, 600), (325, 615), (280, 515)]), fill=(247, 200, 67, 255), outline=OL, width=ow)
    d.ellipse(_box((22, 588, 82, 648)), fill=SKIN, outline=OL, width=ow)
    d.ellipse(_box((318, 582, 378, 642)), fill=SKIN, outline=OL, width=ow)
    # shirt
    d.polygon(_s([(90, 425), (310, 425), (318, 560), (82, 560)]), fill=(247, 200, 67, 255), outline=OL, width=ow)
    # overalls
    d.rounded_rectangle(_box((92, 530, 308, 708)), 34 * F, fill=(70, 130, 204, 255), outline=OL, width=ow)
    d.rectangle(_box((138, 488, 262, 590)), fill=(70, 130, 204, 255), outline=OL, width=ow)
    d.rectangle(_box((141, 540, 259, 594)), fill=(70, 130, 204, 255))
    d.rounded_rectangle(_box((168, 515, 232, 560)), 6 * F, fill=(100, 160, 228, 255), outline=OL, width=3 * F)
    d.line(_s([(118, 428), (150, 495)]), fill=(70, 130, 204, 255), width=22 * F)
    d.line(_s([(282, 428), (250, 495)]), fill=(70, 130, 204, 255), width=22 * F)
    d.ellipse(_box((139, 488, 161, 510)), fill=(250, 210, 70, 255), outline=OL, width=2 * F)
    d.ellipse(_box((239, 488, 261, 510)), fill=(250, 210, 70, 255), outline=OL, width=2 * F)
    # neck
    d.rectangle(_box((170, 395, 228, 430)), fill=(240, 195, 160, 255))
    # ears
    d.ellipse(_box((2, 215, 58, 290)), fill=SKIN, outline=OL, width=ow)
    d.ellipse(_box((338, 215, 396, 290)), fill=SKIN, outline=OL, width=ow)
    # head
    d.ellipse(_box((30, 75, 362, 405)), fill=SKIN, outline=OL, width=ow)
    # hair
    hair = (224, 112, 53, 255)
    d.polygon(_s([(178, 62), (205, 2), (228, 55)]), fill=hair, outline=OL, width=3 * F)
    d.polygon(_s([(226, 58), (262, 26), (262, 72)]), fill=hair, outline=OL, width=3 * F)
    d.polygon(_s([(32, 215), (36, 128), (88, 72), (198, 50), (300, 62), (352, 110), (360, 210),
                  (318, 170), (275, 190), (232, 145), (190, 185), (145, 145), (100, 188), (62, 160)]),
              fill=hair, outline=OL, width=ow)
    # brows
    d.arc(_box((110, 188, 170, 215)), 200, 340, fill=(224, 112, 53, 255), width=5 * F)
    d.arc(_box((218, 188, 278, 215)), 200, 340, fill=(224, 112, 53, 255), width=5 * F)
    _eye(d, 140, 262, 27, 33, blink)
    _eye(d, 248, 262, 27, 33, blink)
    d.ellipse(_box((186, 290, 204, 308)), fill=(232, 176, 150, 255))
    d.ellipse(_box((62, 308, 122, 336)), fill=CHEEK)
    d.ellipse(_box((270, 302, 330, 330)), fill=CHEEK)
    _mouth(d, 195, 348, 72, mouth)
    return im.resize((w, h), Image.LANCZOS)

def grandma(mouth=False, blink=False):
    w, h = 420, 820
    im = Image.new('RGBA', (w * F, h * F), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ow = 4 * F
    purple = (155, 105, 205, 255)
    # shoes
    d.rounded_rectangle(_box((95, 745, 170, 800)), 14 * F, fill=(140, 90, 80, 255), outline=OL, width=ow)
    d.rounded_rectangle(_box((200, 745, 275, 800)), 14 * F, fill=(140, 90, 80, 255), outline=OL, width=ow)
    # arms
    d.polygon(_s([(95, 395), (22, 545), (62, 568), (120, 470)]), fill=purple, outline=OL, width=ow)
    d.polygon(_s([(270, 395), (350, 540), (312, 565), (252, 470)]), fill=purple, outline=OL, width=ow)
    d.ellipse(_box((0, 535, 60, 595)), fill=SKIN, outline=OL, width=ow)
    d.ellipse(_box((312, 530, 372, 590)), fill=SKIN, outline=OL, width=ow)
    # dress
    d.polygon(_s([(85, 385), (285, 385), (360, 765), (20, 765)]), fill=purple, outline=OL, width=ow)
    # apron
    d.polygon(_s([(110, 460), (262, 460), (300, 730), (75, 730)]), fill=(252, 247, 235, 255), outline=OL, width=3 * F)
    d.rounded_rectangle(_box((145, 545, 230, 600)), 8 * F, fill=(250, 200, 215, 255), outline=OL, width=3 * F)
    for i in range(7):
        x = 88 + i * 33
        d.ellipse(_box((x - 6, 718, x + 6, 730)), fill=(240, 110, 150, 255))
    # neck
    d.rectangle(_box((150, 360, 205, 395)), fill=(240, 195, 160, 255))
    # bun
    d.ellipse(_box((115, -5, 235, 100)), fill=(220, 220, 228, 255), outline=OL, width=ow)
    d.ellipse(_box((210, 28, 244, 62)), fill=(240, 110, 140, 255), outline=OL, width=2 * F)
    # ears
    d.ellipse(_box((2, 215, 58, 285)), fill=SKIN, outline=OL, width=ow)
    d.ellipse(_box((300, 215, 356, 285)), fill=SKIN, outline=OL, width=ow)
    # head
    d.ellipse(_box((30, 95, 330, 378)), fill=SKIN, outline=OL, width=ow)
    # hair cap
    d.polygon(_s([(32, 238), (36, 160), (90, 100), (180, 82), (270, 100), (326, 160), (330, 238),
                  (300, 185), (240, 158), (180, 150), (120, 158), (60, 185)]),
              fill=(220, 220, 228, 255), outline=OL, width=ow)
    # eyes + glasses
    _eye(d, 125, 245, 19, 23, blink, ir=14)
    _eye(d, 230, 245, 19, 23, blink, ir=14)
    g = (150, 100, 200, 255)
    d.ellipse(_box((87, 207, 163, 283)), outline=g, width=6 * F)
    d.ellipse(_box((192, 207, 268, 283)), outline=g, width=6 * F)
    d.line(_s([(163, 245), (192, 245)]), fill=g, width=5 * F)
    d.ellipse(_box((170, 282, 186, 298)), fill=(232, 176, 150, 255))
    d.ellipse(_box((55, 295, 115, 323)), fill=CHEEK)
    d.ellipse(_box((245, 295, 305, 323)), fill=CHEEK)
    _mouth(d, 178, 332, 62, mouth)
    return im.resize((w, h), Image.LANCZOS)

if __name__ == '__main__':
    W = Image.new('RGBA', (1700, 880), (140, 200, 250, 255))
    for i, (fn, kw) in enumerate([(leo, {}), (leo, {'mouth': True, 'blink': True}), (grandma, {'mouth': True}), (grandma, {'blink': True})]):
        s = fn(**kw); W.alpha_composite(s, (i * 425, 10))
    W.convert('RGB').resize((850, 440)).save(S + 'out/chars_prev.png')

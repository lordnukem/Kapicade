#!/usr/bin/env python3
"""Compose the promo art from real gameplay captures (tools/capture.mjs). Every image here is a
screenshot of the game itself, framed, cropped and titled; nothing is painted or generated.
    python3 tools/promo.py <shots-dir>
Writes assets/promo/<game>.png (1200x675 cards) and assets/promo/kapicade.png (the 1200x630
social preview). Needs Pillow and the Inter font (any bold sans works; set PROMO_FONT_DIR).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SHOTS = sys.argv[1] if len(sys.argv) > 1 else 'shots'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'promo')
FONTS = os.environ.get('PROMO_FONT_DIR', '/usr/share/fonts/opentype/inter')
W, H = 1200, 675
os.makedirs(OUT, exist_ok=True)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def shot(name):
    return Image.open(os.path.join(SHOTS, name)).convert('RGB')


def gradient(size, top, bottom, horizontal=False):
    w, h = size
    g = Image.new('RGB', (1, 256) if not horizontal else (256, 1))
    for i in range(256):
        c = tuple(int(top[k] + (bottom[k] - top[k]) * i / 255) for k in range(3))
        g.putpixel((0, i) if not horizontal else (i, 0), c)
    return g.resize(size, Image.BILINEAR)


def fade(size, side='left', start=0.0, end=0.75, alpha=235):
    """A black-to-clear mask over part of the card, for legible titles."""
    w, h = size
    m = Image.new('L', (w, 1))
    for x in range(w):
        f = x / w if side == 'left' else 1 - x / w
        a = 0 if f > end else alpha if f < start else int(alpha * (end - f) / (end - start))
        m.putpixel((x, 0), a)
    return m.resize(size)


def phone(img, height, radius=34, bezel=12, tilt=0):
    """A shot inside a simple phone frame, with a soft shadow; returns an RGBA image."""
    w = int(img.width * height / img.height)
    screen = img.resize((w, height), Image.LANCZOS)
    fw, fh = w + bezel * 2, height + bezel * 2
    frame = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle((0, 0, fw - 1, fh - 1), radius + bezel, fill=(16, 16, 22, 255), outline=(70, 70, 84, 255), width=2)
    mask = Image.new('L', (w, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, height - 1), radius, fill=255)
    frame.paste(screen, (bezel, bezel), mask)
    if tilt:
        frame = frame.rotate(tilt, resample=Image.BICUBIC, expand=True)
    pad = 40
    out = Image.new('RGBA', (frame.width + pad * 2, frame.height + pad * 2), (0, 0, 0, 0))
    shadow = Image.new('RGBA', out.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 150), (pad + 10, pad + 18), frame.split()[3])
    out = Image.alpha_composite(out, shadow.filter(ImageFilter.GaussianBlur(18)))
    out.alpha_composite(frame, (pad, pad))
    return out


def text(d, xy, s, f, fill, shadow=(0, 0, 0), stroke=0):
    x, y = xy
    if shadow:
        d.text((x + 3, y + 4), s, font=f, fill=shadow + (150,) if len(shadow) == 3 else shadow)
    d.text((x, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


def tagline(d, xy, lines, f, fill):
    x, y = xy
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += int(f.size * 1.35)


def badge(d, xy, s, f, bg, fg):
    x, y = xy
    tw = d.textlength(s, font=f)
    d.rounded_rectangle((x, y, x + tw + 28, y + f.size + 18), 999, fill=bg)
    d.text((x + 14, y + 8), s, font=f, fill=fg)
    return x + tw + 40


# ---- Sortie: the dogfight, full bleed ------------------------------------------------------------
def sortie():
    pick = os.environ.get('SORTIE_SHOT', 'sortie-fight-9.png')
    bg = shot(pick)
    bg = bg.crop((0, 0, bg.width, int(bg.width * H / W))).resize((W, H), Image.LANCZOS) if bg.width / bg.height < W / H else bg.resize((int(bg.width * H / bg.height), H), Image.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).convert('RGBA')
    shade = Image.new('RGBA', (W, H), (4, 6, 20, 255)); shade.putalpha(fade((W, H), 'left', 0.05, 0.62, 225))
    card = Image.alpha_composite(bg, shade)
    d = ImageDraw.Draw(card)
    text(d, (64, 196), 'SORTIE!', font('InterDisplay-Black.otf', 132), (255, 255, 255))
    d.rectangle((70, 352, 250, 358), fill=(255, 196, 56))
    tagline(d, (68, 384), ['Launch from the carrier Halcyon.', 'Break the Swarm before it reaches the fleet.'], font('Inter-Bold.otf', 30), (214, 226, 255))
    x = 68
    for t in ['3D space combat', 'Keyboard · pad · touch', 'Global leader board']:
        x = badge(d, (x, 500), t, font('Inter-Bold.otf', 20), (255, 196, 56), (20, 16, 8))
    card.convert('RGB').save(os.path.join(OUT, 'sortie.png'), optimize=True)
    return card


# ---- Skyrise: two phones on a city sky -----------------------------------------------------------
def skyrise():
    card = gradient((W, H), (86, 156, 232), (196, 228, 252)).convert('RGBA')
    d = ImageDraw.Draw(card)
    # A skyline of blocks along the bottom (shapes only, in the game's palette).
    import random
    r = random.Random(7)
    x = 0
    while x < W:
        bw, bh = r.randint(40, 90), r.randint(80, 260)
        d.rectangle((x, H - bh, x + bw, H), fill=(120, 150, 190))
        for wy in range(H - bh + 14, H - 10, 22):
            for wx in range(x + 8, x + bw - 10, 16):
                if r.random() < 0.55:
                    d.rectangle((wx, wy, wx + 6, wy + 9), fill=(230, 240, 252))
        x += bw + r.randint(2, 10)
    card.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 40)))
    a = phone(shot('skyrise-tower.png'), 560, tilt=-4)
    b = phone(shot('skyrise-close.png'), 520, tilt=5)
    card.alpha_composite(a, (W - a.width - 250, H - a.height + 70))
    card.alpha_composite(b, (W - b.width + 20, H - b.height + 110))
    d = ImageDraw.Draw(card)
    text(d, (64, 150), 'SKYRISE', font('InterDisplay-Black.otf', 112), (255, 255, 255), shadow=(20, 50, 100))
    d.rectangle((70, 286, 250, 292), fill=(255, 205, 70))
    tagline(d, (68, 316), ['Grow a tower floor by floor.', 'Keep every door in reach', 'of the lobby. Chase five stars.'], font('Inter-Bold.otf', 30), (16, 38, 74))
    x = 68
    for t in ['Tower sim', 'Phone browser']:
        x = badge(d, (x, 470), t, font('Inter-Bold.otf', 20), (16, 38, 74), (255, 255, 255))
    card.convert('RGB').save(os.path.join(OUT, 'skyrise.png'), optimize=True)
    return card


# ---- MMORPG NPC Simulator: the hub, big, beside the phone ---------------------------------------
def npcsim():
    scene = shot('npcsim-scene.png')
    bg = scene.resize((W, int(scene.height * W / scene.width)), Image.LANCZOS)
    bg = bg.crop((0, max(0, (bg.height - H) // 2), W, max(0, (bg.height - H) // 2) + H)).resize((W, H)).filter(ImageFilter.GaussianBlur(6))
    card = Image.alpha_composite(bg.convert('RGBA'), Image.new('RGBA', (W, H), (28, 14, 8, 175)))
    p = phone(shot('npcsim-hub.png'), 600, tilt=-3)
    card.alpha_composite(p, (W - p.width - 20, H - p.height + 90))
    d = ImageDraw.Draw(card)
    serif = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
    d.text((66, 120), 'MMORPG', font=ImageFont.truetype(serif, 60), fill=(242, 193, 78))
    text(d, (64, 186), 'NPC Simulator', ImageFont.truetype(serif, 80), (255, 247, 228), shadow=(0, 0, 0))
    d.rectangle((70, 296, 250, 302), fill=(242, 193, 78))
    tagline(d, (68, 326), ["You're the shopkeeper the players", 'come to. Haggle, give quests,', 'catch thieves, grow a quest hub.'], font('Inter-Bold.otf', 30), (240, 226, 200))
    x = 68
    for t in ['Shop sim', 'Pixel art', 'Phone browser']:
        x = badge(d, (x, 490), t, font('Inter-Bold.otf', 20), (242, 193, 78), (40, 24, 10))
    card.convert('RGB').save(os.path.join(OUT, 'mmorpg-npc-simulator.png'), optimize=True)
    return card


cards = [sortie(), skyrise(), npcsim()]

# ---- Kapicade social preview: the three cards fanned out ----------------------------------------
og = gradient((1200, 630), (18, 10, 34), (40, 14, 52)).convert('RGBA')
for i, c in enumerate(cards):
    small = c.resize((520, 292), Image.LANCZOS)
    fr = Image.new('RGBA', (small.width + 8, small.height + 8), (255, 255, 255, 255)); fr.paste(small, (4, 4))
    fr = fr.rotate([-8, 0, 8][i], resample=Image.BICUBIC, expand=True)
    og.alpha_composite(fr, (40 + i * 330, 270 + [30, 0, 30][i]))
d = ImageDraw.Draw(og)
f = font('InterDisplay-Black.otf', 120)
tw = d.textlength('KAPICADE', font=f)
text(d, ((1200 - tw) / 2, 60), 'KAPICADE', f, (255, 214, 80), shadow=(255, 60, 140))
s = 'Small games you can play in a browser'
f2 = font('Inter-Bold.otf', 32)
d.text(((1200 - d.textlength(s, font=f2)) / 2, 200), s, font=f2, fill=(230, 220, 255))
og.convert('RGB').save(os.path.join(OUT, 'kapicade.png'), optimize=True)
print('wrote', sorted(os.listdir(OUT)))

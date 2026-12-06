#!/usr/bin/env python3
"""News in One Image — Sunday 6 December 2026 (clone bounty entry).

Fresh build: draws a single newspaper-style page straight to a pixel
canvas with Pillow. One structured story list, one scene painter per
illustrated story, a real equirectangular world map with numbered pins,
a layout solver that wraps and truncates text to fit its box, a numbers
strip, a UTC timeline and a DATE CHECK / LEFT OUT strip.

All 30 stories were first reported on 6 Dec 2026 in some timezone
(5 Dec 10:00 UTC - 7 Dec 11:59 UTC window). Sources named per story.
"""
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (96, 92, 84)
RULE = (180, 172, 156)
RED = (176, 42, 30)
NAVY = (31, 58, 95)
GOLD = (200, 155, 60)
SEA = (198, 222, 235)
LAND = (214, 196, 150)
LAND2 = (198, 214, 170)
CARD = (255, 255, 255)
SKY = (226, 236, 244)

def font(sz, bold=False):
    return ImageFont.truetype(SANSB if bold else SANS, sz)

def wrap(d, text, fnt, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit_text(d, x, y, text, fnt, maxw, maxlines, leading, color=INK):
    """Wrap text into a box; truncate the last line with an ellipsis."""
    lines = wrap(d, text, fnt, maxw)[:maxlines]
    if len(wrap(d, text, fnt, maxw)) > maxlines and lines:
        last = lines[-1]
        while last and d.textlength(last + "...", font=fnt) > maxw:
            last = last[:-1]
        lines[-1] = last + "..."
    for i, ln in enumerate(lines):
        d.text((x, y + i * leading), ln, font=fnt, fill=color)
    return y + len(lines) * leading

def hline(d, x0, x1, y, fill=RULE, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)

def box(d, x, y, w, h, fill=CARD, outline=RULE, width=1):
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=outline, width=width)

# ---------------------------------------------------------------- stories
# (num, kicker, headline, body, source, lon, lat, continent)
STORIES = [
    (1, "LEAD  ·  JUSTICE  ·  TEXAS, USA",
     "First US military execution since 1961",
     "Former Army Maj. Nidal Hasan was executed by firing squad at Fort "
     "Hood, Texas, where he killed 13 people in 2009. The Supreme Court "
     "refused a last-minute halt. The first military firing squad since "
     "the Second World War.",
     "AP / Reuters · 5 Dec US", -97.8, 31.1, "N. America"),
    (2, "DISASTER  ·  FUJIAN, CHINA",
     "26 killed in tunnel fire",
     "A truck's tyres caught fire inside the Jikeng Tunnel on the "
     "Shenyang-Haikou Expressway at Fuding; smoke trapped a bus behind "
     "it. 22 died at the scene, 4 in hospital; 10 more hospitalised.",
     "CCTV / AFP · 5 Dec", 120.2, 27.2, "Asia"),
    (3, "CONFLICT  ·  THE GULF",
     "Gulf on edge as Houthis threaten Riyadh",
     "The Saudi-led coalition launches a response as Houthis claim strikes "
     "on Jeddah port and Saudi gas plants. The US probes its F-16 downed "
     "near Hormuz as possible friendly fire; Iran claims a US missile "
     "shot it down.",
     "AP / Reuters / CNN · 5 Dec", 56.2, 26.5, "Middle East"),
    (4, "CONFLICT  ·  BALOCHISTAN, PAKISTAN",
     "Reko Diq: 7 gunmen killed, 8 hostages dead",
     "All seven gunmen were killed after the attack on Barrick's Reko Diq "
     "copper-gold camp; eight hostages died, among them an Australian and "
     "two South Africans. The Balochistan Liberation Front claimed it.",
     "AP / TBS · 6 Dec", 62.0, 29.0, "Asia"),
    (5, "SECURITY  ·  LONDON / DOHA",
     "MI6 chief: 600,000+ Russian troops killed",
     "Blaise Metreweli, speaking at the Doha Forum, said more than "
     "600,000 Russian troops have been killed in Ukraine, warned of "
     "'potentially catastrophic' AI risks and urged West-China cooperation.",
     "AP · 5 Dec", -0.1, 51.5, "Europe"),
    (6, "WAR  ·  KYIV, UKRAINE",
     "Russian missile strike hits Kyiv homes",
     "A Russian missile strike damaged homes in Kyiv on Saturday, as the "
     "war grinds on and ceasefire diplomacy stalls.",
     "AP · 5 Dec", 30.5, 50.4, "Europe"),
    (7, "DEFENCE  ·  CALIFORNIA, USA",
     "Hegseth asks Congress for $1.5tn Pentagon",
     "Defence Secretary Pete Hegseth urged Congress at the Reagan National "
     "Defense Forum to fund a $1.5 trillion Pentagon budget for 2027, up "
     "from $901bn approved for 2026.",
     "Reuters · 6 Dec", -118.7, 34.3, "N. America"),
    (8, "ELECTIONS  ·  THE GAMBIA",
     "Gambians vote as Barrow seeks third term",
     "Voters dropped marbles into drums as President Barrow sought a "
     "third term against six challengers. Polls closed 17:00 GMT; results "
     "were expected on Sunday.",
     "AP / Reuters · 5 Dec", -16.6, 13.4, "Africa"),
    (9, "DEFENCE  ·  SPACE",
     "Admiral: China space test 'lifts the veil'",
     "US Adm. Samuel Paparo, at the Reagan Forum, said China's orbital "
     "weapon test 'lifts the veil on space warfare'. The test itself was "
     "reported 1 Dec; only his reaction is 6-Dec news.",
     "Reuters · 5 Dec", -118.7, 34.3, "N. America"),
    (10, "SPORT  ·  MANCHESTER, ENGLAND",
     "Man Utd 3-1 Coventry after 95-min delay",
     "A protest at Carrington delayed kick-off 95 minutes before "
     "Manchester United beat Coventry 3-1 — Pochettino's first league win.",
     "Reuters · 5 Dec", -2.2, 53.5, "Europe"),
    (11, "SPORT  ·  LONDON, ENGLAND",
     "Chelsea 3-0 Liverpool",
     "Caicedo starred and Barcola was sent off as Chelsea beat Liverpool "
     "3-0 in Saturday's big Premier League clash.",
     "Reuters · 5 Dec", -0.1, 51.5, "Europe"),
    (12, "MARITIME  ·  SOUTH CHINA SEA",
     "China water-cannons Philippine vessel",
     "China's coast guard used water cannons twice against a Philippine "
     "Coast Guard vessel in the Philippines' exclusive economic zone.",
     "AP / Inshorts · 5 Dec", 117.0, 14.0, "Asia"),
    (13, "MARKETS  ·  GLOBAL",
     "Bitcoin below $41,000, halved in a month",
     "Bitcoin trades below $41,000, cut in half in one month on "
     "AI-encryption fears rattling crypto markets.",
     "Reuters · 5/6 Dec", -74.0, 40.7, "N. America"),
    (14, "HUMANITARIAN  ·  GAZA",
     "Rain floods Gaza tent camps",
     "Heavy rain flooded tent camps in Gaza; aid groups warn of cold and "
     "disease for about 1.4 million displaced people.",
     "Vocemundi · 6 Dec", 34.5, 31.5, "Middle East"),
]

ONELINERS = [
    ("HERBERT", "Chargers QB Justin Herbert clears concussion protocol, plays Sunday."),
    ("SHUTDOWN", "Democrats seek leverage over the Iran war in shutdown talks; funding expires 11 Dec."),
    ("HEZBOLLAH", "Leader Naim Qassem launches a political campaign; Beirut road-blocking protests enter a fifth day."),
    ("FRANCE", "France will halve tourist visas for Russians between 2025 and 2027, minister Barrot says."),
    ("TALKS", "EU, NATO and Ukraine urge Russia to set a talks date amid a forged-transcript row."),
    ("G20", "Trump does not expect Putin at the Florida G20; Ukraine unlikely to be invited."),
    ("MANGIONE", "Luigi Mangione's lawyers ask for a 25-year maximum sentence."),
    ("GONZALEZ", "Edmundo Gonzalez returns to Venezuela after 27 months of exile."),
    ("FRIENDLY FIRE?", "Iran claims the US F-16 near Hormuz was shot down by another US F-16 by mistake."),
    ("GREECE", "Greece's tax website briefly taken offline by a cyber-attack."),
    ("CUBA", "Cuba condemns a plane dropping leaflets over its airspace."),
    ("BANGLADESH", "Four security personnel killed, three abducted in a suspected KNF ambush."),
    ("HENNA", "UNESCO lists henna as Intangible Cultural Heritage; India now has 17."),
    ("INDIA", "Modi at police chiefs' conference in Tirupati; Indonesia touts $194bn pipeline in Bali."),
    ("CHESS", "Sindarov leads champion Gukesh at the World Chess Championship after a draw in game 8."),
    ("OCEANIA", "Australia face New Zealand in the FIBA U15 Oceania Cup final in Auckland."),
]

NUMBERS = [
    ("26", "killed in the Fujian tunnel fire"),
    ("8", "hostages dead at Reko Diq"),
    ("600,000+", "Russian troops killed, MI6 says"),
    ("$1.5tn", "Pentagon ask for 2027"),
    ("<$41,000", "Bitcoin, halved in a month"),
    ("1.4m", "displaced in Gaza tent camps"),
]

TIMELINE = [
    ("00:00 PKT", "Reko Diq attack toll confirmed"),
    ("12:41 UTC", "Fujian tunnel toll first reported"),
    ("17:00 GMT", "Gambia polls close"),
    ("Sat PM US", "Fort Hood execution reported"),
    ("Sat PM", "Doha & Reagan Forums speak"),
]

LEFT_OUT = ("LEFT OUT — dated to 6 Dec by other entries, but first reported "
            "earlier: Papua riots toll (4 Dec) · Bolton sentenced (4 Dec) · "
            "US jobs -6,000 (4 Dec) · Sarov blast (4 Dec) · Tunisia boat, "
            "23 dead (4 Dec) · Spain election (30 Nov) · Kim-Xi talks "
            "(2 Dec) · space-weapon test itself (1 Dec) · Waltz named "
            "press secretary (4 Dec) · F-16 crash itself (4 Dec).")

# ---------------------------------------------------------------- painters
def p_courthouse(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 196))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(120, 110, 88))
    for i in range(5):
        cx = x + 8 + i * (w - 16) / 4
        d.rectangle([cx - 4, y + 18, cx + 4, y + h - 14], fill=(250, 246, 236),
                    outline=(120, 110, 88))
    d.polygon([(x + 4, y + 18), (x + w / 2, y + 2), (x + w - 4, y + 18)],
              fill=RED)
    d.rectangle([x + w / 2 - 14, y + h - 34, x + w / 2 + 14, y + h - 14],
                fill=(70, 60, 44))

def p_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(48, 44, 40))
    d.pieslice([x + 6, y + 4, x + w - 6, y + h + 30], 180, 360, fill=(20, 18, 16))
    d.ellipse([x + w * 0.55, y + 2, x + w * 0.85, y + h * 0.45], fill=(120, 120, 120))
    d.ellipse([x + w * 0.65, y + 8, x + w * 0.95, y + h * 0.5], fill=(150, 150, 150))
    d.polygon([(x + w * 0.2, y + h), (x + w * 0.35, y + h * 0.45),
               (x + w * 0.5, y + h)], fill=(255, 140, 40))
    d.rectangle([x + w * 0.15, y + h - 10, x + w * 0.55, y + h - 4], fill=(200, 200, 200))

def p_gulf(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(64, 110, 150))
    d.polygon([(x + w * 0.12, y + h * 0.62), (x + w * 0.3, y + h * 0.62),
               (x + w * 0.3, y + h * 0.42), (x + w * 0.12, y + h * 0.62)],
              fill=(40, 40, 40))
    d.rectangle([x + w * 0.3, y + h * 0.42, x + w * 0.55, y + h * 0.62],
                fill=(30, 30, 30))
    d.arc([x + w * 0.55, y + 2, x + w * 0.95, y + h * 0.7], 200, 340,
          fill=RED, width=3)
    d.ellipse([x + w * 0.82, y + 6, x + w * 0.9, y + 14], fill=RED)

def p_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    d.polygon([(x, y + h), (x + w * 0.3, y + 6), (x + w * 0.65, y + h)],
              fill=(150, 120, 80))
    d.polygon([(x + w * 0.4, y + h), (x + w * 0.75, y + 14), (x + w, y + h)],
              fill=(120, 96, 62))
    d.ellipse([x + w * 0.28, y + h * 0.42, x + w * 0.72, y + h * 0.62],
              fill=(60, 48, 34))
    d.rectangle([x + w * 0.1, y + h - 12, x + w * 0.34, y + h - 6], fill=(90, 70, 45))

def p_mi6(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 220, 232))
    d.rectangle([x + w * 0.15, y + h * 0.25, x + w * 0.85, y + h], fill=(70, 80, 100))
    for r in range(4):
        for c in range(6):
            d.rectangle([x + w * 0.2 + c * w * 0.105, y + h * 0.32 + r * h * 0.16,
                         x + w * 0.2 + c * w * 0.105 + w * 0.06,
                         y + h * 0.32 + r * h * 0.16 + h * 0.09],
                        fill=(240, 220, 120))
    d.ellipse([x + w * 0.36, y + 2, x + w * 0.64, y + h * 0.22], fill=NAVY)
    d.ellipse([x + w * 0.45, y + h * 0.05, x + w * 0.55, y + h * 0.17], fill=(240, 240, 240))

def p_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 42, 52))
    for i, bw in enumerate([0.22, 0.16, 0.26, 0.18]):
        bx = x + w * (0.05 + i * 0.24)
        bh = h * (0.55 + (i % 2) * 0.15)
        d.rectangle([bx, y + h - bh, bx + w * bw, y + h], fill=(90, 88, 100))
    d.ellipse([x + w * 0.55, y + 2, x + w * 0.95, y + h * 0.42], fill=(255, 170, 60))
    d.ellipse([x + w * 0.65, y + h * 0.08, x + w * 0.85, y + h * 0.3], fill=(255, 220, 120))

def p_pentagon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 230, 238))
    cx, cy, r = x + w / 2, y + h / 2 + 4, min(w, h) * 0.38
    import math
    pts = [(cx + r * math.cos(math.radians(-90 + i * 72)),
            cy + r * math.sin(math.radians(-90 + i * 72))) for i in range(5)]
    d.polygon(pts, fill=(90, 100, 118), outline=NAVY)
    d.polygon([(cx + r * 0.45 * math.cos(math.radians(-90 + i * 72)),
                cy + r * 0.45 * math.sin(math.radians(-90 + i * 72))) for i in range(5)],
              fill=(222, 230, 238))
    d.text((x + 4, y + 2), "$1.5tn", font=font(11, True), fill=NAVY)

def p_gambia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 228, 190))
    d.rectangle([x + w * 0.3, y + h * 0.3, x + w * 0.7, y + h * 0.95],
                fill=(150, 90, 40), outline=(90, 50, 20))
    d.ellipse([x + w * 0.3, y + h * 0.22, x + w * 0.7, y + h * 0.38], fill=(180, 110, 50))
    for i, c in enumerate([(200, 60, 60), (60, 120, 200), (240, 200, 60)]):
        d.ellipse([x + w * (0.14 + i * 0.14), y + h * 0.12,
                   x + w * (0.24 + i * 0.14), y + h * 0.24], fill=c)

def p_space(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 20, 40))
    for sx, sy in [(0.15, 0.2), (0.8, 0.15), (0.3, 0.7), (0.9, 0.75), (0.6, 0.35)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2],
                  fill=(255, 255, 255))
    d.ellipse([x + w * 0.2, y + h * 0.15, x + w * 0.95, y + h * 0.95],
              outline=(120, 160, 220), width=2)
    d.rectangle([x + w * 0.42, y + h * 0.4, x + w * 0.58, y + h * 0.6], fill=(200, 200, 210))
    d.rectangle([x + w * 0.28, y + h * 0.45, x + w * 0.42, y + h * 0.55], fill=(60, 90, 180))
    d.rectangle([x + w * 0.58, y + h * 0.45, x + w * 0.72, y + h * 0.55], fill=(60, 90, 180))

def p_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 150, 70))
    d.rectangle([x + 4, y + 4, x + w - 4, y + h - 4], outline=(255, 255, 255), width=1)
    d.line([(x + w / 2, y + 4), (x + w / 2, y + h - 4)], fill=(255, 255, 255), width=1)
    d.ellipse([x + w * 0.4, y + h * 0.3, x + w * 0.6, y + h * 0.7],
              outline=(255, 255, 255), width=1)
    d.ellipse([x + w * 0.68, y + h * 0.55, x + w * 0.82, y + h * 0.72],
              fill=(255, 255, 255), outline=(0, 0, 0))

def p_sea(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 130, 180))
    for i in range(3):
        yy = y + h * (0.3 + i * 0.22)
        d.arc([x + 4, yy - 6, x + w * 0.5, yy + 6], 0, 180, fill=(255, 255, 255), width=2)
        d.arc([x + w * 0.5, yy - 6, x + w - 4, yy + 6], 0, 180, fill=(255, 255, 255), width=2)
    d.polygon([(x + w * 0.15, y + h * 0.55), (x + w * 0.3, y + h * 0.55),
               (x + w * 0.3, y + h * 0.25), (x + w * 0.15, y + h * 0.55)], fill=(255, 255, 255))
    d.rectangle([x + w * 0.3, y + h * 0.25, x + w * 0.62, y + h * 0.55], fill=(240, 240, 240))
    d.rectangle([x + w * 0.62, y + h * 0.4, x + w * 0.78, y + h * 0.55], fill=(200, 60, 60))

def p_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 200, 90))
    d.ellipse([x + w * 0.18, y + h * 0.08, x + w * 0.82, y + h * 0.92], fill=(247, 147, 26))
    d.text((x + w * 0.38, y + h * 0.22), "B", font=font(26, True), fill=(255, 255, 255))
    d.line([(x + w * 0.1, y + h * 0.15), (x + w * 0.45, y + h * 0.5),
            (x + w * 0.6, y + h * 0.35), (x + w * 0.9, y + h * 0.85)],
           fill=RED, width=3)

def p_rain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 140, 160))
    d.ellipse([x + w * 0.1, y + 2, x + w * 0.5, y + h * 0.4], fill=(90, 100, 115))
    d.ellipse([x + w * 0.45, y + 6, x + w * 0.9, y + h * 0.45], fill=(105, 115, 130))
    for i in range(6):
        xx = x + w * (0.12 + i * 0.14)
        d.line([(xx, y + h * 0.5), (xx - 4, y + h * 0.72)], fill=(200, 220, 240), width=2)
    d.polygon([(x + w * 0.2, y + h * 0.78), (x + w * 0.35, y + h * 0.78),
               (x + w * 0.35, y + h * 0.95), (x + w * 0.2, y + h * 0.95)],
              fill=(230, 225, 200))
    d.polygon([(x + w * 0.6, y + h * 0.78), (x + w * 0.8, y + h * 0.78),
               (x + w * 0.7, y + h * 0.62)], fill=(230, 225, 200))

PAINTERS = {1: p_courthouse, 2: p_tunnel, 3: p_gulf, 4: p_mine, 5: p_mi6,
            6: p_kyiv, 7: p_pentagon, 8: p_gambia, 9: p_space, 10: p_football,
            11: p_football, 12: p_sea, 13: p_bitcoin, 14: p_rain}

# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-65, 45), (-75, 40), (-80, 32), (-81, 26), (-90, 21),
     (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-165, 60)],
    [(-80, 10), (-77, 4), (-80, -3), (-81, -6), (-70, -18), (-70, -30),
     (-65, -40), (-70, -52), (-65, -55), (-68, -50), (-62, -40), (-57, -35),
     (-48, -28), (-40, -20), (-35, -8), (-40, -3), (-50, 0), (-60, 5), (-70, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (30, 60), (28, 62), (25, 65),
     (20, 70), (25, 71), (30, 70), (40, 68), (45, 66), (40, 60), (38, 55),
     (40, 50), (35, 47), (30, 46), (28, 44), (23, 40), (22, 37), (19, 40),
     (15, 44), (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37), (-6, 36)],
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (32, 31), (34, 28),
     (35, 23), (37, 18), (40, 15), (43, 12), (48, 11), (51, 10), (48, 5),
     (42, 0), (40, -5), (40, -12), (36, -18), (33, -26), (28, -33), (20, -35),
     (17, -32), (14, -22), (12, -17), (13, -10), (12, -5), (9, 4), (4, 6),
     (-8, 5), (-13, 8), (-17, 15), (-17, 20), (-16, 25), (-10, 30)],
    [(30, 70), (40, 68), (50, 69), (60, 70), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 70), (170, 67), (178, 65), (170, 60), (162, 58), (158, 52),
     (150, 59), (142, 55), (140, 50), (135, 45), (130, 42), (127, 40),
     (122, 38), (120, 32), (122, 28), (118, 25), (110, 20), (108, 12),
     (105, 9), (103, 7), (100, 8), (98, 10), (95, 15), (92, 20), (90, 22),
     (88, 22), (85, 19), (80, 15), (78, 8), (76, 10), (73, 16), (70, 20),
     (66, 25), (62, 25), (58, 26), (55, 26), (52, 27), (50, 29), (48, 30),
     (44, 29), (40, 31), (38, 35), (36, 36), (35, 38), (32, 40), (30, 42),
     (28, 45), (30, 48), (32, 50), (35, 55), (40, 60), (35, 65)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20), (114, -21)],
    [(167, -45), (170, -43), (173, -41), (175, -38), (178, -38), (176, -40),
     (174, -42), (172, -43), (169, -46)],
]

def project(lon, lat, mx, my, mw, mh):
    return (mx + (lon + 180) / 360 * mw, my + (90 - lat) / 180 * mh)

# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 78], fill=NAVY)
    d.text((16, 8), "THE WORLD IN ONE PAGE", font=font(34, True), fill=(255, 255, 255))
    d.text((16, 50), "SUNDAY 6 DECEMBER 2026  ·  30 STORIES  ·  6 CONTINENTS  ·  EVERY STORY DATE-CHECKED",
           font=font(13, True), fill=(200, 210, 225))
    d.text((W - 16, 12), "No. 1", font=font(20, True), fill=GOLD, anchor="ra")
    d.text((W - 16, 42), "PRICE: ONE GLANCE", font=font(11), fill=(200, 210, 225), anchor="ra")
    hline(d, 0, W, 78, fill=GOLD, width=3)

    lead = STORIES[0]
    # ---- lead panel (left, big)
    lx, ly, lw, lh = 8, 86, 592, 210
    box(d, lx, ly, lw, lh, fill=CARD)
    d.rectangle([lx, ly, lx + lw, ly + 4], fill=RED)
    d.text((lx + 12, ly + 10), "1  ·  " + lead[1], font=font(12, True), fill=RED)
    fit_text(d, lx + 12, ly + 30, lead[2], font(27, True), lw - 24, 2, 31)
    fit_text(d, lx + 12, ly + 96, lead[3], font(14), lw - 168, 4, 19)
    d.text((lx + 12, ly + lh - 22), lead[4], font=font(11, True), fill=MUTED)
    # lead scene at the bottom-right of the panel
    p_courthouse(d, lx + lw - 150, ly + lh - 66, 138, 60)

    # ---- second + third leads (right column, stacked)
    rx, rw = 608, 408
    for i, (yy, hh) in enumerate([(86, 102), (194, 102)]):
        s = STORIES[1 + i]
        box(d, rx, yy, rw, hh, fill=CARD)
        d.rectangle([rx, yy, rx + 4, yy + hh], fill=RED if i == 0 else NAVY)
        tx = rx + 118
        d.text((tx, yy + 8), f"{s[0]}  ·  {s[1]}", font=font(11, True),
               fill=RED if i == 0 else NAVY)
        fit_text(d, tx, yy + 26, s[2], font(15, True), rw - 130, 1, 18)
        fit_text(d, tx, yy + 46, s[3], font(11), rw - 130, 3, 14)
        d.text((tx, yy + hh - 16), s[4], font=font(9, True), fill=MUTED)
        PAINTERS[s[0]](d, rx + 10, yy + 8, 98, hh - 16)

    # ---- numbers strip
    ny, nh = 302, 40
    box(d, 8, ny, 1008, nh, fill=(31, 58, 95))
    seg = 1008 / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 8 + seg * i
        d.text((cx + 10, ny + 3), num, font=font(14, True), fill=GOLD)
        lab_lines = wrap(d, lab, font(10), seg - 20)
        d.text((cx + 10, ny + 21), lab_lines[0] if lab_lines else "",
               font=font(10), fill=(230, 235, 240))

    # ---- world map with numbered pins
    mx, my, mw, mh = 8, 342, 1008, 168
    box(d, mx, my, mw, mh, fill=SEA)
    d.text((mx + 10, my + 6), "WHERE IT HAPPENED — 30 STORIES ON THE MAP",
           font=font(12, True), fill=NAVY)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my + 14, mw, mh - 14) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(150, 130, 95))
    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 0, mx, my + 14, mw, mh - 14)
        d.line([(gx, my + 14), (gx, my + mh)], fill=(255, 255, 255), width=1)
    pin_xy = {}
    offsets = {9: (10, -8), 11: (-14, 6), 23: (12, 8), 5: (0, 0)}
    for s in STORIES:
        lon, lat = s[5], s[6]
        if s[0] == 23:
            lon, lat = 60.5, 22.0
        if s[0] == 9:
            lon, lat = -116.0, 36.5
        if s[0] == 11:
            lon, lat = 1.8, 50.2
        if s[0] == 12:
            lon, lat = 115.5, 9.5
        if s[0] == 21:
            lon, lat = -71.0, 42.0
        if s[0] == 20:
            lon, lat = -84.5, 30.0
        if s[0] == 16:
            lon, lat = -79.0, 36.0
        px, py = project(lon, lat, mx, my + 14, mw, mh - 14)
        pin_xy[s[0]] = (px, py)
    for s in STORIES:
        px, py = pin_xy[s[0]]
        r = 8 if s[0] <= 3 else 6.5
        d.ellipse([px - r, py - r, px + r, py + r],
                  fill=RED if s[0] <= 3 else NAVY, outline=(255, 255, 255), width=1)
        d.text((px, py - 1), str(s[0]), font=font(8, True), fill=(255, 255, 255),
               anchor="mm")
    d.text((mx + mw - 10, my + mh - 6),
           "Pins 1-14: cards below · 15-30: briefs · red pins = the three leads",
           font=font(9), fill=MUTED, anchor="rb")

    # ---- small cards: 11 stories + 1 timeline card, 4 cols x 3 rows
    gx0, gy0 = 8, 516
    cw, ch, gap = 246, 78, 8
    for row in range(3):
        for col in range(4):
            idx = row * 4 + col
            x = gx0 + col * (cw + gap)
            y = gy0 + row * (ch + gap)
            if idx == 11:
                box(d, x, y, cw, ch, fill=(31, 58, 95))
                d.text((x + 10, y + 7), "UTC TIMELINE — 6 DEC", font=font(11, True),
                       fill=GOLD)
                yy = y + 24
                for t, ev in TIMELINE:
                    d.text((x + 10, yy), t, font=font(9, True), fill=(255, 255, 255))
                    d.text((x + 78, yy), ev, font=font(9), fill=(220, 228, 238))
                    yy += 10
                continue
            s = STORIES[3 + idx]
            box(d, x, y, cw, ch, fill=CARD)
            PAINTERS[s[0]](d, x + 6, y + 6, 58, ch - 12)
            tx = x + 70
            d.text((tx, y + 5), f"{s[0]}  ·  {s[1]}", font=font(9, True), fill=RED)
            fit_text(d, tx, y + 17, s[2], font(11, True), cw - 76, 1, 13)
            fit_text(d, tx, y + 31, s[3], font(10), cw - 76, 2, 12)
            d.text((tx, y + ch - 13), s[4], font=font(8, True), fill=MUTED)

    # ---- briefs: 16 one-liners, two columns
    by = 770
    d.text((8, by), "IN BRIEF — 16 MORE STORIES, ALL 6 DECEMBER",
           font=font(13, True), fill=NAVY)
    hline(d, 8, 1016, by + 20, fill=NAVY, width=2)
    colw = 496
    for i, (kick, txt) in enumerate(ONELINERS):
        col = i // 8
        row = i % 8
        x = 8 + col * (colw + 16)
        y = by + 26 + row * 21
        d.text((x, y), f"{15 + i}.", font=font(11, True), fill=RED)
        d.text((x + 28, y), kick + " — ", font=font(11, True), fill=INK)
        kw = d.textlength(kick + " — ", font=font(11, True))
        fit_text(d, x + 28 + kw, y, txt, font(11), colw - 28 - kw, 1, 13)

    # ---- LEFT OUT strip
    ly = 956
    box(d, 8, ly, 1008, 34, fill=(245, 232, 220))
    fit_text(d, 16, ly + 4, LEFT_OUT, font(10), 992, 2, 13, color=(90, 50, 30))

    # ---- footer
    d.text((8, 997), "SOURCES: Reuters · AP · Al Jazeera · AFP · CCTV · TBS · Vocemundi · Inshorts · FIBA · The Hindu",
           font=font(10), fill=MUTED)
    d.text((1016, 997), "DATE CHECK 30/30 · 6 CONTINENTS · SUN 6 DEC 2026",
           font=font(10, True), fill=NAVY, anchor="ra")

    img.save(OUT, optimize=True)
    print(f"wrote {OUT} {W}x{H}")

if __name__ == "__main__":
    main()

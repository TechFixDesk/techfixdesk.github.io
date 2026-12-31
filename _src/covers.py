"""Draws the cut-paper article covers. Run: python _src/covers.py [slug ...]

Each scene is a list of paper layers on a 1600x900 canvas. Edge or Chrome renders the SVG and
Pillow saves assets/covers/<slug>.webp (1200x675) and <slug>-s.webp (480x270). Needs Pillow and a Chromium browser.
"""
import math, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "covers")
BG, WHITE, INK, STEEL, PALE = "#dfe6ea", "#fbfbf8", "#24333e", "#8fa0ac", "#c3ced5"
RED, GREEN, MINT, BLUE, SKY, VIOLET, ORANGE, YELLOW = "#c23b48", "#1c7f52", "#7cc9a2", "#2b66bd", "#9cc0ec", "#6a45ad", "#cf6420", "#f6cf55"


# A layer is one piece of paper (gets texture and shadow); "ink" is printed flat on the paper below it.
def paper(shape): return [("paper", shape)]
def ink(shape): return [("ink", shape)]
def path(d, c): return f'<path d="{d}" fill="{c}" fill-rule="evenodd"/>'
def rect(x, y, w, h, c, r=6): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def circ(x, y, r, c): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def ring(x, y, r, w, c): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="{w}"/>'
def line(d, w, c, cap="round"): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
def at(layers, x=0, y=0, s=1, rot=0): return [(k, f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{b}</g>') for k, b in layers]


# Objects, drawn around their own centre
def laptop(screen=SKY):
    return (paper(rect(-210, -170, 420, 280, INK, 18)) + paper(rect(-188, -148, 376, 236, screen, 6))
            + paper(path("M-270 112H270L300 150Q300 164 284 164H-284Q-300 164 -300 150Z", STEEL)) + ink(rect(-50, 112, 100, 14, INK, 7)))


def monitor(screen=SKY):
    return (paper(rect(-34, 120, 68, 90, STEEL, 2)) + paper(rect(-110, 196, 220, 26, INK, 10))
            + paper(rect(-220, -160, 440, 296, WHITE, 16)) + paper(rect(-196, -136, 392, 236, screen, 4)))


def phone(screen=WHITE, body=INK):
    return paper(rect(-95, -180, 190, 360, body, 28)) + paper(rect(-79, -150, 158, 300, screen, 8)) + ink(rect(-22, -168, 44, 7, STEEL, 4))


def doc(kind="lines", w=230, h=300):
    out = paper(rect(-w / 2, -h / 2, w, h, WHITE, 4))
    x, y = -w / 2 + 28, -h / 2 + 40
    if kind == "lines":
        for n in range(7):
            out += ink(rect(x, y + n * 32, (w - 56) * (0.6 if n in (3, 6) else 1), 7, STEEL, 3))
    elif kind == "grid":
        for r in range(6):
            for c in range(3):
                out += ink(rect(x + c * 60, y + r * 37, 52, 28, GREEN if r == 0 else PALE, 2))
    elif kind == "chart":
        for n, bh in enumerate((70, 120, 95, 170)):
            out += ink(rect(x + n * 45, y + 215 - bh, 32, bh, ORANGE if n == 3 else STEEL, 2))
    return out


def lock(c=YELLOW):
    return paper(line("M-48 -20V-70A48 48 0 0 1 48 -70V-20", 24, INK, "butt")) + paper(rect(-80, -30, 160, 135, c, 14)) + ink(circ(0, 26, 17, INK) + rect(-8, 30, 16, 42, INK, 5))


def shield(c=GREEN, mark=True):
    d = "M0 -110C35 -84 70 -76 98 -76V0C98 60 55 98 0 122C-55 98 -98 60 -98 0V-76C-70 -76 -35 -84 0 -110Z"
    return paper(path(d, c)) + (paper(line("M-42 4L-10 38L46 -30", 24, WHITE)) if mark else [])


def hook(c=RED):
    return paper(line("M0 -150V60A52 52 0 0 0 104 60V22", 22, c)) + paper(path("M104 -34L132 42H78Z", c)) + paper(ring(0, -172, 20, 13, c))


def cloud(c=SKY):
    return paper(path("M-120 70A62 62 0 0 1 -116 -54A92 92 0 0 1 58 -76A74 74 0 0 1 122 70Z", c))


def folder(c=WHITE):
    return paper(path("M-90 -66H-28L-8 -44H90V70H-90Z", STEEL)) + paper(rect(-90, -30, 180, 100, c, 6))


def bubble(c=VIOLET, flip=1):
    d = "M0 -170C150 -170 250 -100 250 0C250 100 150 165 0 165C-25 165 -48 163 -70 159C-95 200 -140 225 -190 228C-165 200 -152 168 -152 132C-215 100 -250 52 -250 0C-250 -100 -150 -170 0 -170Z"
    return at(paper(path(d, c)), s=1) if flip == 1 else [(k, f'<g transform="scale(-1 1)">{b}</g>') for k, b in paper(path(d, c))]


def gear(r, c, teeth=8):
    pts = []
    for n in range(teeth * 4):
        a = math.pi * 2 * (n - .5) / (teeth * 4)
        q = r if n % 4 < 2 else r * .76
        pts.append(f"{q * math.cos(a):.1f} {q * math.sin(a):.1f}")
    h = r * .34
    return paper(path("M" + "L".join(pts) + f"ZM{h} 0A{h} {h} 0 1 0 {-h} 0A{h} {h} 0 1 0 {h} 0Z", c))


def flake(r, c=WHITE):
    arms = ""
    for n in range(6):
        arms += f'<g transform="rotate({n * 60})"><path d="M0 0V{-r}M0 {-r * .6}L{r * .25} {-r * .84}M0 {-r * .6}L{-r * .25} {-r * .84}" stroke="{c}" stroke-width="{r * .15}" fill="none" stroke-linecap="round"/></g>'
    return paper(arms)


def waves(c=GREEN, n=3, step=48, w=20):
    out = []
    for k in range(n):
        q = 40 + k * step
        out += paper(line(f"M{q * .7:.0f} {-q * .7:.0f}A{q} {q} 0 0 1 {q * .7:.0f} {q * .7:.0f}", w, c))
    return out


def leaf(c):
    return paper(path("M0 0C-46 -40 -44 -105 0 -150C44 -105 46 -40 0 0Z", c)) + ink(line("M0 -8V-118", 5, WHITE))


def router():
    return (paper(rect(-150, -190, 18, 170, INK, 9)) + paper(rect(132, -190, 18, 170, INK, 9)) + paper(rect(-200, -45, 400, 105, WHITE, 20))
            + ink(circ(-150, 8, 9, GREEN) + circ(-115, 8, 9, GREEN) + circ(-80, 8, 9, YELLOW)))


def usb(c):
    return paper(rect(-46, -20, 92, 110, c, 14)) + paper(rect(-32, -84, 64, 68, STEEL, 20)) + ink(rect(-18, -72, 36, 14, INK, 7))


def drop(c=SKY):
    return paper(path("M0 -34C18 -6 26 6 26 20A26 26 0 0 1 -26 20C-26 6 -18 -6 0 -34Z", c))


def refresh():
    return paper(path("M62 -62A88 88 0 1 0 88 0L56 0A56 56 0 1 1 40 -40L14 -14H100V-100Z", WHITE))


def redacted():
    out = doc("lines", 300, 330)
    for y in (-118, -54, 10):
        out += paper(rect(-125, y, 215, 34, "#1a1d20", 2))
    return out


def wave_bars(c, seed=(40, 90, 140, 70, 165, 110, 55, 125, 80, 35)):
    return sum((paper(rect(-171 + n * 36, -h / 2, 20, h, c, 10)) for n, h in enumerate(seed)), [])


def qr():
    """Looks like a QR code on purpose but holds no data."""
    s, out = 26, rect(-182, -182, 364, 364, WHITE, 8)
    for cx, cy in ((-117, -117), (117, -117), (-117, 117)):
        out += rect(cx - 45, cy - 45, 90, 90, INK, 4) + rect(cx - 30, cy - 30, 60, 60, WHITE, 2) + rect(cx - 16, cy - 16, 32, 32, INK, 2)
    return paper(out) + ink("".join(rect(-162 + c * s, -162 + r * s, s - 2, s - 2, INK, 2) for r in range(12) for c in range(12)
                                    if (r * 7 + c * 5 + r * c) % 5 < 2 and not (r < 5 and (c < 5 or c > 7)) and not (r > 7 and c < 5)))


def umbrella():
    d = "M-330 20C-320 -150 -170 -235 0 -235C170 -235 320 -150 330 20C300 -14 250 -14 220 20C185 -14 145 -14 110 20C75 -14 35 -14 0 20C-35 -14 -75 -14 -110 20C-145 -14 -185 -14 -220 20C-250 -14 -300 -14 -330 20ZM205 -112A36 36 0 1 0 133 -112A36 36 0 1 0 205 -112Z"
    return paper(path(d, BLUE)) + ink(line("M0 -230C-60 -150 -100 -60 -110 10M0 -230C60 -150 100 -60 110 10", 5, SKY))


SCENES = {
    "windows-11-december-2026-update": at(gear(105, YELLOW, 10), 1120, 270) + at(gear(66, STEEL), 1235, 405, rot=12) + at(laptop(BLUE), 800, 460, 1.25) + at(refresh(), 800, 425, 1.1)
        + at(flake(62), 330, 260, rot=10) + at(flake(42), 465, 150, rot=25) + at(flake(48), 270, 520) + at(flake(36), 1330, 640, rot=18),
    "classic-outlook-support-2035": paper(path("M470 380L800 150L1130 380V740H470Z", PALE))
        + at(paper(rect(-120, -210, 240, 32, INK, 8)) + paper(path("M-92 -178H92C92 -80 24 -40 14 0C24 40 92 80 92 178H-92C-92 80 -24 40 -14 0C-24 -40 -92 -80 -92 -178Z", WHITE))
             + paper(path("M-74 -120H74C62 -64 18 -36 0 -4C-18 -36 -62 -64 -74 -120Z", ORANGE)) + paper(path("M-50 178C-40 150 40 150 50 178Z", ORANGE)), 800, 345)
        + paper(path("M470 380L800 600L1130 380V740H470Z", WHITE)) + paper(path("M470 740L745 545Q800 508 855 545L1130 740Z", "#eef0ee")),
    "tech-support-scam-calls": paper(line("M925 560C1010 640 1060 560 1010 520S940 600 1040 640S1150 560 1105 515S1040 590 1130 625S1215 560 1215 480V230", 17, INK))
        + at(paper(path("M-265 -70C-265 -135 -205 -165 -140 -165C-105 -165 -88 -140 -88 -105V-55C-30 -25 30 -25 88 -55V-105C88 -140 105 -165 140 -165C205 -165 265 -135 265 -70C265 20 150 75 0 75C-150 75 -265 20 -265 -70Z", INK)), 670, 470, 1.25, 145)
        + at(hook(), 1215, 400, 1.05) + at(paper(path("M0 -78L88 74H-88Z", YELLOW)) + ink(rect(-8, -28, 16, 56, INK, 8) + circ(0, 48, 10, INK)), 380, 235, 1, -8),
    "windows-10-after-end-of-support": paper(rect(793, 170, 14, 480, INK, 7)) + at(umbrella(), 800, 400, 1.25) + at(monitor(PALE), 800, 610, .82) + at(drop(), 1010, 430, .9) + at(drop(), 985, 560, .8)
        + at(drop(), 300, 330) + at(drop(), 265, 560, .8) + at(drop(), 1300, 300, .9) + at(drop(), 1330, 520) + at(drop(), 460, 130, .8) + at(drop(), 1120, 120, .8),
    "passkeys-explained": paper(rect(980, 215, 290, 470, INK, 40)) + ink(circ(1125, 405, 52, BG) + path("M1100 430H1150L1172 560H1078Z", BG))
        + at(paper(path("M120 -30H560V30H510V92H455V30H410V75H360V30H120Z", YELLOW)) + paper(circ(0, 0, 165, YELLOW))
             + sum((paper(line(f"M{-r} {r * .5:.0f}V0A{r} {r} 0 0 1 {r} 0V{r * .62:.0f}", 15, RED)) for r in (112, 80, 48)), []) + paper(line("M-16 74V4A16 16 0 0 1 16 4V92", 15, RED)), 480, 450, 1, -4),
    "back-up-your-files-3-2-1": at(at(laptop(BLUE), 400, 500, .72) + at(paper(rect(-150, -95, 300, 190, INK, 20)) + ink(circ(112, 62, 9, MINT) + rect(-122, 56, 90, 10, STEEL, 5)), 800, 530)
        + at(cloud(SKY), 1200, 520, 1.35) + at(folder(), 400, 465, .98) + at(folder(), 800, 470, .98) + at(folder(), 1205, 485, .98), -120, -150, 1.15),
    "strong-passwords-two-step": at(phone(MINT), 1060, 450, 1.25, 7) + at(paper(line("M-46 4L-12 40L52 -36", 28, WHITE)), 1060, 450, 1.1, 7) + at(lock(), 600, 440, 2)
        + at(paper(rect(-190, -42, 380, 84, WHITE, 42)) + ink("".join(circ(-130 + n * 52, 0, 14, INK) for n in range(6))), 600, 735),
    "secure-your-home-wifi": at(paper(path("M560 730V400L800 210L1040 400V730Z", WHITE)) + paper(path("M500 430L800 190L1100 430L1068 466L800 252L532 466Z", INK)) + paper(rect(620, 520, 105, 210, STEEL, 4))
        + paper(rect(860, 520, 120, 105, SKY, 4)) + at(waves(GREEN, 3, 52, 24), 800, 190, 1, -90) + at(shield(GREEN), 1090, 620, 1.15), 0, 38),
    "secure-boot-certificates-2026": at(paper(rect(-270, -190, 540, 380, WHITE, 6)) + ink(f'<rect x="-246" y="-166" width="492" height="332" fill="none" stroke="{STEEL}" stroke-width="6"/>' + rect(-120, -115, 240, 16, INK, 8)
             + rect(-190, -55, 380, 9, STEEL, 4) + rect(-190, -20, 380, 9, STEEL, 4) + rect(-190, 15, 220, 9, STEEL, 4)), 720, 430, 1.2, -4)
        + at(paper(path("M-45 40L-75 185L-20 150L10 195L25 45Z", BLUE)) + paper(gear(92, YELLOW, 14)[0][1]) + paper(circ(0, 0, 52, WHITE)), 545, 590)
        + at(paper(circ(0, 0, 128, INK)) + paper(circ(0, 0, 106, WHITE)) + paper(line("M0 0V-70M0 0L48 30", 15, RED)) + ink(circ(0, 0, 11, INK)), 1100, 580),
    "eu-replaceable-batteries-2027": at(phone(PALE, INK), 640, 450, 1.55, -10) + at(ink(rect(-55, -90, 110, 190, STEEL, 8)), 640, 450, 1.55, -10)
        + at(paper(rect(-34, -178, 68, 34, INK, 8)) + paper(rect(-90, -155, 180, 320, WHITE, 16)) + paper(rect(-70, 60, 140, 86, GREEN, 8)) + paper(rect(-70, -36, 140, 86, GREEN, 8)) + paper(rect(-70, -132, 140, 86, MINT, 8)), 1000, 440, 1.1, 12)
        + paper(line("M800 215C830 160 890 145 935 175", 16, YELLOW)) + paper(path("M968 206L912 196L950 148Z", YELLOW)),
    "ai-voice-cloning-family-scams": at(bubble(RED, -1), 1000, 510, 1.08) + at(wave_bars(WHITE), 1000, 505, .92) + at(bubble(VIOLET), 590, 375, 1.08) + at(wave_bars(WHITE), 590, 370, .92),
    "old-pc-ssd-or-ram-2027": at(paper(rect(-330, -80, 660, 150, GREEN, 8)) + sum((paper(rect(-290 + n * 100 + (n > 2) * 25, -50, 76, 70, INK, 4)) for n in range(6)), [])
             + ink("".join(rect(-312 + n * 26, 42, 16, 28, YELLOW, 1) for n in range(24) if n != 11)), 690, 300, 1.15, -7)
        + at(paper(rect(-200, -140, 400, 280, INK, 16)) + paper(rect(-165, -105, 330, 150, SKY, 6)) + ink(rect(-130, -70, 160, 13, WHITE, 6) + rect(-130, -40, 230, 13, WHITE, 6))
             + ink("".join(rect(-150 + n * 26, 112, 16, 28, YELLOW, 1) for n in range(9))), 960, 610, 1.05, 6),
    "qr-code-scams": at(qr(), 800, 450, 1.6, -4) + at(paper(path("M-150 -150H150V40L40 150H-150Z", RED)) + paper(path("M150 40L40 150C30 100 30 60 48 40C70 26 110 30 150 40Z", "#e08a92")), 1010, 640, .95, -4)
        + at(hook(WHITE), 985, 650, .75, -4),
    "usb-c-cables-explained": paper(line("M560 420C560 720 260 700 270 470S520 170 640 130", 16, WHITE)) + paper(line("M1040 420C1040 740 1350 720 1330 470S1080 170 960 130", 40, BLUE))
        + at(usb(INK), 560, 370, 1.5) + at(usb(INK), 1040, 370, 1.5) + at(paper(path("M10 -80L-50 14H-8L-22 84L46 -20H2Z", YELLOW)), 1180, 480, 1.3),
    "sell-or-give-away-windows-pc": paper(path("M480 480L560 400H1040L1120 480Z", "#a9793f")) + at(laptop(WHITE), 800, 360, 1.05) + at(ink(line("M-60 0L-18 42L66 -46", 20, GREEN)), 800, 330)
        + paper(rect(480, 480, 640, 300, "#d3a266", 4)) + paper(rect(765, 480, 70, 300, "#e5c392", 0))
        + paper(line("M1085 520C1130 470 1180 470 1205 510", 8, INK)) + at(paper(path("M-60 -70L0 -120L60 -70V110H-60ZM12 -76A12 12 0 1 0 -12 -76A12 12 0 1 0 12 -76Z", YELLOW)), 1215, 600, 1.15, -10),
    "fake-captcha-paste-command": at(paper(rect(-330, -215, 660, 430, WHITE, 16)) + paper(path("M-330 -150V-199Q-330 -215 -314 -215H314Q330 -215 330 -199V-150Z", INK)) + ink(circ(-295, -182, 11, RED) + circ(-262, -182, 11, YELLOW) + circ(-229, -182, 11, MINT))
             + paper(f'<rect x="-100" y="-82" width="200" height="200" rx="10" fill="none" stroke="{INK}" stroke-width="28"/>') + paper(line("M-48 18L-8 62L92 -62", 32, RED)), 800, 540, 1, 0)
        + paper(line("M800 -20V190", 7, YELLOW)) + at(hook(), 800, 385, 1.05),
    "office-2021-end-of-support": at(doc("chart"), 985, 420, 1.45, 11) + at(doc("grid"), 620, 420, 1.45, -11) + at(doc("lines"), 800, 430, 1.55) + paper(rect(400, 530, 800, 56, INK, 2))
        + at(paper(path("M-8 -100A100 100 0 0 0 -30 96L-4 40L-32 0L6 -44Z", RED)), 784, 558, 1.05, -5) + at(paper(path("M8 -100A100 100 0 0 1 -14 98L14 42L-14 2L24 -42Z", RED)), 822, 562, 1.05, 7),
    "wake-on-lan-from-phone": at(paper(path("M40 -90A95 95 0 1 0 78 62A78 78 0 0 1 40 -90Z", INK)), 1330, 215, .95, 15) + at(phone(WHITE), 395, 480, 1.3, -6) + at(ink(circ(0, 0, 34, GREEN)), 395, 480, 1.3, -6) + at(waves(GREEN, 3, 56, 26), 540, 470)
        + at(monitor(INK), 1030, 450, 1.35) + at(paper("".join(f'<g transform="rotate({a})">{rect(-7, -118, 14, 40, YELLOW, 7)}</g>' for a in (-75, -45, -15, 15, 45, 75)) + path("M-66 0A66 66 0 0 1 66 0Z", YELLOW)), 1030, 470, 1.1)
        + paper(rect(766, 470, 528, 115, GREEN, 4)),
    "how-long-phone-updates": at(sum((at(leaf(GREEN if n < 5 else "#a8a294"), 620 + n * 60, 310 - (12 if n in (2, 3, 4) else 0), 1.15, -48 + n * 16) for n in range(6)), []) + at(leaf("#b9b3a4"), 1090, 600, 1.15, 118)
        + at(phone(PALE), 770, 520, 1.55) + at(shield(VIOLET), 770, 520, .95), 20, -20),
    "ai-chatbot-privacy-settings": at(bubble(VIOLET), 720, 460, 1.45) + at(redacted(), 1010, 360, 1.15, 14) + paper(path("M364 460C364 300 520 214 720 214C760 214 800 217 836 224L960 640C890 680 810 700 720 700C520 700 364 600 364 460Z", "#7650b8")) + at(lock(), 450, 660, 1.05, -8),
    "is-wifi-7-worth-it": paper(line("M430 560C600 560 640 330 1090 360", 46, GREEN)) + paper(line("M430 590C640 590 700 470 1090 440", 46, MINT)) + paper(line("M430 620C660 640 760 600 1090 520", 46, YELLOW))
        + at(router(), 400, 590, 1.05) + at(laptop(SKY), 1140, 420, 1.05),
}

DEFS = f"""<defs>
<filter id="paper" filterUnits="userSpaceOnUse" x="-40" y="-40" width="1680" height="980" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4" result="warp"/>
<feDisplacementMap in="SourceGraphic" in2="warp" scale="5" xChannelSelector="R" yChannelSelector="G" result="cut"/>
<feTurbulence type="fractalNoise" baseFrequency=".32 .5" numOctaves="4" seed="9" result="fibre"/>
<feDiffuseLighting in="fibre" surfaceScale=".6" diffuseConstant="1.14" lighting-color="#fff" result="light"><feDistantLight azimuth="235" elevation="62"/></feDiffuseLighting>
<feComposite in="light" in2="cut" operator="in" result="grain"/>
<feBlend in="grain" in2="cut" mode="multiply" result="sheet"/>
<feGaussianBlur in="cut" stdDeviation="1" result="ea"/><feOffset in="ea" dx="-1.6" dy="-1.8" result="eb"/>
<feComposite in="cut" in2="eb" operator="out" result="ec"/><feColorMatrix in="ec" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .22 0" result="edge"/>
<feDropShadow in="cut" dx="3" dy="4" stdDeviation="2.5" flood-color="#17242d" flood-opacity=".34" result="s1"/>
<feDropShadow in="cut" dx="10" dy="14" stdDeviation="13" flood-color="#17242d" flood-opacity=".26" result="s2"/>
<feMerge><feMergeNode in="s2"/><feMergeNode in="s1"/><feMergeNode in="sheet"/><feMergeNode in="edge"/></feMerge>
</filter>
<radialGradient id="room" cx=".35" cy=".25" r=".95"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#24333e" stop-opacity=".09"/></radialGradient></defs>"""


def svg(layers):
    body = "".join(f'<g filter="url(#paper)">{b}</g>' if k == "paper" else f'<g opacity=".92">{b}</g>' for k, b in layers)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900">{DEFS}'
            f'<g filter="url(#paper)"><rect x="-40" y="-40" width="1680" height="980" fill="{BG}"/></g>{body}<rect width="1600" height="900" fill="url(#room)"/></svg>')


def browser():
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if os.path.exists(p):
            return p
    return shutil.which("chromium") or shutil.which("google-chrome") or sys.exit("No Chromium browser found")


def render(slug, exe, tmp):
    page, png = os.path.join(tmp, slug + ".html"), os.path.join(tmp, slug + ".png")
    with open(page, "w", encoding="utf-8") as f:
        f.write(f'<!DOCTYPE html><style>body{{margin:0;overflow:hidden}}svg{{display:block}}</style>{svg(SCENES[slug])}')
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", "--window-size=1600,900", f"--user-data-dir={os.path.join(tmp, 'p-' + slug)}",
                    f"--screenshot={png}", "file:///" + page.replace("\\", "/")], check=True, capture_output=True, timeout=120)
    img = Image.open(png).convert("RGB")
    assert img.size == (1600, 900), (slug, img.size)
    for width, name in ((1200, slug), (480, slug + "-s")):
        img.resize((width, width * 9 // 16), Image.LANCZOS).save(os.path.join(OUT, name + ".webp"), quality=76, method=6)


def main():
    os.makedirs(OUT, exist_ok=True)
    todo, exe = sys.argv[1:] or list(SCENES), browser()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda s: render(s, exe, tmp), todo))
    print(len(todo), "covers")


if __name__ == "__main__":
    main()

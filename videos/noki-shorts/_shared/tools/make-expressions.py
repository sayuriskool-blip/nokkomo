# Makes new Noki (and Grandpa) expressions as edits of the kit's own poses (body, hair, outline untouched;
# only eyelids / eyes / beak / tongue are painted, in the kit's flat thick-outline style).
# Usage: python make-expressions.py <_shared/chars dir> <kit poses dir>
import sys, os
from PIL import Image, ImageDraw

CHARS, KIT = sys.argv[1], sys.argv[2]
S = 4  # draw at 4x, then downsample for clean anti-aliased edges
OL = (17, 17, 17, 255)
WHITE = (253, 253, 253, 255)
ORANGE = (246, 160, 58, 255)
ORANGE_DK = (226, 128, 40, 255)
MOUTH = (92, 30, 42, 255)
TONGUE_DRY = (214, 160, 146, 255)
CRACK = (150, 82, 72, 255)
SWEAT = (150, 214, 248, 255)

EYES = [(180, 302, -0.07), (401, 302, 0.07)]  # centre x, centre y, eyelid tilt (outer corners droop)
R = 43


def P(*pts):
    return [(x * S, y * S) for x, y in pts]


def base(name="noki-front"):
    im = Image.open(os.path.join(CHARS, f"{name}.png")).convert("RGBA")
    return im.resize((im.width * S, im.height * S), Image.BICUBIC)


def eyelids(im, d, eyes=None, R=R, pad=5):
    """Droopy half-closed lids over the kit's own eyes."""
    for cx, cy, tilt in (eyes or EYES):
        lid_y = lambda x: cy + 0.08 * R + tilt * (x - cx)
        # paint face-white over the part of the eye above the lid line
        mask = Image.new("L", im.size, 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([(cx - R - pad) * S, (cy - R - pad) * S, (cx + R + pad) * S, (cy + R + pad) * S], fill=255)
        cut = Image.new("L", im.size, 0)
        ImageDraw.Draw(cut).polygon(P((cx - R - 12, cy - R - 20), (cx + R + 12, cy - R - 20),
                                      (cx + R + 12, lid_y(cx + R + 12)), (cx - R - 12, lid_y(cx - R - 12))), fill=255)
        from PIL import ImageChops
        m = ImageChops.multiply(mask, cut)
        im.paste(Image.new("RGBA", im.size, WHITE), (0, 0), m)
        # the lid edge: a thick outline across the eye
        x0, x1 = cx - R - 4, cx + R + 4
        d.line(P((x0, lid_y(x0)), (x1, lid_y(x1))), fill=OL, width=9 * S, joint="curve")
        for x in (x0, x1):
            d.ellipse([(x - 4.5) * S, (lid_y(x) - 4.5) * S, (x + 4.5) * S, (lid_y(x) + 4.5) * S], fill=OL)
        # a small low sparkle so the eye keeps the kit's white highlight
        d.ellipse([(cx - 14) * S, (cy + 10) * S, (cx - 4) * S, (cy + 20) * S], fill=WHITE)


def squint(im, d):
    """Eyes squeezed shut into > <."""
    for (cx, cy, _), sign in zip(EYES, (1, -1)):
        d.ellipse([(cx - R - 6) * S, (cy - R - 6) * S, (cx + R + 6) * S, (cy + R + 6) * S], fill=WHITE)
        d.line(P((cx - 24 * sign, cy - 22), (cx + 20 * sign, cy), (cx - 24 * sign, cy + 22)), fill=OL, width=11 * S, joint="curve")


def bez(p0, p1, p2, n=24):
    return [((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0], (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]) for t in [i / n for i in range(n + 1)]]


def shape(d, pts, fill, w=7):
    d.polygon(P(*pts), fill=fill)
    d.line(P(*pts, pts[0]), fill=OL, width=w * S, joint="curve")


def dry_mouth(im, d, tongue_len=62):
    """Beak hanging open with a wide, dried-out, cracked tongue flopping out."""
    # erase the kit's lower beak
    d.ellipse([220 * S, 344 * S, 360 * S, 444 * S], fill=WHITE)
    # mouth interior
    shape(d, bez((246, 356), (290, 380), (334, 356)) + bez((334, 356), (330, 412), (290, 414))[1:] + bez((290, 414), (250, 412), (246, 356))[1:], MOUTH)
    # lower beak, dropped open
    shape(d, bez((242, 398), (290, 386), (338, 398)) + bez((338, 398), (326, 440), (290, 442))[1:] + bez((290, 442), (254, 440), (242, 398))[1:], ORANGE)
    # wide dry tongue lolling out over the lower beak
    ty1 = 384 + tongue_len
    shape(d, [(262, 384), (318, 384)] + bez((318, 384), (322, ty1 + 6), (290, ty1 + 8))[1:] + bez((290, ty1 + 8), (258, ty1 + 6), (262, 384))[1:], TONGUE_DRY)
    d.line(P((290, 392), (290, ty1 - 10)), fill=CRACK, width=4 * S)
    for (x, y) in [(270, 404), (303, 418), (274, ty1 - 14), (306, ty1 - 6)]:
        d.line(P((x, y), (x + 6, y + 5), (x + 1, y + 11)), fill=CRACK, width=3 * S, joint="curve")
    # upper beak, kit-like rounded shape, drawn on top
    up = bez((226, 352), (236, 326), (290, 316)) + bez((290, 316), (344, 326), (354, 352))[1:] + bez((354, 352), (322, 378), (290, 378))[1:] + bez((290, 378), (258, 378), (226, 352))[1:]
    shape(d, up, ORANGE)
    d.line(P(*bez((246, 352), (290, 366), (334, 352))), fill=ORANGE_DK, width=4 * S)


def sweat(d, x=468, y=226):
    pts = bez((x, y - 28), (x + 4, y - 8), (x + 15, y + 4)) + bez((x + 15, y + 4), (x + 16, y + 20), (x, y + 21))[1:] + bez((x, y + 21), (x - 16, y + 20), (x - 15, y + 4))[1:] + bez((x - 15, y + 4), (x - 4, y - 8), (x, y - 28))[1:]
    shape(d, pts, SWEAT, 5)


def save(im, name):
    if not name.startswith(("noki-", "grandpa-", "grandma-")):
        name = f"noki-{name}"
    small = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    small.save(os.path.join(CHARS, f"{name}.png"))
    kit = small.resize((small.width // 2, small.height // 2), Image.LANCZOS)  # kit poses are at original size
    kit.save(os.path.join(KIT, f"{name}.png"))
    print("saved", name)


im = base(); d = ImageDraw.Draw(im); eyelids(im, d); dry_mouth(im, d); sweat(d); save(im, "dry-mouth")
im = base(); d = ImageDraw.Draw(im); squint(im, d); dry_mouth(im, d, tongue_len=92); sweat(d); sweat(d, 110, 236); save(im, "parched")
im = base(); d = ImageDraw.Draw(im); eyelids(im, d); save(im, "tired")


# ---------- Grandpa: dry mouth, edited from his surprised pose (beak already open in an "O", flippers on cheeks) ----------
def tongue_out(d, cx=275, top=382, bottom=452, half=19):
    """A dried-out, cracked tongue hanging out of an open beak."""
    shape(d, [(cx - half, top), (cx + half, top)] + bez((cx + half, top), (cx + half + 3, bottom + 4), (cx, bottom + 6))[1:] + bez((cx, bottom + 6), (cx - half - 3, bottom + 4), (cx - half, top))[1:], TONGUE_DRY, 6)
    d.line(P((cx, top + 8), (cx, bottom - 8)), fill=CRACK, width=4 * S)
    for (x, y) in [(cx - 11, top + 18), (cx + 7, top + 32), (cx - 9, bottom - 14)]:
        d.line(P((x, y), (x + 5, y + 4), (x + 1, y + 9)), fill=CRACK, width=3 * S, joint="curve")


GP_EYES = [(181, 293, -0.07), (374, 293, 0.07)]
im = base("grandpa-surprised"); d = ImageDraw.Draw(im); eyelids(im, d, GP_EYES, R=46, pad=2); tongue_out(d); sweat(d, 445, 222); save(im, "grandpa-dry-mouth")


# ---------- Grandma: dry mouth, edited from her surprised pose (beak open in an "O", glasses + pearls untouched) ----------
GM_EYES = [(182, 297, -0.07), (376, 297, 0.07)]
im = base("grandma-surprised"); d = ImageDraw.Draw(im); eyelids(im, d, GM_EYES, R=49, pad=5); tongue_out(d, cx=276, top=385, bottom=452, half=18); sweat(d, 452, 226); save(im, "grandma-dry-mouth")

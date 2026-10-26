"""Vectorize the Nokkomo penguin from reference frames.

Base parts (body, flippers, feet, tuft, gloss, face mask, belly shading, cheeks) come from the
Halloween ad frame at 4.5s. Eyes and beaks for each expression are traced from other frames and
aligned onto the base using the two blush cheeks. Output: JSON with SVG path data in the base
frame's 720x1280 coordinate space.
"""
import json, sys, numpy as np, cv2

REF = sys.argv[1]  # folder with the extracted frames
OUT = sys.argv[2]

PAL = {
    "black": (8, 6, 8), "white": (251, 251, 251), "blue": (180, 207, 240), "pink": (236, 198, 236),
    "orange": (244, 130, 4), "orange2": (238, 118, 0), "orangeD": (232, 90, 18), "brown": (135, 46, 11), "mouth": (51, 14, 18),
    "mouth2": (90, 20, 35), "tongue": (238, 125, 158),
    "bgo": (239, 137, 37), "bgo2": (227, 119, 30), "bgs": (194, 93, 21), "bgd": (222, 111, 23),
    "bgp": (232, 160, 168), "bgp2": (220, 150, 160), "bgo3": (245, 147, 40), "bgo4": (248, 160, 60),
}
NAMES = list(PAL)
PALA = np.array([PAL[n] for n in NAMES], dtype=np.float32)
BG = {"bgo", "bgo2", "bgs", "bgd", "bgp", "bgp2", "bgo3", "bgo4"}


def classify(img):
    flat = img.reshape(-1, 3).astype(np.float32)
    d = ((flat[:, None, :] - PALA[None, :, :]) ** 2).sum(-1)
    return d.argmin(1).reshape(img.shape[:2])


def cls(lab, *names):
    m = np.zeros(lab.shape, bool)
    for n in names:
        m |= lab == NAMES.index(n)
    return m


def fill_holes(m):
    m = m.astype(np.uint8) * 255
    h, w = m.shape
    ff = m.copy()
    mask = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 255)
    return (m | cv2.bitwise_not(ff)) > 0


def comps(m, min_area=1):
    n, lab, st, cen = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    out = []
    for i in range(1, n):
        if st[i, 4] >= min_area:
            out.append(dict(mask=lab == i, area=int(st[i, 4]), bbox=st[i, :4].tolist(), c=cen[i].tolist()))
    return sorted(out, key=lambda c: -c["area"])


def ell(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def catmull(p):
    n = len(p)
    if n < 3:
        return ""
    s = f"M{p[0][0]:.1f} {p[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        b1 = p1 + (p2 - p0) / 6.0
        b2 = p2 - (p3 - p1) / 6.0
        s += f"C{b1[0]:.1f} {b1[1]:.1f} {b2[0]:.1f} {b2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return s + "Z"


def paths(m, xf=None, min_area=12, holes=True, scale=4, eps=2.2, blur=0.6):
    m8 = m.astype(np.uint8) * 255
    big = cv2.resize(m8, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    big = cv2.GaussianBlur(big, (0, 0), scale * blur)
    _, big = cv2.threshold(big, 127, 255, cv2.THRESH_BINARY)
    cs, _ = cv2.findContours(big, cv2.RETR_CCOMP if holes else cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in cs:
        if abs(cv2.contourArea(c)) < min_area * scale * scale:
            continue
        a = cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(float) / scale
        if xf is not None:
            a = xf(a)
        out.append(catmull(a))
    return "".join(out)


def load(name):
    img = cv2.imread(f"{REF}/{name}")[:, :, ::-1].copy()
    return img, classify(img)


def cheeks(lab, roi):
    x0, y0, x1, y1 = roi
    m = cls(lab, "pink")
    m[:y0] = 0; m[y1:] = 0; m[:, :x0] = 0; m[:, x1:] = 0
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, ell(2)) > 0
    cc = [c for c in comps(m, 150)][:2]
    cc.sort(key=lambda c: c["c"][0])
    return cc


def face_features(img, lab, roi, xf):
    """Return eyesL, eyesR (black layers) and the beak layers for one frame, in base coordinates."""
    x0, y0, x1, y1 = roi
    inroi = np.zeros(lab.shape, bool); inroi[y0:y1, x0:x1] = True
    ink = cls(lab, "black") & inroi
    orange = cls(lab, "orange", "orange2", "bgo3", "bgo4") & inroi
    # beak: biggest orange blob near the centre of the roi
    ob = comps(orange, 200)
    cx = (x0 + x1) / 2
    ob = sorted(ob, key=lambda c: abs(c["c"][0] - cx) + 0.0 * c["area"])[0]
    bx, by, bw, bh = ob["bbox"]
    feat = cls(lab, "black", "orange", "orange2", "bgo3", "bgo4", "orangeD", "bgd", "bgs", "brown", "mouth", "mouth2", "tongue") & inroi
    blob = comps(cv2.dilate(feat.astype(np.uint8), ell(1)) > 0, 50)
    blob = [b for b in blob if b["mask"][int(ob["c"][1]), int(ob["c"][0])]][0]["mask"]
    pad = 14
    box = np.zeros(lab.shape, bool)
    box[by - 9 : y1, bx - pad : bx + bw + pad] = True
    beak_region = blob & box

    def clean(mm, close=1, opn=1, min_area=40, fill=False):
        mm = cv2.morphologyEx(mm.astype(np.uint8), cv2.MORPH_CLOSE, ell(close)) > 0 if close else mm
        mm = cv2.morphologyEx(mm.astype(np.uint8), cv2.MORPH_OPEN, ell(opn)) > 0 if opn else mm
        keep = np.zeros_like(mm)
        for c in comps(mm, min_area):
            keep |= c["mask"]
        return fill_holes(keep) if fill else keep

    # Stacked layers (each drawn on top of the previous) instead of a colour partition, so the white
    # face can never show through between pieces: black silhouette -> orange -> mouth -> tongue.
    beak = {}
    sil_b = clean(beak_region, close=2, opn=1, min_area=200, fill=True)
    beak["black"] = paths(sil_b, xf, holes=False, eps=3.6, blur=1.1)
    orange_b = clean(cls(lab, "orange", "orange2", "bgo3", "bgo4", "orangeD", "bgd", "bgs", "brown") & sil_b, close=1, opn=1, min_area=60)
    if orange_b.sum() > 60:
        beak["orange"] = paths(orange_b, xf, holes=False, eps=3.6, blur=1.1)
    mouth_b = clean(cls(lab, "mouth", "mouth2", "tongue") & sil_b, close=2, opn=1, min_area=60, fill=True)
    if mouth_b.sum() > 60:
        beak["mouth"] = paths(mouth_b, xf, holes=False, eps=3.6, blur=1.1)
    tongue_b = clean(cls(lab, "tongue") & sil_b, close=2, opn=2, min_area=200, fill=True)
    if tongue_b.sum() > 200:
        beak["tongue"] = paths(tongue_b, xf, holes=False, eps=3.0, blur=1.0)
    # eyes: isolated ink blobs in the roi that are not part of the beak or the body
    eyes = np.zeros(lab.shape, bool)
    for c in comps(ink, 25):
        bx2, by2, bw2, bh2 = c["bbox"]
        touches_edge = bx2 <= x0 or by2 <= y0 or bx2 + bw2 >= x1 or by2 + bh2 >= y1
        if touches_edge or (c["mask"] & beak_region).any() or c["area"] > 20000:
            continue
        eyes |= c["mask"]
    mid = int(round((cheek_mid_x(lab, roi))))
    eyes = cv2.morphologyEx(eyes.astype(np.uint8), cv2.MORPH_CLOSE, ell(1)) > 0
    left = eyes.copy(); left[:, mid:] = False
    right = eyes.copy(); right[:, :mid] = False
    return dict(eyesL=paths(left, xf, eps=2.6, blur=0.85), eyesR=paths(right, xf, eps=2.6, blur=0.85), beak=beak,
                eyeBoxes=[bbox_xf(left, xf), bbox_xf(right, xf)], beakBox=bbox_xf(beak_region, xf))


_cm = {}
def cheek_mid_x(lab, roi):
    cc = cheeks(lab, roi)
    return (cc[0]["c"][0] + cc[1]["c"][0]) / 2


def bbox_xf(m, xf):
    ys, xs = np.nonzero(m)
    pts = np.array([[xs.min(), ys.min()], [xs.max(), ys.max()]], float)
    if xf is not None:
        pts = xf(pts)
    return [round(v, 1) for v in pts.ravel().tolist()]


def mirror_left(m, cx=357):
    """Make a mask symmetric by mirroring its left half onto the right (removes the sweat-drop notch)."""
    out = m.copy()
    left = m[:, : cx + 1]
    w = m.shape[1]
    out[:, cx:] = False
    for x in range(cx, min(w, 2 * cx + 1)):
        out[:, x] = m[:, 2 * cx - x]
    return out


def similarity(src, dst):
    (a, b), (c, d) = src, dst
    va, vd = np.subtract(b, a), np.subtract(d, c)
    s = np.hypot(*vd) / np.hypot(*va)
    ang = np.arctan2(vd[1], vd[0]) - np.arctan2(va[1], va[0])
    R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]) * s
    ma, mc = (np.add(a, b)) / 2, (np.add(c, d)) / 2
    return lambda p: (np.asarray(p, float) - ma) @ R.T + mc


out = {"base": {}, "expr": {}}

# ---------- base frame ----------
img, lab = load("hw_4.5.png")
H, W = lab.shape
bgm = cls(lab, *BG)
sil = fill_holes(cv2.morphologyEx((~bgm).astype(np.uint8), cv2.MORPH_CLOSE, ell(2)) > 0)
sil = comps(sil, 1000)[0]["mask"]
feet_m = cls(lab, "orange", "orange2", "brown") & sil
feet_m[:1080] = False
feet = [c for c in comps(feet_m, 400)][:2]
feet_all = np.zeros_like(sil)
for f in feet:
    feet_all |= fill_holes(cv2.dilate(f["mask"].astype(np.uint8), ell(2)) > 0)
blk = sil & ~feet_all
blk = comps(blk, 1000)[0]["mask"]
core = cv2.morphologyEx(blk.astype(np.uint8), cv2.MORPH_OPEN, ell(52)) > 0
core_b = blk & (cv2.dilate(core.astype(np.uint8), ell(6)) > 0)
rest = blk & ~core_b
rc = comps(rest, 60)
flips = sorted([c for c in rc if c["c"][1] > 800][:2], key=lambda c: c["c"][0])
# body keeps the head dome and the tuft; only the two flippers are split off
body = blk & ~(flips[0]["mask"] | flips[1]["mask"])
body = fill_holes(comps(body, 1000)[0]["mask"])
body[:597] = False  # tuft hairs are drawn as strokes
_yy, _xx = np.mgrid[:body.shape[0], :body.shape[1]]
body |= ((_xx - 512) ** 2 + (_yy - 706) ** 2) < 24 ** 2  # patch where the sweat drop sat on the head
body = comps(body, 1000)[0]["mask"]
body = mirror_left(body)
out["base"]["body"] = paths(body, holes=False, eps=5.0, blur=1.6)
out["base"]["flipL"] = paths(flips[0]["mask"], holes=False, eps=4.0, blur=1.4)
out["base"]["flipR"] = paths(flips[1]["mask"], holes=False, eps=4.0, blur=1.4)
out["base"]["tuft"] = ""
out["base"]["feet"] = [paths(fill_holes(f["mask"]), holes=False, eps=3.5, blur=1.2) for f in sorted(feet, key=lambda c: c["c"][0])]

roi0 = (190, 650, 530, 1000)
light = cls(lab, "white", "blue", "pink") & body
ff = face_features(img, lab, roi0, None)
featmask = np.zeros_like(body)
# face shape = light region + everything enclosed by it (eyes, beak), but not the black V wedge above the beak
face = light.copy()
face = cv2.morphologyEx(face.astype(np.uint8), cv2.MORPH_CLOSE, ell(3)) > 0
face = comps(face, 5000)[0]["mask"]
face_f = fill_holes(face)
bb = ff["beakBox"]
beakfill = np.zeros_like(face_f); beakfill[int(bb[1]) + 6 : int(bb[3]), int(bb[0]) : int(bb[2])] = True
face_f = fill_holes(face_f | (beakfill & body))
face_f = cv2.morphologyEx(face_f.astype(np.uint8), cv2.MORPH_OPEN, ell(3)) > 0
face_f = mirror_left(face_f)
out["base"]["face"] = paths(face_f, holes=False, eps=5.0, blur=1.6)
blue = cls(lab, "blue") & face_f
blue = cv2.morphologyEx(blue.astype(np.uint8), cv2.MORPH_OPEN, ell(2)) > 0
blue = cv2.morphologyEx(blue.astype(np.uint8), cv2.MORPH_CLOSE, ell(4)) > 0
out["base"]["blue"] = paths(blue, holes=False, min_area=200, eps=5.0, blur=1.6)
gloss = cls(lab, "white") & body & ~face_f
gl = np.zeros_like(gloss)
for c in comps(gloss, 6):
    x, y, w, h = c["bbox"]
    if 480 < x < 540 and 670 < y < 740:  # the sweat drop in this frame, not part of the character
        continue
    gl |= c["mask"]
yy, xx = np.mgrid[:gl.shape[0], :gl.shape[1]]
gl &= ((xx - 512) ** 2 + (yy - 706) ** 2) > 26 ** 2
out["base"]["gloss"] = paths(gl, holes=False, min_area=6, blur=0.45)
cc = cheeks(lab, roi0)
out["base"]["cheeks"] = paths(cc[0]["mask"] | cc[1]["mask"], holes=False, eps=3.0, blur=1.4)
base_cheeks = [cc[0]["c"], cc[1]["c"]]
out["base"]["cheekCentres"] = base_cheeks
out["base"]["bodyBox"] = bbox_xf(body, None)
out["base"]["flipBoxes"] = [bbox_xf(f["mask"], None) for f in flips]
out["expr"]["worried"] = ff

# ---------- expression frames ----------
FRAMES = {
    "smileClosed": ("h_7.0.png", (150, 650, 570, 862)),
    "openSmile": ("h_9.0.png", (150, 640, 570, 850)),
    "yell": ("k_1.0.png", (600, 200, 1300, 1080)),
    "grinK": ("k_3.9.png", (700, 400, 1260, 700)),
    "laughK": ("k_4.6.png", (680, 330, 1280, 640)),
}
for key, (fn, roi) in FRAMES.items():
    try:
        img2, lab2 = load(fn)
        roi = (max(0, roi[0]), roi[1], min(lab2.shape[1], roi[2]), min(lab2.shape[0], roi[3]))
        cc2 = cheeks(lab2, roi)
        xf = similarity([cc2[0]["c"], cc2[1]["c"]], base_cheeks)
        out["expr"][key] = face_features(img2, lab2, roi, xf)
        print("ok", key, [round(v) for v in cc2[0]["c"] + cc2[1]["c"]])
    except Exception as e:
        print("FAIL", key, repr(e))

json.dump(out, open(OUT, "w"))
print("base parts:", {k: (len(v) if isinstance(v, str) else v) for k, v in out["base"].items() if k not in ("feet",)})

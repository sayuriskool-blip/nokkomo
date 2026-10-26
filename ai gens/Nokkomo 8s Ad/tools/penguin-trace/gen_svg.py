"""Build the penguin rig <svg> from the traced paths (peng.json) plus hand-drawn outfits/props
in the same 720x1280 reference coordinate space. Writes an SVG fragment for index.html."""
import json, re, sys

d = json.load(open(sys.argv[1]))
b = d["base"]
E = d["expr"]
INK, ORANGE, BROWN, MOUTH, TONGUE = "#070507", "#f48204", "#8a300c", "#3a0c12", "#ec7c9c"
FACE, BLUE, CHEEK = "#fbfbfb", "#b4cff0", "#eac6ec"


HID = ' opacity="0"'


def subpaths(p):
    out = []
    for sp in re.findall(r"M[^M]*", p):
        n = [float(v) for v in re.findall(r"-?\d+\.?\d*", sp)]
        xs, ys = n[0::2], n[1::2]
        out.append((sp, (max(xs) - min(xs)) * (max(ys) - min(ys)), (min(xs), min(ys), max(xs), max(ys))))
    return sorted(out, key=lambda t: -t[1])


face_sp = subpaths(b["face"])
face = face_sp[0][0]
gloss = b["gloss"]
blue = subpaths(b["blue"])[0][0]


def beak(name, gid, hidden=True, tongue_id=None):
    L = E[name]["beak"]
    s = [f'<g id="{gid}"{HID if hidden else ""}>']
    for k, col in [("black", INK), ("orange", "url(#beakGrad)"), ("mouth", MOUTH)]:
        if k in L:
            s.append(f'<path d="{L[k]}" fill="{col}"/>')
    if "tongue" in L:
        tid = f' id="{tongue_id}"' if tongue_id else ""
        s.append(f'<path{tid} d="{L["tongue"]}" fill="{TONGUE}"/>')
    s.append("</g>")
    return "".join(s)


def eyes(gid, left, right, extra="", hidden=True):
    return (f'<g id="{gid}"{HID if hidden else ""}><path d="{left}{right}" fill="{INK}" fill-rule="evenodd"/>{extra}</g>')


def star(cx, cy, r):
    return f'<path d="M{cx} {cy-r} Q{cx} {cy} {cx+r} {cy} Q{cx} {cy} {cx} {cy+r} Q{cx} {cy} {cx-r} {cy} Q{cx} {cy} {cx} {cy-r} Z" fill="#fff"/>'


o = E["openSmile"]


def shift(p, dx):
    nums = re.findall(r"-?\d+\.?\d*", p)
    out, i = [], 0
    def rep(m):
        nonlocal i
        v = float(m.group(0))
        if i % 2 == 0:
            v += dx
        i += 1
        return f"{v:.1f}"
    return re.sub(r"-?\d+\.?\d*", rep, p)


_lb = o["eyeBoxes"][0]
_dx = 2 * (357 - (_lb[0] + _lb[2]) / 2) + 2
OPEN_L = o["eyesL"]
OPEN_R = shift(o["eyesL"], _dx)
o["eyeBoxes"][1] = [_lb[0] + _dx, _lb[1], _lb[2] + _dx, _lb[3]]
(lx0, ly0, lx1, ly1), (rx0, ry0, rx1, ry1) = o["eyeBoxes"]
lcx, lcy, rcx, rcy = (lx0 + lx1) / 2, (ly0 + ly1) / 2, (rx0 + rx1) / 2, (ry0 + ry1) / 2
EYE_L, EYE_R = (round(lcx), round(lcy)), (round(rcx), round(rcy))

sparkle = star(lx1 - 12, ly0 + 22, 15) + star(rx1 - 11, ry0 + 22, 14)
lids = ""
for (x0, y0, x1, y1) in o["eyeBoxes"]:
    cy = (y0 + y1) / 2 + 4
    lids += f'<rect x="{x0-6:.1f}" y="{y0-6:.1f}" width="{x1-x0+12:.1f}" height="{cy-y0+6:.1f}" fill="{FACE}"/>'
    lids += f'<path d="M{x0-8:.1f} {cy:.1f} Q{(x0+x1)/2:.1f} {cy+6:.1f} {x1+8:.1f} {cy:.1f}" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
    lids += f'<path d="M{x0:.1f} {y1+12:.1f} Q{(x0+x1)/2:.1f} {y1+20:.1f} {x1:.1f} {y1+12:.1f}" fill="none" stroke="#b99ad8" stroke-width="5" stroke-linecap="round"/>'


def spiral(cx, cy):
    return (f'<path class="spiral" d="M{cx} {cy} m-3 0 a3 3 0 1 1 6 0 a8 8 0 1 1 -16 0 a14 14 0 1 1 28 0 '
            f'a20 20 0 1 1 -40 0 a27 27 0 1 1 54 0" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')


svg = []
A = svg.append
A('<svg id="pSvg" viewBox="40 540 640 640" width="832" height="832">')
A('<defs><linearGradient id="beakGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f99c2a"/><stop offset="0.55" stop-color="#f48204"/><stop offset="1" stop-color="#e0560e"/></linearGradient></defs>')
A('<g id="tilt">')
A('''<g id="o-seatback" opacity="0" stroke-linejoin="round">
  <path d="M118 640 C 118 560 170 548 230 548 L486 548 C 546 548 598 560 598 640 L612 1100 L104 1100 Z" fill="#2f4f8f" stroke="#162a52" stroke-width="7"/>
  <path d="M150 640 C 150 590 190 580 236 580 L480 580 C 526 580 566 590 566 640 L578 1090 L138 1090 Z" fill="#3a63ad"/>
  <path d="M250 552 L466 552 L460 600 L256 600 Z" fill="#eef2f7" stroke="#9aa6b8" stroke-width="4"/>
</g>''')
# feet
A('<g id="feet">' + "".join(f'<path d="{f}" fill="#f7941d" stroke="#b5530c" stroke-width="3" stroke-linejoin="round"/>' for f in b["feet"]) + "</g>")
# behind the body: pool float back half, airline seat
A('''<g id="o-poolback" opacity="0" fill="none">
  <path d="M62 1010 A295 70 0 0 1 652 1010" stroke="#0a0708" stroke-width="72"/>
  <path id="floatBackC" d="M62 1010 A295 70 0 0 1 652 1010" stroke="#e8423f" stroke-width="60"/>
</g>''')
# flippers sit behind the body (as in both ads); waves stay up-and-outward so they remain visible
A(f'''<g id="flipL">
  <path d="{b["flipL"]}" fill="{INK}"/>
  <g id="rose" opacity="0">
    <path d="M70 1006 C 64 972 56 946 60 914" fill="none" stroke="#2f8a3a" stroke-width="7" stroke-linecap="round"/>
    <path d="M60 964 C 44 956 32 964 28 976 C 42 980 56 974 60 964 Z" fill="#3fa34d" stroke="#1d5a26" stroke-width="3"/>
    <circle cx="60" cy="898" r="24" fill="#e0263f" stroke="#5a0a14" stroke-width="5"/>
    <path d="M50 896 C 54 884 70 886 70 898 C 70 908 54 910 54 900" fill="none" stroke="#8f0f24" stroke-width="4" stroke-linecap="round"/>
  </g>
</g>''')
A(f'''<g id="flipR">
  <path d="{b["flipR"]}" fill="{INK}"/>
  <g id="pencil" opacity="0" stroke="#3a2a10" stroke-width="4" stroke-linejoin="round">
    <rect x="644" y="912" width="20" height="86" rx="3" fill="#f6c431"/>
    <rect x="644" y="898" width="20" height="16" rx="3" fill="#f49ac1"/>
    <path d="M644 998 L664 998 L654 1022 Z" fill="#f1d3a1"/>
  </g>
  <g id="mintHold" opacity="0">
    <ellipse cx="662" cy="998" rx="40" ry="27" fill="#d8d8d8" stroke="#9a9a9a" stroke-width="3"/>
    <ellipse cx="662" cy="989" rx="40" ry="25" fill="#ffffff" stroke="#bdbdbd" stroke-width="3"/>
  </g>
</g>''')

# body + tuft + gloss
A(f'<path id="body" d="{b["body"]}" fill="{INK}" stroke="{INK}" stroke-width="1.2"/>')
A(f'''<g id="tuft" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round">
  <path d="M352 602 C 346 588 334 580 336 568 C 338 560 348 562 348 570"/>
  <path d="M362 602 C 364 586 376 574 392 578"/>
</g>''')
A('''<g id="tuft-slick" opacity="0">
  <path d="M276 650 C 280 576 432 556 476 626 C 446 606 400 602 357 614 C 326 624 298 636 276 650 Z" fill="#070507" stroke="#070507" stroke-width="3" stroke-linejoin="round"/>
  <path d="M300 610 Q348 580 412 588 M314 630 Q356 608 406 610" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round" opacity="0.85"/>
</g>''')
A('<path d="M168 792 C 168 738 186 690 222 654 C 252 626 292 610 336 604" fill="none" stroke="#ffffff" stroke-width="3.5" stroke-linecap="round" opacity="0.95"/>')
A('<circle cx="410" cy="624" r="7" fill="#ffffff"/><circle cx="443" cy="638" r="7" fill="#ffffff"/>')
# face
A(f'<path id="face" d="{face}" fill="{FACE}"/>')
A(f'<path id="belly" d="{blue}" fill="{BLUE}"/>')
A(f'<path id="cheeks" d="{b["cheeks"]}" fill="{CHEEK}"/>')
# eyes
A('<g id="eyes">')
A(eyes("ev-worried", E["worried"]["eyesL"], E["worried"]["eyesR"], hidden=False))
A(eyes("ev-open", OPEN_L, OPEN_R))
A(eyes("ev-grin", E["grinK"]["eyesL"], E["grinK"]["eyesR"]))
A(eyes("ev-yell", E["yell"]["eyesL"], E["yell"]["eyesR"]))
A(eyes("ev-closed", E["smileClosed"]["eyesL"], E["smileClosed"]["eyesR"]))
A(eyes("ev-laugh", E["laughK"]["eyesL"], E["laughK"]["eyesR"]))
A(eyes("ev-wink", OPEN_L, E["smileClosed"]["eyesR"]))
A(eyes("ev-sparkle", OPEN_L, OPEN_R, sparkle))
A(eyes("ev-tired", OPEN_L, OPEN_R, lids))
A(f'<g id="ev-spiral" opacity="0"><g id="spL">{spiral(*EYE_L)}</g><g id="spR">{spiral(*EYE_R)}</g></g>')
A("</g>")
# beaks
A(beak("worried", "bk-worried", hidden=False))
A(beak("smileClosed", "bk-smile"))
A(beak("openSmile", "bk-open"))
A(beak("yell", "bk-yell", tongue_id="tongueY"))
A(beak("grinK", "bk-grin"))
A(beak("laughK", "bk-laugh"))

# outfits (front)
A('''<g id="o-date" opacity="0" stroke-linejoin="round">
  <path d="M357 888 L309 862 C 300 878 300 900 309 916 Z" fill="#d6233c" stroke="#3a0a12" stroke-width="5"/>
  <path d="M357 888 L405 862 C 414 878 414 900 405 916 Z" fill="#d6233c" stroke="#3a0a12" stroke-width="5"/>
  <rect x="344" y="875" width="26" height="26" rx="8" fill="#b01a30" stroke="#3a0a12" stroke-width="5"/>
</g>''')
A(f'''<g id="o-finals" opacity="0">
  <circle cx="{EYE_L[0]}" cy="{EYE_L[1]}" r="54" fill="rgba(210, 235, 255, 0.22)" stroke="#2a2a2a" stroke-width="8"/>
  <circle cx="{EYE_R[0]}" cy="{EYE_R[1]}" r="54" fill="rgba(210, 235, 255, 0.22)" stroke="#2a2a2a" stroke-width="8"/>
  <path d="M{EYE_L[0]+52} {EYE_L[1]-6} Q357 {EYE_L[1]-22} {EYE_R[0]-52} {EYE_R[1]-6} M{EYE_L[0]-54} {EYE_L[1]-8} L178 {EYE_L[1]-22} M{EYE_R[0]+54} {EYE_R[1]-8} L538 {EYE_R[1]-22}" fill="none" stroke="#2a2a2a" stroke-width="7" stroke-linecap="round"/>
  <path d="M258 634 C 258 604 456 604 456 634 L456 660 C 404 674 310 674 258 660 Z" fill="#1f2b46" stroke="#0a0f1c" stroke-width="6" stroke-linejoin="round"/>
  <path d="M357 544 L526 598 L357 652 L188 598 Z" fill="#2a3a63" stroke="#0a0f1c" stroke-width="6" stroke-linejoin="round"/>
  <circle cx="357" cy="598" r="8" fill="#f2c230" stroke="#8a6a10" stroke-width="3"/>
  <path id="tassel" d="M357 598 Q452 608 494 618 L494 690" fill="none" stroke="#f2c230" stroke-width="6" stroke-linecap="round"/>
  <rect x="485" y="686" width="18" height="36" rx="5" fill="#f2c230" stroke="#8a6a10" stroke-width="3"/>
</g>''')
A('''<g id="o-speech" opacity="0" stroke-linejoin="round">
  <path d="M345 864 L369 864 L374 884 L340 884 Z" fill="#1f56b8" stroke="#0b1f44" stroke-width="5"/>
  <path d="M342 884 L372 884 L386 952 L357 978 L328 952 Z" fill="#2f6fd6" stroke="#0b1f44" stroke-width="5"/>
  <path d="M196 982 L518 982 L500 1180 L214 1180 Z" fill="#8b5a2b" stroke="#3a2410" stroke-width="7"/>
  <path d="M232 1042 L482 1042 M238 1102 L476 1102" stroke="#6e4520" stroke-width="5" fill="none" stroke-linecap="round"/>
  <circle cx="357" cy="1072" r="26" fill="#f2c230" stroke="#3a2410" stroke-width="5"/>
  <rect x="174" y="954" width="366" height="40" rx="10" fill="#a9713a" stroke="#3a2410" stroke-width="7"/>
  <path d="M396 956 C 404 920 398 892 384 872" fill="none" stroke="#2b2b2b" stroke-width="8" stroke-linecap="round"/>
  <ellipse cx="378" cy="860" rx="14" ry="20" fill="#3a3a3a" stroke="#111" stroke-width="4" transform="rotate(24 378 860)"/>
</g>''')
A('''<g id="o-flight" opacity="0" stroke-linejoin="round">
  <path d="M164 772 C 158 600 556 600 550 772" fill="none" stroke="#1d1d24" stroke-width="18" stroke-linecap="round"/>
  <path d="M176 760 C 176 622 538 622 538 760" fill="none" stroke="#4b4b58" stroke-width="5" stroke-linecap="round"/>
  <rect x="136" y="722" width="48" height="96" rx="22" fill="#e8423f" stroke="#2a0a0a" stroke-width="6"/>
  <rect x="530" y="722" width="48" height="96" rx="22" fill="#e8423f" stroke="#2a0a0a" stroke-width="6"/>
  <path d="M150 1016 Q357 1062 564 1016" fill="none" stroke="#2a2f3a" stroke-width="40" stroke-linecap="round"/>
  <path d="M150 1016 Q357 1062 564 1016" fill="none" stroke="#6f7c92" stroke-width="30" stroke-linecap="round"/>
  <rect x="326" y="1016" width="62" height="42" rx="8" fill="#dfe4ea" stroke="#4a4f58" stroke-width="5"/>
  <rect x="340" y="1028" width="34" height="18" rx="4" fill="#b4bcc7"/>
</g>''')
A('''<g id="o-pool" opacity="0">
  <g transform="rotate(-6 357 640)">
    <path d="M266 622 Q302 612 342 622 Q344 658 306 662 Q266 658 266 622 Z" fill="#1e1e2a" stroke="#ffd84d" stroke-width="8" stroke-linejoin="round"/>
    <path d="M372 622 Q412 612 448 622 Q448 658 410 662 Q370 658 372 622 Z" fill="#1e1e2a" stroke="#ffd84d" stroke-width="8" stroke-linejoin="round"/>
    <path d="M342 628 Q357 618 372 628" fill="none" stroke="#ffd84d" stroke-width="7"/>
    <path d="M280 632 L298 626 M386 632 L404 626" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity="0.8"/>
  </g>
  <path d="M62 1010 A295 70 0 0 0 652 1010" fill="none" stroke="#0a0708" stroke-width="72"/>
  <path id="floatFrontC" d="M62 1010 A295 70 0 0 0 652 1010" fill="none" stroke="#e8423f" stroke-width="60"/>
  <path d="M110 1036 A260 58 0 0 0 604 1036" fill="none" stroke="#ffffff" stroke-width="9" stroke-linecap="round" opacity="0.55"/>
</g>''')

# flippers: in front of the body so raised/waving flippers are never hidden behind the head
# effects that ride with the penguin
A('''<g id="sweat" fill="#a8dcfa" stroke="#2a6fa0" stroke-width="3">
  <g transform="translate(512 706)"><path class="drop" d="M0 -17 C 8 -4 11 3 11 9 A11 11 0 0 1 -11 9 C -11 3 -8 -4 0 -17 Z"/></g>
  <g transform="translate(200 716)"><path class="drop" d="M0 -17 C 8 -4 11 3 11 9 A11 11 0 0 1 -11 9 C -11 3 -8 -4 0 -17 Z"/></g>
  <g transform="translate(532 790)"><path class="drop" d="M0 -17 C 8 -4 11 3 11 9 A11 11 0 0 1 -11 9 C -11 3 -8 -4 0 -17 Z"/></g>
</g>
<g id="hearts" opacity="0" fill="#ff5c8a" stroke="#6a0a2a" stroke-width="3.5">
  <g transform="translate(130 650)"><path class="heart" d="M0 8 C -13 -8 -26 5 -13 18 L0 31 L13 18 C 26 5 13 -8 0 8 Z"/></g>
  <g transform="translate(596 626)"><path class="heart" d="M0 8 C -13 -8 -26 5 -13 18 L0 31 L13 18 C 26 5 13 -8 0 8 Z"/></g>
  <g transform="translate(540 566)"><path class="heart" d="M0 8 C -13 -8 -26 5 -13 18 L0 31 L13 18 C 26 5 13 -8 0 8 Z"/></g>
</g>
<g id="qmarks" opacity="0" font-family="Lilita, sans-serif" font-size="80" fill="#141012" stroke="#ffffff" stroke-width="7" paint-order="stroke">
  <text class="q" x="100" y="690">?</text><text class="q" x="596" y="680">?</text><text class="q" x="150" y="600">?</text>
</g>
<g id="bang" opacity="0" fill="#ff3b3b" stroke="#141012" stroke-width="6" stroke-linejoin="round">
  <path d="M556 586 L580 586 L575 652 L561 652 Z"/><circle cx="568" cy="672" r="11"/>
  <path d="M596 586 L620 586 L615 652 L601 652 Z"/><circle cx="608" cy="672" r="11"/>
</g>
<g id="zz" opacity="0" font-family="Lilita, sans-serif" fill="#ffffff" stroke="#1d4f70" stroke-width="6" paint-order="stroke">
  <text class="z" x="560" y="640" font-size="54">Z</text><text class="z" x="600" y="590" font-size="40">z</text>
</g>
<g id="sparkles" opacity="0" fill="#ffe066" stroke="#8a6a10" stroke-width="3">
  <path class="spk" d="M130 620 Q130 646 156 646 Q130 646 130 672 Q130 646 104 646 Q130 646 130 620 Z"/>
  <path class="spk" d="M600 610 Q600 638 628 638 Q600 638 600 666 Q600 638 572 638 Q600 638 600 610 Z"/>
  <path class="spk" d="M206 548 Q206 568 226 568 Q206 568 206 588 Q206 568 186 568 Q206 568 206 548 Z"/>
  <path class="spk" d="M520 544 Q520 566 542 566 Q520 566 520 588 Q520 566 498 566 Q520 566 520 544 Z"/>
</g>''')
A("</g></svg>")
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(svg))
json.dump({"EYE_L": EYE_L, "EYE_R": EYE_R}, open(sys.argv[3], "w"))
print("eyes", EYE_L, EYE_R, "bytes", sum(len(x) for x in svg))

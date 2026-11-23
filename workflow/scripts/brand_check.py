#!/usr/bin/env python3
"""
brand_check.py - automatic Nokkomo brand-rule gate for Noki short videos.

    python brand_check.py PROJECT_DIR --video RENDER.mp4 [--json OUT.json] [--skip-hyperframes]

It checks three things and writes one report:
  1. the rendered MP4 (ffprobe): 1080x1920, audio, 7-10 s, fps, size, codecs, and that the
     last frame matches the first (SSIM) so the Reel loops seamlessly;
  2. the HyperFrames composition (PROJECT_DIR/index.html and any sub-compositions):
     captions (caption 1 inside the profile-grid crop), bottle, logo + handle, banned /
     legal-line words in every visible text, character poses, the old traced rig, the bottom
     fifth of the frame;
  3. `hyperframes check PROJECT_DIR` (unless --skip-hyperframes).

Errors block automatic posting (the video is held for a human); warnings are reported only.
Exit code: 0 = pass, 1 = fail. Report shape: {"pass", "errors", "warnings", "facts"}.
With --json OUT.json the report is written there and a human summary goes to stdout;
without --json the JSON goes to stdout and the summary to stderr.

Rules come from C:\\Users\\PC\\OneDrive\\Nokkomo\\CLAUDE.md and videos\\noki-shorts\\_shared\\BRIEF.md.
Python 3.10+, standard library only.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import traceback
from html.parser import HTMLParser
from pathlib import Path

CHECKER_VERSION = "1.1.0"

# ---------------------------------------------------------------- environment
NOKKOMO_ROOT = Path(__file__).resolve().parents[2]
KIT_DIR = NOKKOMO_ROOT / "brand/noki-kit"
BRAND_KIT_LOGO = NOKKOMO_ROOT / "brand/brand-kit" / "nokkomo logo.png"
SHARED_BRAND = NOKKOMO_ROOT / "videos" / "noki-shorts" / "_shared" / "brand"
MINICONDA = Path(r"C:\pinokio\bin\miniconda")
WINGET_FFMPEG_GLOB = r"C:\Users\PC\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\ffmpeg-*\bin"

# ---------------------------------------------------------------- brand constants
FRAME_W, FRAME_H = 1080, 1920
BOTTOM_FIFTH_Y = FRAME_H * 4 // 5          # 1536: Instagram's buttons cover everything below
GRID_CROP_TOP = (FRAME_H - FRAME_W * 4 // 3) // 2   # 240: the profile grid shows a centered 3:4 crop (y 240-1680)
GRID_SAFE_TOP = 300                        # caption 1 (the cover / grid thumbnail) starts at or below this y
LOOP_SSIM_PASS, LOOP_SSIM_FAIL = 0.98, 0.95  # first vs last frame: >= PASS loops seamlessly, < FAIL is an error
DUR_MIN, DUR_MAX, DUR_TOL = 7.0, 10.0, 0.05
MAX_BYTES = 100 * 1024 * 1024
FLAVORS = ("strawberry", "lemon", "watermelon", "passionfruit")
DRY_FACES = ("dry-mouth", "parched", "tired")
HANDLE = "@nokkomomints"
SITE = "nokkomomints.com"


class Report:
    def __init__(self) -> None:
        self.errors: list[dict] = []
        self.warnings: list[dict] = []
        self.facts: dict = {}

    def _add(self, bucket: list, code: str, message: str, detail: dict) -> None:
        item = {"code": code, "message": message}
        item.update({k: v for k, v in detail.items() if v is not None})
        if item not in bucket:
            bucket.append(item)

    def error(self, code: str, message: str, **detail) -> None:
        self._add(self.errors, code, message, detail)

    def warn(self, code: str, message: str, **detail) -> None:
        self._add(self.warnings, code, message, detail)

    def to_dict(self) -> dict:
        return {"pass": not self.errors, "errors": self.errors, "warnings": self.warnings, "facts": self.facts}


def _excerpt(s: str, n: int = 120) -> str:
    s = re.sub(r"\s+", " ", s.replace("\x00", " ")).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


# =================================================================== HTML tree
VOID_TAGS = frozenset("area base br col embed hr img input link meta param source track wbr".split())
INLINE_TAGS = frozenset("a abbr b bdi bdo br cite code data dfn em font i kbd mark q s samp small span strong sub sup time tspan u var textpath".split())
NO_TEXT_TAGS = frozenset("script style template noscript title head desc metadata".split())


class Node:
    __slots__ = ("tag", "attrs", "children", "parent", "line", "raw")

    def __init__(self, tag: str, attrs, parent: "Node | None", line: int) -> None:
        self.tag = tag
        self.attrs = {k.lower(): (v if v is not None else "") for k, v in attrs}
        self.children: list = []
        self.parent = parent
        self.line = line
        self.raw = ""  # raw content of <script>/<style>

    @property
    def id(self) -> str:
        return self.attrs.get("id", "")

    @property
    def classes(self) -> list[str]:
        return self.attrs.get("class", "").split()

    def walk(self):
        stack = [self]
        while stack:
            n = stack.pop()
            yield n
            stack.extend(reversed([c for c in n.children if isinstance(c, Node)]))

    def label(self) -> str:
        s = self.tag + (f"#{self.id}" if self.id else "")
        if self.classes:
            s += "." + ".".join(self.classes)
        return s


class _TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", [], None, 0)
        self.stack = [self.root]

    def _new(self, tag, attrs) -> Node:
        node = Node(tag, attrs, self.stack[-1], self.getpos()[0])
        self.stack[-1].children.append(node)
        return node

    def handle_starttag(self, tag, attrs):
        node = self._new(tag, attrs)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self._new(tag, attrs)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        cur = self.stack[-1]
        if cur.tag in ("script", "style"):
            cur.raw += data
        else:
            cur.children.append(data)


def parse_html(src: str) -> Node:
    b = _TreeBuilder()
    b.feed(src)
    b.close()
    return b.root


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def full_text(node: Node) -> str:
    out: list[str] = []

    def rec(n: Node) -> None:
        for c in n.children:
            if isinstance(c, str):
                out.append(c)
            elif c.tag == "br":
                out.append(" ")
            elif c.tag not in NO_TEXT_TAGS:
                block = c.tag not in INLINE_TAGS
                out.append(" " if block else "")
                rec(c)
                out.append(" " if block else "")

    rec(node)
    return _norm("".join(out))


def own_text(node: Node) -> str:
    """Text of a block element including inline children, excluding nested blocks."""
    out: list[str] = []

    def rec(n: Node) -> None:
        for c in n.children:
            if isinstance(c, str):
                out.append(c)
            elif c.tag == "br":
                out.append(" ")
            elif c.tag in INLINE_TAGS:
                rec(c)
            else:
                out.append(" ")

    rec(node)
    return _norm("".join(out))


def walk_visible(node: Node):
    """Yield element nodes, not descending into script/style/head/etc."""
    stack = [node]
    while stack:
        n = stack.pop()
        if n.tag in NO_TEXT_TAGS:
            continue
        yield n
        stack.extend(reversed([c for c in n.children if isinstance(c, Node)]))


def find_first(root: Node, tag: str) -> Node | None:
    for n in root.walk():
        if n.tag == tag:
            return n
    return None


# =================================================================== CSS
def _split_decls(block: str) -> dict:
    decls: dict = {}
    buf: list[str] = []
    depth = 0
    quote = None
    for ch in block + ";":
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            buf.append(ch)
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch == ";" and depth == 0:
            d = "".join(buf).strip()
            buf = []
            if ":" in d:
                k, v = d.split(":", 1)
                decls[k.strip().lower()] = v.replace("!important", "").strip()
            continue
        buf.append(ch)
    return decls


_PSEUDO_EL = re.compile(r"::?(before|after|first-line|first-letter|marker|placeholder|selection)\b")


def _parse_compound(t: str):
    t = _PSEUDO_EL.sub("", t)
    if "[" in t or "(" in t:
        return None
    root = ":root" in t
    t = t.replace(":root", "")
    if ":" in t:
        return None
    m = re.match(r"^([a-zA-Z][\w-]*|\*)?", t)
    tag = m.group(1) if m and m.group(1) and m.group(1) != "*" else None
    ids = tuple(re.findall(r"#([\w-]+)", t))
    classes = tuple(re.findall(r"\.([\w-]+)", t))
    if root:
        tag = "html"
    if not (tag or ids or classes or t.startswith("*")):
        return None
    return (tag.lower() if tag else None, ids, classes)


def _parse_selector(sel: str):
    pseudo = bool(_PSEUDO_EL.search(sel))
    toks = re.sub(r"\s*([>+~])\s*", r" \1 ", sel.strip()).split()
    parts, comb = [], " "
    for t in toks:
        if t in (">", "+", "~"):
            comb = t
            continue
        comp = _parse_compound(t)
        if comp is None:
            return None, pseudo
        parts.append((comp, comb))
        comb = " "
    return (parts or None), pseudo


class Rule:
    __slots__ = ("selector", "parts", "pseudo", "decls", "order", "spec", "origin")

    def __init__(self, selector, parts, pseudo, decls, order, origin):
        self.selector, self.parts, self.pseudo, self.decls, self.order, self.origin = selector, parts, pseudo, decls, order, origin
        ids = sum(len(c[1]) for c, _ in parts) if parts else 0
        cls = sum(len(c[2]) for c, _ in parts) if parts else 0
        tags = sum(1 for c, _ in parts if c[0]) if parts else 0
        self.spec = (ids, cls, tags)


def parse_css(css: str, origin: str, order_start: int = 0) -> list[Rule]:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    rules: list[Rule] = []
    order = order_start
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sel_text = m.group(1).split(";")[-1].strip()
        if not sel_text or sel_text.startswith("@"):
            continue
        decls = _split_decls(m.group(2))
        for sel in sel_text.split(","):
            sel = sel.strip()
            if not sel or re.fullmatch(r"(from|to|[\d.]+%)", sel):
                continue
            parts, pseudo = _parse_selector(sel)
            rules.append(Rule(sel, parts, pseudo, decls, order, origin))
            order += 1
    return rules


def _match_compound(node: Node, comp) -> bool:
    tag, ids, classes = comp
    if tag and node.tag != tag:
        return False
    if ids and any(node.id != i for i in ids):
        return False
    if classes:
        have = set(node.classes)
        if any(c not in have for c in classes):
            return False
    return True


def _match_up(node: Node, parts, i: int) -> bool:
    if i == 0:
        return True
    comb = parts[i][1]
    anc = node.parent
    if comb in ("+", "~"):
        return False
    if comb == ">":
        return anc is not None and anc.tag != "#document" and _match_compound(anc, parts[i - 1][0]) and _match_up(anc, parts, i - 1)
    while anc is not None and anc.tag != "#document":
        if _match_compound(anc, parts[i - 1][0]) and _match_up(anc, parts, i - 1):
            return True
        anc = anc.parent
    return False


def match_selector(node: Node, parts) -> bool:
    return bool(parts) and _match_compound(node, parts[-1][0]) and _match_up(node, parts, len(parts) - 1)


def css_px(v: str | None, ref: float = FRAME_H) -> float | None:
    if v is None:
        return None
    v = v.strip()
    if not v:
        return None
    v = v.split()[0]
    m = re.fullmatch(r"(-?\d*\.?\d+)(px)?", v)
    if m:
        return float(m.group(1))
    m = re.fullmatch(r"(-?\d*\.?\d+)%", v)
    if m:
        return float(m.group(1)) * ref / 100.0
    return None


# =================================================================== JavaScript
PH = "\x00"  # placeholder for ${...} inside template literals
_IDENT_RE = re.compile(r"[A-Za-z_$\u00c0-\uffff][\w$\u00c0-\uffff]*")
_NUM_RE = re.compile(r"(?:0[xXbBoO][\da-fA-F_]+|(?:\d[\d_]*\.?[\d_]*|\.\d[\d_]*)(?:[eE][+-]?\d+)?)n?")
_REGEX_PREV_PUNCT = set("(,=:[!&|?{};+-*%<>~^")
_REGEX_PREV_KW = {"return", "typeof", "case", "in", "of", "new", "delete", "void", "throw", "else", "do", "instanceof", "yield", "await"}
_ESC = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}


class Tok:
    __slots__ = ("kind", "value", "start", "end")

    def __init__(self, kind, value, start, end):
        self.kind, self.value, self.start, self.end = kind, value, start, end


def _read_escape(src: str, j: int):
    if j + 1 >= len(src):
        return "", j + 1
    c = src[j + 1]
    if c in _ESC:
        return _ESC[c], j + 2
    if c == "u":
        if src.startswith("{", j + 2):
            k = src.find("}", j + 3)
            if k > 0:
                try:
                    return chr(int(src[j + 3:k], 16)), k + 1
                except ValueError:
                    pass
        h = src[j + 2:j + 6]
        if re.fullmatch(r"[0-9a-fA-F]{4}", h):
            return chr(int(h, 16)), j + 6
    if c == "x":
        h = src[j + 2:j + 4]
        if re.fullmatch(r"[0-9a-fA-F]{2}", h):
            return chr(int(h, 16)), j + 4
    if c == "\r" and src.startswith("\n", j + 2):
        return "", j + 3
    if c in "\n\r\u2028\u2029":
        return "", j + 2
    return c, j + 2


def _scan_regex(src: str, i: int) -> int:
    n, j, in_class = len(src), i + 1, False
    while j < n:
        ch = src[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "\n":
            return j
        if in_class:
            if ch == "]":
                in_class = False
        elif ch == "[":
            in_class = True
        elif ch == "/":
            j += 1
            while j < n and src[j].isalnum():
                j += 1
            return j
        j += 1
    return n


def _read_template(src: str, i: int):
    n, j = len(src), i + 1
    buf: list[str] = []
    inner: list[Tok] = []
    while j < n:
        ch = src[j]
        if ch == "\\":
            c, j = _read_escape(src, j)
            buf.append(c)
            continue
        if ch == "`":
            return "".join(buf), j + 1, inner
        if ch == "$" and j + 1 < n and src[j + 1] == "{":
            toks, nested, k = tokenize_js(src, j + 2, stop_at_close=True)
            inner.extend(t for t in toks if t.kind in ("str", "tmpl"))
            inner.extend(nested)
            buf.append(PH)
            j = k
            continue
        buf.append(ch)
        j += 1
    return "".join(buf), n, inner


def tokenize_js(src: str, i: int = 0, stop_at_close: bool = False):
    """Small JS lexer: strings, templates, identifiers, numbers, punctuation; comments dropped.
    Returns (tokens, literals nested inside template expressions, end index)."""
    toks: list[Tok] = []
    nested: list[Tok] = []
    n, depth = len(src), 0
    while i < n:
        c = src[i]
        if c.isspace():
            i += 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c in "'\"":
            j, buf = i + 1, []
            while j < n and src[j] != c and src[j] != "\n":
                if src[j] == "\\":
                    ch, j = _read_escape(src, j)
                    buf.append(ch)
                    continue
                buf.append(src[j])
                j += 1
            toks.append(Tok("str", "".join(buf), i, min(j + 1, n)))
            i = j + 1
            continue
        if c == "`":
            val, j, inner = _read_template(src, i)
            toks.append(Tok("tmpl", val, i, j))
            nested.extend(inner)
            i = j
            continue
        if c == "/":
            p = toks[-1] if toks else None
            if p is None or (p.kind == "punct" and p.value in _REGEX_PREV_PUNCT) or (p.kind == "ident" and p.value in _REGEX_PREV_KW):
                j = _scan_regex(src, i)
                toks.append(Tok("regex", src[i:j], i, j))
                i = j
                continue
            toks.append(Tok("punct", "/", i, i + 1))
            i += 1
            continue
        if c.isdigit() or (c == "." and i + 1 < n and src[i + 1].isdigit()):
            m = _NUM_RE.match(src, i)
            j = m.end() if m and m.end() > i else i + 1
            toks.append(Tok("num", src[i:j], i, j))
            i = j
            continue
        m = _IDENT_RE.match(src, i)
        if m:
            toks.append(Tok("ident", m.group(), i, m.end()))
            i = m.end()
            continue
        if stop_at_close:
            if c == "{":
                depth += 1
            elif c == "}":
                if depth == 0:
                    return toks, nested, i + 1
                depth -= 1
        toks.append(Tok("punct", c, i, i + 1))
        i += 1
    return toks, nested, i


_NOT_CALL_KW = {"if", "for", "while", "switch", "catch", "function", "return", "typeof", "await", "yield", "with", "do", "else", "in", "of"}


def _callee_before(toks: list[Tok], idx: int) -> str | None:
    j = idx - 1
    if j < 0 or toks[j].kind != "ident":
        return None
    chain = [toks[j].value]
    while j - 2 >= 0 and toks[j - 1].kind == "punct" and toks[j - 1].value == "." and toks[j - 2].kind == "ident":
        chain.insert(0, toks[j - 2].value)
        j -= 2
    if len(chain) == 1 and chain[0] in _NOT_CALL_KW:
        return None
    if j - 1 >= 0 and toks[j - 1].kind == "ident" and toks[j - 1].value == "function":
        return None
    return ".".join(chain)


def _literal_context(toks: list[Tok], idx: int, frames: list[dict]) -> dict:
    def tv(k):
        return toks[k].value if 0 <= k < len(toks) else None

    def tk(k):
        return toks[k].kind if 0 <= k < len(toks) else None

    t = toks[idx]
    prev, prev2, prev3, nxt = tv(idx - 1), tv(idx - 2), tv(idx - 3), tv(idx + 1)
    lit = {"value": t.value, "kind": t.kind, "role": None, "key": None, "prop": None, "style": False,
           "callee": None, "argi": None, "nested": (), "frame": None, "pos": t.start}
    top = frames[-1] if frames else None
    in_obj = top is not None and top["type"] == "{"
    if in_obj and nxt == ":" and prev in ("{", ","):
        lit["role"] = "key"
    elif in_obj and prev == ":" and tk(idx - 2) in ("ident", "str", "num") and prev3 in ("{", ","):
        lit["role"], lit["key"] = "value", prev2
    elif prev == "=" and tk(idx - 2) == "ident" and prev3 == ".":
        lit["role"], lit["prop"], lit["style"] = "assign", prev2, tv(idx - 4) == "style"
    elif prev == "=" and prev2 == "+" and tk(idx - 3) == "ident" and tv(idx - 4) == ".":
        lit["role"], lit["prop"], lit["style"] = "assign", prev3, tv(idx - 5) == "style"
    nested = []
    for f in reversed(frames):
        if f["type"] == "(":
            if f.get("callee"):
                lit["callee"], lit["argi"], lit["frame"] = f["callee"], f["argi"], f["id"]
            break
        nested.append(f["type"])
    lit["nested"] = tuple(reversed(nested))
    return lit


def analyze_js(src: str) -> dict:
    toks, nested, _ = tokenize_js(src)
    frames: list[dict] = []
    lits: list[dict] = []
    calls: dict[int, dict] = {}
    fid = 0
    closer = {")": "(", "]": "[", "}": "{"}
    for idx, t in enumerate(toks):
        if t.kind == "punct":
            v = t.value
            if v == "(":
                fid += 1
                callee = _callee_before(toks, idx)
                frames.append({"type": "(", "callee": callee, "argi": 0, "id": fid})
                if callee:
                    calls[fid] = {"callee": callee, "lits": [], "pos": t.start}
            elif v in "[{":
                fid += 1
                frames.append({"type": v, "argi": 0, "id": fid})
            elif v in closer:
                want = closer[v]
                for k in range(len(frames) - 1, -1, -1):
                    if frames[k]["type"] == want:
                        del frames[k:]
                        break
            elif v == "," and frames:
                frames[-1]["argi"] += 1
            continue
        if t.kind in ("str", "tmpl"):
            lit = _literal_context(toks, idx, frames)
            lits.append(lit)
            if lit["frame"] in calls:
                calls[lit["frame"]]["lits"].append(lit)
    for t in nested:
        lits.append({"value": t.value, "kind": t.kind, "role": "template-expr", "key": None, "prop": None, "style": False,
                     "callee": None, "argi": None, "nested": (), "frame": None, "pos": t.start})
    return {"lits": lits, "calls": calls, "toks": toks}


TEXT_PROPS = {"textcontent", "innertext", "innerhtml", "outerhtml", "nodevalue"}
NONTEXT_PROPS = {"id", "classname", "src", "href", "alt", "type", "name", "rel", "crossorigin", "csstext", "title", "lang",
                 "dir", "role", "srcset", "loading", "decoding", "preload", "tagname", "htmlfor", "target", "fill", "stroke",
                 "d", "viewbox", "transform", "width", "height", "volume", "currenttime"}
TEXT_KEYS = {"text", "textcontent", "innertext", "innerhtml", "html", "label", "caption", "txt", "say", "words", "word",
             "message", "msg", "line", "lines", "speech", "bubble"}
NONTEXT_CALLS = {"getElementById", "querySelector", "querySelectorAll", "getElementsByClassName", "getElementsByTagName",
                 "createElement", "createElementNS", "setAttribute", "setAttributeNS", "getAttribute", "removeAttribute",
                 "hasAttribute", "toggleAttribute", "addEventListener", "removeEventListener", "closest", "matches",
                 "remove", "toggle", "contains", "require", "fetch", "split", "join", "padStart", "padEnd", "toFixed",
                 "parseFloat", "parseInt", "Number", "indexOf", "includes", "startsWith", "endsWith", "getPropertyValue",
                 "setProperty", "removeProperty", "Error", "TypeError", "RangeError", "RegExp", "getComputedStyle", "$",
                 "registerPlugin", "toArray", "selector", "quickSetter", "quickTo", "getProperty", "killTweensOf"}
GSAP_METHODS = {"to", "from", "fromTo", "set", "add", "addLabel", "call", "staggerTo", "staggerFrom", "staggerFromTo",
                "tweenTo", "tweenFromTo", "seek", "play", "pause", "progress", "timeScale", "timeline"}


def classify_literal(lit: dict) -> str:
    """'text' (definitely rendered as text), 'nontext' (id, selector, style, ...) or 'candidate' (unknown)."""
    role = lit["role"]
    if role == "key":
        return "nontext"
    if role == "value":
        return "text" if (lit["key"] or "").lower() in TEXT_KEYS else "nontext"
    if role == "assign":
        p = (lit["prop"] or "").lower()
        if lit["style"]:
            return "nontext"
        if p in TEXT_PROPS:
            return "text"
        if p in NONTEXT_PROPS:
            return "nontext"
    callee = lit["callee"]
    if callee:
        parts = callee.split(".")
        first, last = parts[0], parts[-1]
        if callee in ("NK.el", "el"):  # NK.el(tag, cls, parent, style, html)
            if lit["argi"] >= 4:
                return "text"
            return "nontext"
        if first == "NK":
            return "nontext"  # NK.place / pose / bottle / word / say / ... take ids, names, selectors
        if last == "createTextNode":
            return "text"
        if last == "insertAdjacentHTML":
            return "text" if lit["argi"] == 1 else "nontext"
        if first in ("console", "gsap") or last in NONTEXT_CALLS or last in GSAP_METHODS:
            return "nontext"
        if callee.endswith("classList.add"):
            return "nontext"
    return "candidate"


_SELECTOR_RE = re.compile(r"^\s*[#.][A-Za-z_-][\w-]*(?:[\s>+~,]+[#.]?[A-Za-z_*][\w-]*(?:[#.][\w-]+)*)*\s*$")
_COLOR_RE = re.compile(r"^\s*#[0-9a-fA-F]{3,8}\s*$")
_PATH_RE = re.compile(r"(^\s*(https?:|data:|blob:|\.{0,2}/|assets/)|\.(png|jpe?g|gif|webp|avif|svg|mp3|wav|ogg|m4a|aac|mp4|webm|mov|woff2?|ttf|otf|css|m?js|json|html?)(\?\S*)?\s*$)", re.I)
_EASE_RE = re.compile(r"^(none|linear|power[0-4]|sine|back|elastic|bounce|expo|circ|quad|cubic|quart|quint|strong|steps|rough|slow)(\.(in|out|inOut))?(\([^)]*\))?$")
_POSPARAM_RE = re.compile(r"^[<>]?[+-]?=?[\d.]*%?$")
_MARKUP_RE = re.compile(r"<\s*[A-Za-z][\w:-]*(\s[^<>]*)?/?>")
CSS_WORDS = set("""px deg rad turn em rem vh vw vmin vmax ms s fr ch ex pt rgb rgba hsl hsla url calc var min max clamp translate
translatex translatey translatez translate3d rotate rotatex rotatey rotatez rotate3d scale scalex scaley scale3d skew skewx skewy
matrix matrix3d perspective blur sepia brightness contrast saturate grayscale invert hue drop shadow circle ellipse inset polygon
at linear radial conic repeating gradient solid dashed dotted double none auto absolute relative fixed static sticky center top
bottom left right transparent currentcolor inherit initial unset bold bolder normal italic hidden visible block inline flex grid
contain cover nowrap pre wrap uppercase lowercase pointer ease in out both forwards backwards infinite alternate reverse round butt
miter bevel evenodd nonzero sans serif monospace cursive x y z""".split())


def looks_nontext(s: str) -> bool:
    v = s.replace(PH, " ").strip()
    if not v:
        return True
    if _SELECTOR_RE.match(v) or _COLOR_RE.match(v) or _PATH_RE.search(v) or _EASE_RE.match(v) or _POSPARAM_RE.match(v):
        return True
    words = re.findall(r"[A-Za-z]+", v.lower())
    if words and all(w in CSS_WORDS for w in words):
        return True
    if not words and len(v.split()) > 1 and re.fullmatch(r"[\d\s.,%+\-*/()#]*", v):
        return True
    if re.search(r"\d", v) and re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz\d\s.,+\-]+", v):  # SVG path data
        return True
    return False


# =================================================================== project loading
class Doc:
    def __init__(self, path: Path, project: Path, offset: float):
        self.path = path
        self.rel = os.path.relpath(path, project)
        self.offset = offset
        self.html = path.read_text(encoding="utf-8", errors="replace")
        self.root = parse_html(self.html)
        self.rules: list[Rule] = []
        self.scripts: list[dict] = []  # {"origin", "line", "src", "an"}
        self.style_cache: dict = {}


def _is_library_script(name: str) -> bool:
    n = name.lower()
    return n == "noki.js" or n.endswith(".min.js") or n.startswith("gsap")


def load_docs(index: Path, project: Path, report: Report) -> list[Doc]:
    docs: list[Doc] = []
    seen: set = set()

    def load(path: Path, offset: float) -> None:
        key = str(path.resolve()).lower()
        if key in seen:
            return
        seen.add(key)
        doc = Doc(path, project, offset)
        docs.append(doc)
        base = path.parent
        order = 0
        for n in doc.root.walk():
            if n.tag == "link" and "stylesheet" in n.attrs.get("rel", "").lower():
                href = n.attrs.get("href", "")
                f = (base / href) if href and not re.match(r"^[a-z]+:", href, re.I) else None
                if f and f.is_file():
                    rules = parse_css(f.read_text(encoding="utf-8", errors="replace"), os.path.relpath(f, project), order)
                    doc.rules += rules
                    order += len(rules) + 1
            elif n.tag == "style":
                rules = parse_css(n.raw, f"{doc.rel} <style> line {n.line}", order)
                doc.rules += rules
                order += len(rules) + 1
            elif n.tag == "script":
                srcattr = n.attrs.get("src", "")
                if srcattr:
                    f = base / srcattr
                    if not re.match(r"^[a-z]+:", srcattr, re.I) and f.is_file() and not _is_library_script(f.name):
                        js = f.read_text(encoding="utf-8", errors="replace")
                        doc.scripts.append({"origin": os.path.relpath(f, project), "line": 1, "src": js, "an": analyze_js(js)})
                elif n.raw.strip():
                    doc.scripts.append({"origin": doc.rel, "line": n.line, "src": n.raw, "an": analyze_js(n.raw)})
        for n in doc.root.walk():
            sub = n.attrs.get("data-composition-src")
            if sub:
                f = (base / sub) if (base / sub).is_file() else (project / sub)
                if f.is_file():
                    load(f, offset + (_num(n.attrs.get("data-start")) or 0.0))
                else:
                    report.error("subcomposition_missing", f"sub-composition {sub!r} referenced by {n.label()} not found", where=doc.rel)

    load(index, 0.0)
    return docs


def _num(v) -> float | None:
    try:
        return float(str(v).strip())
    except (TypeError, ValueError):
        return None


def computed_style(doc: Doc, node: Node) -> dict:
    key = id(node)
    if key in doc.style_cache:
        return doc.style_cache[key]
    best: dict = {}
    for r in doc.rules:
        if r.parts is None or r.pseudo:
            continue
        if match_selector(node, r.parts):
            rank = (r.spec, r.order)
            for p, v in r.decls.items():
                cur = best.get(p)
                if cur is None or rank >= cur[0]:
                    best[p] = (rank, v)
    style = {p: v for p, (_, v) in best.items()}
    style.update(_split_decls(node.attrs.get("style", "")))
    doc.style_cache[key] = style
    return style


def _own_top(doc: Doc, node: Node) -> tuple[float | None, float | None, str]:
    st = computed_style(doc, node)
    pos = st.get("position", "")
    top = css_px(st.get("top"))
    if top is None and "inset" in st:
        top = css_px(st["inset"])
    bottom = css_px(st.get("bottom"))
    return top, bottom, pos


def static_top(doc: Doc, node: Node) -> float | None:
    """Absolute y of an element when it (and its positioned ancestors) have literal tops; else None."""
    own, _, pos = _own_top(doc, node)
    if own is None or pos not in ("absolute", "fixed", "relative"):
        return None
    total = own
    n = node.parent
    while n is not None and n.tag not in ("#document", "html", "body"):
        t, _, p = _own_top(doc, n)
        if t is not None and p in ("absolute", "fixed", "relative"):
            total += t
        n = n.parent
    return total


# =================================================================== text extraction
def collect_text_items(docs: list[Doc]) -> tuple[list[dict], list[str]]:
    """Every piece of text that may end up on screen, plus a 'corpus' of all attribute values and string
    literals (comments excluded) used for asset/pose references."""
    items: list[dict] = []
    corpus: list[str] = []

    def add(text, source, where):
        text = _norm(text.replace(PH, " "))
        if text:
            items.append({"text": text, "source": source, "where": where})

    def add_markup(markup: str, source: str, where: str):
        frag = parse_html(markup.replace(PH, " "))
        for n in walk_visible(frag):
            corpus.extend(v for v in n.attrs.values() if v)
            if n.tag not in INLINE_TAGS:
                add(own_text(n), source, where)

    for doc in docs:
        body = find_first(doc.root, "body") or doc.root
        for n in doc.root.walk():
            corpus.extend(v for v in n.attrs.values() if v)
        for n in walk_visible(body):
            if n.tag in INLINE_TAGS:
                continue
            for attr in ("value", "placeholder"):
                if n.tag in ("input", "textarea", "button") and n.attrs.get(attr):
                    add(n.attrs[attr], "html", f"{doc.rel} line {n.line} {n.label()}[{attr}]")
            add(own_text(n), "html", f"{doc.rel} line {n.line} {n.label()}")
        for r in doc.rules:
            corpus.extend(r.decls.values())
            c = r.decls.get("content")
            if c:
                for s in re.findall(r"\"((?:[^\"\\]|\\.)*)\"|'((?:[^'\\]|\\.)*)'", c):
                    add(s[0] or s[1], "css-content", f"{r.origin} {r.selector}")
        for sc in doc.scripts:
            for lit in sc["an"]["lits"]:
                v = lit["value"]
                corpus.append(v)
                line = sc["line"] + sc["src"].count("\n", 0, lit["pos"])
                where = f"{sc['origin']} line {line}"
                cls = classify_literal(lit)
                if cls == "nontext":
                    continue
                if _MARKUP_RE.search(v):
                    add_markup(v, "script-html", where)
                elif cls == "text":
                    add(v, "script-text", where)
                elif not looks_nontext(v):
                    add(v, "script-string", where)
    # de-duplicate (same text at the same place)
    seen, uniq = set(), []
    for it in items:
        k = (it["text"], it["where"])
        if k not in seen:
            seen.add(k)
            uniq.append(it)
    return uniq, corpus


# =================================================================== banned words
def _w(p: str) -> re.Pattern:
    return re.compile(r"(?<![A-Za-z0-9])(?:" + p + r")(?![A-Za-z0-9])", re.I)


HEALTH_TARGET = re.compile(r"(?<![a-z])(dry[\s-]*mouth|cotton[\s-]*mouth|mouths?|xerostomia|symptoms?|conditions?|saliva|throat|breath|dryness|disease|illness|pain)(?![a-z])", re.I)
CANDY_CONTEXT = re.compile(r"(?<![a-z])(halloween|candy|candies|sweets?|snacks?|desserts?|cookies?|cake|chocolate|lollipops?|pumpkins?|costumes?|trick)(?![a-z])", re.I)
CANDY_BEFORE = re.compile(r"(?:^|\s)(a|an|the|sweet|tasty|little|special|halloween|sugar-free|sugary|yummy|my|your|our|their|his|her|no|free|fizzy|minty|tiny|perfect|real|best)\s+$", re.I)
TRICK_OR_TREAT = re.compile(r"trick[\s-]*(?:or|'?n'?|and|&)[\s-]*treat", re.I)


def _before(text, m, n=30):
    return text[max(0, m.start() - n):m.start()]


def _after(text, m, n=40):
    return text[m.end():m.end() + n]


def h_treat(text, m):
    word = m.group(0).lower()
    if word.startswith("treatment"):
        return "error", "health-claim word"
    if TRICK_OR_TREAT.search(text[max(0, m.start() - 16):m.end()]):
        return "warning", "Halloween 'trick or treat' (candy sense, not a health claim)"
    if HEALTH_TARGET.search(_after(text, m)):
        return "error", "'treat' next to a mouth/health word reads as a treatment claim"
    if re.match(r"\s+(yo(ur)?self|ourselves|themselves|yo self)\b", _after(text, m), re.I):
        return "warning", "'treat yourself' (not a health claim)"
    if CANDY_BEFORE.search(_before(text, m)) or CANDY_CONTEXT.search(text) or re.match(r"\s*(bags?|bowls?|buckets?|pails?|time)\b", _after(text, m), re.I):
        return "warning", "'treat' in the candy/snack sense"
    return "error", "'treat' as a verb is a health-claim risk"


def h_relief(text, m):
    if HEALTH_TARGET.search(_after(text, m)):
        return "error", "relief claim about the mouth"
    return "warning", "'relieve/relief' can read as a health claim"


def h_shots(text, m):
    if re.search(r"(?<![a-z])(espresso|coffee|caffeine|latte|energy|flu|vaccine)(?![a-z])", text, re.I):
        return "warning", "'shots' in the espresso/coffee sense"
    return "error", "alcohol reference"


def h_beer(text, m):
    if re.search(r"root\s*$", _before(text, m), re.I):
        return "warning", "root beer (non-alcoholic)"
    return "error", "alcohol reference"


def h_smoke(text, m):
    if re.match(r"[\s-]*(alarms?|detectors?|machines?|signals?|bombs?)\b", _after(text, m), re.I) or re.search(r"holy\s*$", _before(text, m), re.I):
        return "warning", "'smoke' in a non-smoking sense (alarm, holy smokes...)"
    return "error", "smoking reference"


# (regex, category, severity or handler, note)
BANNED_RULES = [
    (_w(r"treat(?:s|ed|ing|ments?)?"), "health-claim", h_treat, None),
    (_w(r"cure(?:s|d)?|curing|cure-alls?"), "health-claim", "error", "health-claim word"),
    (_w(r"medicines?|medicinal|medical(?:ly)?|medicated|medications?|meds"), "health-claim", "error", "health-claim word"),
    (_w(r"heal(?:s|ed|ing|er|ers)?"), "health-claim", "error", "health-claim word"),
    (_w(r"therapy|therapies|therapeutic(?:ally)?"), "health-claim", "error", "health-claim word"),
    (_w(r"prevent(?:s|ed|ing|ion|ive|ative)?"), "health-claim", "error", "health-claim word"),
    (_w(r"remed(?:y|ies)"), "health-claim", "error", "health-claim word"),
    (_w(r"reliev(?:e|es|ed|ing)|relief"), "health-claim", h_relief, None),
    (_w(r"clinical(?:ly)?|prescri(?:be|bed|bes|ption|ptions)|diagnos\w*|pharmac\w*|drugs?"), "health-claim", "error", "health-claim word"),
    (_w(r"symptoms?|xerostomia|dosage|doses?|pills?|(?:doctor|dentist)[\s-]recommended|health(?:y|ier)?"), "health-claim", "warning", "may read as a health claim"),
    (_w(r"thc|cbd|weed|cannabis|marijuana|kush|ganja|stoner|stoned|420"), "substance", "error", "cannabis reference (Nokkomo has no THC)"),
    (_w(r"4[:/]20"), "substance", "warning", "possible 4:20 reference"),
    (_w(r"edibles|munchies"), "substance", "warning", "cannabis-adjacent slang"),
    (_w(r"beers?"), "substance", h_beer, None),
    (_w(r"alcohol(?:ic)?|wines?|vodka|tequila|whiske?y|rum|gin|liquor|booze|boozy|cocktails?|margaritas?|champagne|kegs?|kegger|hangover|hung[\s-]?over|drunk|tipsy"),
     "substance", "error", "alcohol reference"),
    (_w(r"shots"), "substance", h_shots, None),
    (_w(r"vape(?:s|d|r|rs)?|vaping|juul|e-?cigs?|cigs?|cigarettes?|cigars?|tobacco|nicotine|blunts?|bongs?|joints?|hookah"),
     "substance", "error", "smoking/vaping/cannabis reference"),
    (_w(r"smok(?:e|es|ed|ing|er|ers|y)"), "substance", h_smoke, None),
    (_w(r"watering[\s-]+mouth[\s-]+mints?"), "brand", "error", "the logo reads MOUTH WATERING MINTS"),
    (re.compile(r"(?<![A-Za-z0-9@])(?!nokkomo(?![A-Za-z0-9]))n[oa]c?k{1,3}[oa]m{1,2}[oa](?![A-Za-z0-9])", re.I), "brand", "error", "brand name misspelled (it is NOKKOMO)"),
]
SLEEP_RE = _w(r"sleep\w*|slept|asleep|naps?|napping|napped|doz(?:e|es|ed|ing)|snooz\w*|z{3,}|bedtime|nodding off")


def scan_banned(items: list[dict]) -> list[dict]:
    hits = []
    for it in items:
        text = it["text"]
        for rx, cat, sev, note in BANNED_RULES:
            for m in rx.finditer(text):
                if callable(sev):
                    s, why = sev(text, m)
                else:
                    s, why = sev, note
                hits.append({"severity": s, "category": cat, "term": m.group(0), "why": why,
                             "text": _excerpt(text, 160), "source": it["source"], "where": it["where"]})
    return hits


# =================================================================== colour helper (mint must be white)
def _colors(value: str) -> list[tuple[int, int, int]]:
    out = []
    for h in re.findall(r"#([0-9a-fA-F]{3,8})\b", value):
        if len(h) in (3, 4):
            out.append(tuple(int(c * 2, 16) for c in h[:3]))
        elif len(h) in (6, 8):
            out.append(tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)))
    for r, g, b in re.findall(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)", value):
        out.append((int(r), int(g), int(b)))
    named = {"red": (255, 0, 0), "pink": (255, 192, 203), "green": (0, 128, 0), "blue": (0, 0, 255), "yellow": (255, 255, 0),
             "orange": (255, 165, 0), "purple": (128, 0, 128), "lime": (0, 255, 0), "aqua": (0, 255, 255), "teal": (0, 128, 128)}
    for name, rgb in named.items():
        if re.search(rf"(?<![\w-]){name}(?![\w-])", value, re.I):
            out.append(rgb)
    return out


# =================================================================== composition checks
def check_composition(project: Path, report: Report, dump_text: bool = False, end_tag: bool = True) -> dict:
    facts: dict = {}
    index = project / "index.html"
    if not index.is_file():
        report.error("composition_missing", f"no index.html in {project}")
        return facts
    docs = load_docs(index, project, report)
    facts["files"] = [d.rel for d in docs]
    items, corpus = collect_text_items(docs)
    corpus_text = "\n".join(corpus)
    all_text = "\n".join(it["text"] for it in items)
    if dump_text:
        for it in items:
            print(f"[{it['source']}] {it['where']}: {it['text']}", file=sys.stderr)

    # ---- root composition
    root_node = None
    for n in docs[0].root.walk():
        if "data-composition-id" in n.attrs:
            root_node = n
            break
    if root_node is None:
        report.warn("no_root_composition", "no element with data-composition-id found in index.html")
    else:
        cw, ch, cd = _num(root_node.attrs.get("data-width")), _num(root_node.attrs.get("data-height")), _num(root_node.attrs.get("data-duration"))
        facts["composition"] = {"id": root_node.attrs.get("data-composition-id"), "width": cw, "height": ch, "duration": cd}
        if (cw and cw != FRAME_W) or (ch and ch != FRAME_H):
            report.warn("composition_size", f"composition is {cw:g}x{ch:g}, expected {FRAME_W}x{FRAME_H}")
        if cd is not None and not (DUR_MIN - DUR_TOL <= cd <= DUR_MAX + DUR_TOL):
            report.warn("composition_duration", f"composition data-duration is {cd:g} s (kit range {DUR_MIN:g}-{DUR_MAX:g} s)")

    # ---- captions
    caps = []
    for doc in docs:
        for n in doc.root.walk():
            if not ({"cap", "caption"} & set(n.classes)):
                continue
            start, dur, anc = None, None, n
            while anc is not None and start is None:
                start = _num(anc.attrs.get("data-start"))
                if start is not None and anc is n:
                    dur = _num(n.attrs.get("data-duration"))
                anc = anc.parent
            raw_start = n.attrs.get("data-start")
            if raw_start is not None and _num(raw_start) is None:
                report.warn("caption_start_unparsed", f"caption {n.label()} has non-numeric data-start={raw_start!r}; its timing was not checked")
            start = (start or 0.0) + doc.offset
            top = static_top(doc, n)
            caps.append({"id": n.id or n.label(), "start": round(start, 3), "duration": dur, "top": top,
                         "text": full_text(n), "file": doc.rel})
    caps.sort(key=lambda c: c["start"])
    facts["captions"] = caps
    if not caps:
        report.error("no_caption", "no caption elements (class \"cap\") found; the caption must be on screen from the first frame")
    else:
        at0 = [c for c in caps if abs(c["start"]) < 1e-6]
        if not at0:
            report.error("caption_not_at_start", f"no caption starts at data-start=\"0\" (first caption starts at {caps[0]['start']:g} s: \"{_excerpt(caps[0]['text'], 60)}\"); the caption must be on screen from the first frame")
        elif all(c["duration"] is not None and c["duration"] < 1.0 for c in at0):
            report.warn("caption_first_short", "the caption at 0 s is on screen for less than 1 s")
        for c in at0:
            if c["top"] is not None and c["top"] < GRID_SAFE_TOP:
                report.error("caption_grid_crop", f"caption {c['id']} starts at top={c['top']:g}px; Instagram's profile grid crops the top "
                             f"{GRID_CROP_TOP} px of the cover, so the headline gets cut off. Put it at top >= {GRID_SAFE_TOP}px (the shared .cap default is 320)")
        for c in caps:
            if not c["text"]:
                report.warn("caption_empty", f"caption {c['id']} has no text")
        if len(caps) < 3:
            report.warn("few_captions", f"only {len(caps)} caption(s); the beat sheet uses 3 (hook, payoff, end)")
        comp_end = (facts.get("composition") or {}).get("duration") or 1e9
        if not any((c["start"] + (c["duration"] if c["duration"] is not None else comp_end)) > 5.0 + 1e-6 for c in caps):
            report.warn("no_late_caption", "no caption is on screen after 5 s (the payoff and end beats need one)")
        for c in caps:
            if c["top"] is not None and c["top"] > 700:
                report.warn("caption_low", f"caption {c['id']} sits at top={c['top']:g}px; captions belong centered near the top")

    # ---- character poses
    poses: set[str] = set()
    pose_switches: set[str] = set()
    placed_files: list[tuple[str, Path]] = []
    flavors: set[str] = set()
    bottle_calls = 0
    for doc in docs:
        for sc in doc.scripts:
            for call in sc["an"]["calls"].values():
                cal = call["callee"]
                if cal == "NK.place":
                    char = next((l["value"] for l in call["lits"] if l["argi"] == 1 and not l["nested"]), None)
                    names = [l["value"] for l in call["lits"] if l["argi"] == 2 and l["nested"] == ("[",)]
                    if char:
                        for p in names:
                            poses.add(f"{char}-{p}")
                            placed_files.append((f"{char}-{p}", doc.path.parent / "assets" / "chars" / f"{char}-{p}.png"))
                elif cal == "NK.pose":
                    pose_switches.update(l["value"] for l in call["lits"] if l["argi"] == 2 and not l["nested"])
                elif cal == "NK.bottle":
                    bottle_calls += 1
                    fl = next((l["value"] for l in call["lits"] if l["argi"] == 1 and not l["nested"]), None)
                    if fl:
                        flavors.add(fl)
                    else:
                        flavors.add("(dynamic)")
    for m in re.finditer(r"(?<![\w-])(noki|grandma|grandpa)-([a-z]+(?:-[a-z]+)*)\.png", corpus_text):
        poses.add(f"{m.group(1)}-{m.group(2)}")
    # pose images built from a template path (`noki-${p}.png`): count literal pose names used with it
    dyn_chars = set(re.findall(r"(?<![\w-])(noki|grandma|grandpa)-" + PH + r"\.png", corpus_text))
    if dyn_chars or re.search(PH + "-" + PH + r"\.png", corpus_text):
        known = _known_pose_names()
        for v in set(corpus):
            v = v.strip()
            if v in known:
                for ch in (dyn_chars or {"noki"}):
                    poses.add(f"{ch}-{v}")
    if re.search(r"blowing-bubble", corpus_text):
        poses.add("noki-blowing-bubble")
    placed_names = {p.split("-", 1)[1] for p in poses}
    for s in sorted(pose_switches - placed_names):
        report.warn("pose_not_placed", f"NK.pose switches to '{s}', which no NK.place call placed")
    facts["poses"] = sorted(poses)
    facts["characters"] = sorted({p.split("-", 1)[0] for p in poses})
    for name, f in placed_files:
        if not f.is_file():
            report.warn("pose_image_missing", f"pose image for '{name}' not found at {os.path.relpath(f, project)}")

    pose_names = {p.split("-", 1)[1] for p in poses}
    sleep_text = SLEEP_RE.search(all_text)
    if "blowing-bubble" in pose_names and not ("asleep" in pose_names or sleep_text):
        report.error("blowing_bubble_pose", "the eyes-closed 'blowing-bubble' pose is used but nothing in the video is about sleeping "
                     "(no 'asleep' pose, no sleep wording); the kit forbids it as a filler pose")
    elif "blowing-bubble" in pose_names:
        report.warn("blowing_bubble_pose", "the eyes-closed 'blowing-bubble' pose is used; allowed only because the scene is about sleep - confirm it fits the beat")
    if not (pose_names & set(DRY_FACES)):
        report.warn("no_dry_mouth_face", "no dry-mouth / parched / tired face is used (house style for the dry-mouth beat)")
    if not re.search(r"desert|sahara|cactus|tumbleweed|#weed|sand|#sand|dust|cracked|#cracks|heat[ -]?shimmer", corpus_text, re.I):
        report.warn("no_dry_imagery", "no desert imagery found for the dry-mouth beat (sand, dust puffs, cactus, tumbleweed, cracks): a tongue alone doesn't read as dry mouth")
    if not poses:
        report.warn("no_character", "no Noki / Grandma / Grandpa pose image found")

    # ---- old traced rig
    if any(n.id == "pSvg" for d in docs for n in d.root.walk()) or re.search(r"(?<![\w-])#?pSvg(?![\w-])", corpus_text):
        report.error("old_rig", "the old traced penguin rig (svg#pSvg) is used; new work must use the Noki kit poses")
    if re.search(r"Nokkomo 8s Ad|old-penguin-8s-ad|ai[ _-]gens[\\/]", corpus_text, re.I):
        report.error("old_rig", "the project references 'videos/ai-experiments/old-penguin-8s-ad' (the old character design)")

    # ---- bottle
    for m in re.finditer(r"bottle-([a-z]+)\.png", corpus_text):
        flavors.add(m.group(1))
    dynamic_bottle = bool(re.search(r"bottle-" + PH + r"\.png", corpus_text))
    # flavor passed to NK.bottle through a variable/loop, or a templated bottle path: resolve flavors from literals
    if dynamic_bottle or "(dynamic)" in flavors:
        for f in FLAVORS:
            if re.search(rf"(?<![\w-]){f}(?![\w-])", corpus_text):
                flavors.add(f)
    if flavors - {"(dynamic)"}:
        flavors.discard("(dynamic)")
    if "(dynamic)" in flavors:
        report.warn("bottle_unverified", "NK.bottle gets its flavor from a variable and no flavor name was found in the code; "
                    "the bottle image could not be checked against the kit")
    facts["bottle_flavors"] = sorted(flavors)
    if not (bottle_calls or flavors or dynamic_bottle):
        report.error("no_bottle", "no Nokkomo bottle (NK.bottle or a bottle-*.png kit image) is used")
    for fl in sorted(flavors):
        if fl == "(dynamic)":
            continue
        if fl not in FLAVORS:
            report.error("bottle_flavor", f"unknown bottle flavor '{fl}' (flavors: {', '.join(FLAVORS)})")
            continue
        f = _find_asset(project, docs, f"bottle-{fl}.png", corpus_text)
        if f is None:
            report.error("bottle_missing", f"bottle image bottle-{fl}.png is referenced but not found in the project")
            continue
        kit = KIT_DIR / f"bottle-{fl}.png"
        if kit.is_file() and _md5(f) != _md5(kit):
            report.error("bottle_modified", f"{os.path.relpath(f, project)} is not the kit's bottle-{fl}.png (bottles must be pasted from the kit, never redrawn)")
    for d in docs:
        for n in d.root.walk():
            if n.tag == "svg" and re.search(r"bottle", n.id + " " + " ".join(n.classes), re.I) and not any(c.tag in ("image", "img") for c in n.walk()):
                report.warn("bottle_drawn", f"{n.label()} looks like a drawn bottle; use the kit's bottle PNG")

    # ---- logo + handle (skipped for ideas with "end_tag": false, the low-key "less obviously an ad" style)
    facts["end_tag"] = end_tag
    if not end_tag:
        if "nokkomo-logo.png" in corpus_text or HANDLE in all_text.lower():
            report.warn("end_tag_present", "the idea asks for no logo / handle, but the composition still shows one")
    elif "nokkomo-logo.png" not in corpus_text:
        report.error("no_logo", "no end tag logo (assets/brand/nokkomo-logo.png) is used")
    else:
        f = _find_asset(project, docs, "nokkomo-logo.png", corpus_text)
        if f is None:
            report.error("logo_missing", "nokkomo-logo.png is referenced but the file is not in the project")
        elif BRAND_KIT_LOGO.is_file() and _md5(f) != _md5(BRAND_KIT_LOGO):
            report.warn("logo_differs", f"{os.path.relpath(f, project)} differs from the brand kit's 'nokkomo logo.png'")
    if end_tag and HANDLE not in all_text.lower():
        report.error("no_handle", f"no '{HANDLE}' handle text on screen")
    if end_tag and SITE not in all_text.lower():
        report.warn("no_site", f"'{SITE}' is not on screen")
    for m in re.finditer(r"@[A-Za-z0-9_.]{2,}", all_text):
        if m.group(0).lower().rstrip(".") != HANDLE:
            report.warn("other_handle", f"text tags another account: {m.group(0)}")
    for m in re.finditer(r"(?<![\w.@-])([\w-]+\.(?:com|net|org|co|io|app|ly|shop|store|tv|me))(?![\w.])", all_text, re.I):
        if m.group(1).lower() != SITE:
            report.warn("other_site", f"text mentions another site: {m.group(1)}")

    # ---- banned words
    hits = scan_banned(items)
    for h in hits:
        msg = f"\"{h['term']}\" ({h['category']}: {h['why']}) in {h['source']} at {h['where']}: \"{h['text']}\""
        if h["severity"] == "error":
            report.error("banned_word", msg, term=h["term"], text=h["text"], where=h["where"])
        else:
            report.warn("flagged_word", msg, term=h["term"], text=h["text"], where=h["where"])

    # ---- bottom fifth (static positions only)
    for doc in docs:
        body = find_first(doc.root, "body") or doc.root
        reported: set[int] = set()
        for n in walk_visible(body):
            if any(id(a) in reported for a in _ancestors(n)):
                continue
            if n.tag == "text":
                svg = next((a for a in _ancestors(n) if a.tag == "svg"), None)
                y = _num(n.attrs.get("y"))
                if svg is not None and y is not None and re.sub(r"[\s,]+", " ", svg.attrs.get("viewbox", "")).strip() == f"0 0 {FRAME_W} {FRAME_H}" \
                        and (static_top(doc, svg) or 0) == 0 and y > BOTTOM_FIFTH_Y and full_text(n):
                    report.warn("bottom_fifth", f"SVG text \"{_excerpt(full_text(n), 50)}\" at y={y:g} is in the bottom fifth (y > {BOTTOM_FIFTH_Y})", where=f"{doc.rel} line {n.line}")
                continue
            top = static_top(doc, n)
            txt = full_text(n) if (top is not None or "bottom" in computed_style(doc, n)) else ""
            if not txt:
                continue
            if top is not None and top > BOTTOM_FIFTH_Y:
                reported.add(id(n))
                report.warn("bottom_fifth", f"{n.label()} with text \"{_excerpt(txt, 50)}\" sits at top={top:g}px, inside the bottom fifth (y > {BOTTOM_FIFTH_Y})", where=f"{doc.rel} line {n.line}")
            elif top is None:
                _, bottom, pos = _own_top(doc, n)
                if bottom is not None and pos in ("absolute", "fixed") and FRAME_H - bottom > BOTTOM_FIFTH_Y:
                    reported.add(id(n))
                    report.warn("bottom_fifth", f"{n.label()} with text \"{_excerpt(txt, 50)}\" is anchored bottom:{bottom:g}px, inside the bottom fifth", where=f"{doc.rel} line {n.line}")
        for sc in doc.scripts:
            for call in sc["an"]["calls"].values():
                if call["callee"] not in ("NK.el", "el"):
                    continue
                tops = [css_px(l["value"]) for l in call["lits"] if l["argi"] == 3 and l["role"] == "value" and (l["key"] or "") == "top" and PH not in l["value"]]
                texts = [l["value"] for l in call["lits"] if l["argi"] == 4 and l["kind"] == "str" and not _MARKUP_RE.search(l["value"])]
                if tops and tops[0] is not None and tops[0] > BOTTOM_FIFTH_Y and texts and texts[0].strip():
                    line = sc["line"] + sc["src"].count("\n", 0, call["pos"])
                    report.warn("bottom_fifth", f"NK.el text \"{_excerpt(texts[0], 50)}\" placed at top={tops[0]:g}px (bottom fifth)", where=f"{sc['origin']} line {line}")

    # ---- the mint must be plain white
    for doc in docs:
        for r in doc.rules:
            if r.pseudo or not re.search(r"(?<![\w-])[#.]mint(?![\w-])", r.selector):
                continue
            for prop in ("background", "background-color", "background-image"):
                for rgb in _colors(r.decls.get(prop, "")):
                    if max(rgb) - min(rgb) > 30 or min(rgb) < 170:
                        report.warn("mint_not_white", f"mint style {r.selector} {{{prop}: {_excerpt(r.decls[prop], 60)}}} has a non-white colour; the mint is plain white on every flavor")
                        break

    # ---- determinism (renders must be reproducible)
    for doc in docs:
        for sc in doc.scripts:
            toks = sc["an"]["toks"]
            for i in range(len(toks) - 2):
                a, b, c = toks[i].value, toks[i + 1].value, toks[i + 2].value
                if (a, b, c) in (("Math", ".", "random"), ("Date", ".", "now")) or (a == "new" and b == "Date"):
                    report.warn("nondeterministic", f"{a}{b}{c if b == '.' else ''} in {sc['origin']}: renders may not be reproducible")
                    break

    facts["text_items"] = len(items)
    facts["visible_text"] = sorted({it["text"] for it in items if it["source"] != "script-string"})[:200]
    facts["sleep_wording"] = bool(sleep_text)
    facts["handle_on_screen"] = HANDLE in all_text.lower()
    return facts


def _known_pose_names() -> set[str]:
    names = {"front", "wave", "laugh", "surprised", "side", "back", "three-quarter", "blowing-bubble", "neutral",
             "skeptical", "asleep"} | set(DRY_FACES)
    try:
        for f in (KIT_DIR / "poses").glob("*.png"):
            m = re.match(r"(noki|grandma|grandpa)-(.+)\.png$", f.name)
            if m:
                names.add(m.group(2))
    except OSError:
        pass
    return names


def _ancestors(n: Node):
    a = n.parent
    while a is not None:
        yield a
        a = a.parent


def _md5(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _find_asset(project: Path, docs: list[Doc], name: str, corpus_text: str) -> Path | None:
    """Resolve a referenced asset file name (e.g. bottle-lemon.png) to a file on disk."""
    candidates = []
    for m in re.finditer(r"[^\s\"'`()<>=]*" + re.escape(name), corpus_text):
        ref = m.group(0)
        for d in docs:
            candidates.append(d.path.parent / ref)
        candidates.append(project / ref)
    candidates += [project / "assets" / "brand" / name, project / "assets" / name]
    for c in candidates:
        try:
            if c.is_file():
                return c
        except OSError:
            continue
    return None


# =================================================================== video checks
def _ffmpeg_bin_dirs() -> list[str]:
    dirs = sorted(glob.glob(WINGET_FFMPEG_GLOB), reverse=True)
    return [d for d in dirs if os.path.isfile(os.path.join(d, "ffprobe.exe")) or os.path.isfile(os.path.join(d, "ffprobe"))]


def _find_tool(name: str) -> str | None:
    for d in _ffmpeg_bin_dirs():
        for exe in (name + ".exe", name):
            p = os.path.join(d, exe)
            if os.path.isfile(p):
                return p
    p = shutil.which(name)
    if p and "pinokio" not in p.lower():  # Pinokio's ffmpeg builds crash on this PC
        return p
    return None


def check_video(video: Path, report: Report) -> dict:
    facts: dict = {"path": str(video)}
    if not video.is_file():
        report.error("video_missing", f"render not found: {video}")
        return facts
    size = video.stat().st_size
    facts["size_bytes"] = size
    ffprobe = _find_tool("ffprobe")
    if not ffprobe:
        report.error("ffprobe_missing", "ffprobe not found (install the winget Gyan.FFmpeg package)")
        return facts
    try:
        proc = subprocess.run([ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        info = json.loads(proc.stdout or "{}")
    except (subprocess.SubprocessError, OSError, json.JSONDecodeError) as e:
        report.error("video_unreadable", f"ffprobe could not read {video.name}: {e}")
        return facts
    if proc.returncode != 0 or not info.get("streams"):
        report.error("video_unreadable", f"ffprobe could not read {video.name}: {_excerpt(proc.stderr or 'no streams', 200)}")
        return facts
    vs = [s for s in info["streams"] if s.get("codec_type") == "video" and not (s.get("disposition") or {}).get("attached_pic")]
    aus = [s for s in info["streams"] if s.get("codec_type") == "audio"]
    if not vs:
        report.error("no_video_stream", f"{video.name} has no video stream")
        return facts
    v = vs[0]
    w, h = int(v.get("width") or 0), int(v.get("height") or 0)
    rot = 0
    for sd in v.get("side_data_list") or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"])) % 360
    rot = rot or int(float((v.get("tags") or {}).get("rotate", 0) or 0)) % 360
    if rot in (90, 270):
        w, h = h, w
    fps = _rate(v.get("avg_frame_rate")) or _rate(v.get("r_frame_rate"))
    dur = _num((info.get("format") or {}).get("duration")) or _num(v.get("duration"))
    facts.update({"width": w, "height": h, "fps": round(fps, 3) if fps else None, "duration": round(dur, 3) if dur else None,
                  "video_codec": v.get("codec_name"), "pix_fmt": v.get("pix_fmt"), "audio_streams": len(aus),
                  "audio_codec": aus[0].get("codec_name") if aus else None})
    if (w, h) != (FRAME_W, FRAME_H):
        report.error("video_size", f"render is {w}x{h}, must be {FRAME_W}x{FRAME_H}")
    if not aus:
        report.error("no_audio", "render has no audio stream")
    if dur is None:
        report.error("video_duration", "could not read the render's duration")
    elif not (DUR_MIN - DUR_TOL <= dur <= DUR_MAX + DUR_TOL):
        report.error("video_duration", f"render is {dur:.2f} s; Noki posts run {DUR_MIN:g}-{DUR_MAX:g} s")
    if fps is None:
        report.warn("video_fps", "could not read the frame rate")
    elif abs(fps - 60) > 0.5:
        if abs(fps - 30) <= 0.5:
            report.warn("video_fps", f"render is {fps:g} fps (acceptable, but the house standard is 60 fps)")
        else:
            report.warn("video_fps", f"render is {fps:g} fps; the house standard is 60 fps")
    if size > MAX_BYTES:
        report.warn("video_large", f"render is {size / 1048576:.1f} MB (> 100 MB)")
    if v.get("codec_name") not in ("h264", "hevc"):
        report.warn("video_codec", f"video codec is {v.get('codec_name')}; Instagram expects H.264")
    if v.get("pix_fmt") and v.get("pix_fmt") not in ("yuv420p", "yuvj420p"):
        report.warn("video_pix_fmt", f"pixel format is {v.get('pix_fmt')}; use yuv420p for Instagram")
    if aus and aus[0].get("codec_name") != "aac":
        report.warn("audio_codec", f"audio codec is {aus[0].get('codec_name')}; Instagram expects AAC")
    if aus:
        ffmpeg = _find_tool("ffmpeg")
        if ffmpeg:
            try:
                p = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", str(video), "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
                m = re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB", p.stderr or "")
                if m:
                    mv = float("-inf") if m.group(1) == "-inf" else float(m.group(1))
                    facts["audio_max_volume_db"] = mv if mv != float("-inf") else None
                    if mv < -50:
                        report.warn("audio_silent", f"the audio track looks silent (max volume {m.group(1)} dB)")
            except (subprocess.SubprocessError, OSError):
                pass
    _check_loop(video, report, facts)
    return facts


def _check_loop(video: Path, report: Report, facts: dict) -> None:
    """The Reel must loop seamlessly: its last frame matches its first (SSIM of frame 0 vs the final frame)."""
    ffmpeg = _find_tool("ffmpeg")
    if not ffmpeg:
        report.warn("loop_unchecked", "ffmpeg not found; the first-vs-last frame loop check was skipped")
        return
    graph = ("[0:v]trim=end_frame=1,setpts=PTS-STARTPTS[first];"
             "[1:v]reverse,trim=end_frame=1,setpts=PTS-STARTPTS[last];[first][last]ssim")
    try:
        p = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", str(video), "-sseof", "-0.1", "-i", str(video),
                            "-filter_complex", graph, "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    except (subprocess.SubprocessError, OSError) as e:
        report.warn("loop_unchecked", f"the first-vs-last frame loop check failed to run: {e}")
        return
    m = re.search(r"All:\s*([\d.]+)", p.stderr or "")
    if not m:
        report.warn("loop_unchecked", "could not read the first-vs-last frame SSIM from ffmpeg")
        return
    ssim = float(m.group(1))
    facts["loop_ssim"] = round(ssim, 4)
    msg = (f"the last frame doesn't match the first (SSIM {ssim:.3f}; a seamless loop needs >= {LOOP_SSIM_PASS:g}). "
           "End by returning to the exact frame-0 state: same scene, camera, poses and caption 1 (BRIEF.md, 'Seamless loop')")
    if ssim < LOOP_SSIM_FAIL:
        report.error("loop_mismatch", msg)
    elif ssim < LOOP_SSIM_PASS:
        report.warn("loop_mismatch", msg)


def _rate(s) -> float | None:
    if not s or s in ("0/0",):
        return None
    try:
        if "/" in s:
            a, b = s.split("/", 1)
            return float(a) / float(b) if float(b) else None
        return float(s)
    except ValueError:
        return None


# =================================================================== HyperFrames
def check_hyperframes(project: Path, report: Report, timeout: int) -> dict:
    env = os.environ.copy()
    extra = [str(MINICONDA)] + _ffmpeg_bin_dirs()[:1]
    env["PATH"] = os.pathsep.join(extra + [env.get("PATH", "")])
    node, mjs = MINICONDA / "node.exe", MINICONDA / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs"
    studio_cli = Path(env.get("NOKKOMO_HYPERFRAMES_CLI", ""))
    studio_node = shutil.which("node", path=env["PATH"])
    if studio_cli.is_file() and studio_node:
        # Studio supplies a pinned CLI; invoking Node also works on Windows,
        # where a .cmd launcher cannot run directly without a shell.
        cmd = [studio_node, str(studio_cli)]
    elif node.is_file() and mjs.is_file():
        cmd = [str(node), str(mjs)]
    else:
        exe = shutil.which("hyperframes", path=env["PATH"])
        if not exe:
            report.error("hyperframes_missing", "HyperFrames CLI not found (expected under C:\\pinokio\\bin\\miniconda); use --skip-hyperframes to bypass")
            return {"ran": False}
        cmd = [exe]
    cmd += ["check", str(project), "--json"]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, cwd=str(project), timeout=timeout)
    except subprocess.TimeoutExpired:
        report.error("hyperframes_timeout", f"hyperframes check did not finish within {timeout} s")
        return {"ran": False}
    except OSError as e:
        report.error("hyperframes_failed", f"could not run hyperframes check: {e}")
        return {"ran": False}
    out, err = proc.stdout or "", proc.stderr or ""
    facts: dict = {"ran": True, "exit_code": proc.returncode}
    data = None
    start = out.find("{")
    if start >= 0:
        try:
            data, _ = json.JSONDecoder().raw_decode(out[start:])
        except json.JSONDecodeError:
            data = None
    if isinstance(data, dict):
        sections = {k: v for k, v in data.items() if isinstance(v, dict) and "errorCount" in v}
        n_err = sum(int(v.get("errorCount") or 0) for v in sections.values())
        n_warn = sum(int(v.get("warningCount") or 0) for v in sections.values())
        facts.update({"ok": data.get("ok"), "errors": n_err, "warnings": n_warn,
                      "sections": {k: {"errors": v.get("errorCount", 0), "warnings": v.get("warningCount", 0)} for k, v in sections.items()},
                      "version": (data.get("_meta") or {}).get("version"), "report": (data.get("saved") or {}).get("report")})
        msgs = []
        for k, v in sections.items():
            for f in v.get("findings") or []:
                if f.get("severity") == "error":
                    msgs.append(f"{k}/{f.get('code')}: {_excerpt(str(f.get('message', '')), 160)}")
        facts["error_findings"] = msgs[:20]
        if n_err or data.get("ok") is False:
            report.error("hyperframes_check", f"hyperframes check reports {n_err} error(s), {n_warn} warning(s)" + (": " + "; ".join(msgs[:5]) if msgs else ""))
        return facts
    # fall back to the human output
    text = out + "\n" + err
    pairs = re.findall(r"(\d+) error\(s\), (\d+) warning\(s\)", text) + re.findall(r"(\d+) errors?, (\d+) warnings?", text)
    if pairs:
        n_err = sum(int(a) for a, _ in pairs)
        n_warn = sum(int(b) for _, b in pairs)
        facts.update({"errors": n_err, "warnings": n_warn, "parsed": "text"})
        if n_err or "Check failed" in text or proc.returncode != 0:
            report.error("hyperframes_check", f"hyperframes check reports {n_err} error(s), {n_warn} warning(s) (exit {proc.returncode})")
        return facts
    report.error("hyperframes_failed", f"could not parse hyperframes check output (exit {proc.returncode}): {_excerpt(err or out, 300)}")
    return facts


# =================================================================== main
def summarize(result: dict, project: Path, video: Path) -> str:
    f = result["facts"]
    v = f.get("video") or {}
    c = f.get("composition_facts") or {}
    hf = f.get("hyperframes") or {}
    lines = [f"Nokkomo brand check: {'PASS' if result['pass'] else 'FAIL'}  ({project.name}, {video.name})"]
    if v.get("width"):
        lines.append(f"  video: {v['width']}x{v['height']}, {v.get('fps')} fps, {v.get('duration')} s, "
                     f"audio {'yes' if v.get('audio_streams') else 'NO'}, {v.get('size_bytes', 0) / 1048576:.1f} MB")
    if c:
        caps = c.get("captions") or []
        lines.append(f"  captions: {len(caps)} ({', '.join(str(x['start']) + 's' for x in caps)}) | bottle: {', '.join(c.get('bottle_flavors') or []) or 'none'}"
                     f" | poses: {', '.join(c.get('poses') or []) or 'none'}")
    if hf.get("ran"):
        lines.append(f"  hyperframes check: {hf.get('errors')} error(s), {hf.get('warnings')} warning(s)")
    elif f.get("hyperframes_skipped"):
        lines.append("  hyperframes check: skipped")
    if result["errors"]:
        lines.append(f"ERRORS ({len(result['errors'])}) - hold for a human:")
        lines += [f"  - [{e['code']}] {e['message']}" for e in result["errors"]]
    if result["warnings"]:
        lines.append(f"WARNINGS ({len(result['warnings'])}):")
        lines += [f"  - [{w['code']}] {w['message']}" for w in result["warnings"]]
    return "\n".join(lines)


def run(args, report: Report) -> tuple[Path, Path]:
    project = Path(args.project).resolve()
    video = Path(args.video)
    if not video.is_absolute() and not video.exists() and (project / video).exists():
        video = project / video
    video = video.resolve()
    report.facts.update({"checker_version": CHECKER_VERSION, "checked_at": _dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                         "project": str(project), "video_path": str(video)})
    if not project.is_dir():
        report.error("project_missing", f"project folder not found: {project}")
    report.facts["video"] = check_video(video, report)
    if project.is_dir():
        comp = check_composition(project, report, dump_text=args.dump_text, end_tag=not args.no_end_tag)
        report.facts["composition_facts"] = comp
        vd, cd = report.facts["video"].get("duration"), (comp.get("composition") or {}).get("duration")
        if vd and cd and abs(vd - cd) > 0.1:
            report.warn("duration_mismatch", f"render is {vd:g} s but the composition is {cd:g} s; the render may be stale")
        idx = project / "index.html"
        if idx.is_file() and video.is_file() and idx.stat().st_mtime > video.stat().st_mtime + 2:
            report.warn("render_stale", "index.html was modified after the render was made; the render may not match the checked composition")
        if args.skip_hyperframes:
            report.facts["hyperframes_skipped"] = True
        else:
            report.facts["hyperframes"] = check_hyperframes(project, report, args.hyperframes_timeout)
    return project, video


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Nokkomo brand-rule gate for Noki short videos (exit 0 = pass, 1 = hold for a human).")
    ap.add_argument("project", help="HyperFrames project folder (contains index.html)")
    ap.add_argument("--video", required=True, help="rendered MP4 to check")
    ap.add_argument("--json", dest="json_out", help="write the JSON report here ('-' = stdout)")
    ap.add_argument("--no-end-tag", action="store_true", help="the idea has \"end_tag\": false: don't require the logo / @handle end tag")
    ap.add_argument("--skip-hyperframes", action="store_true", help="do not run `hyperframes check`")
    ap.add_argument("--hyperframes-timeout", type=int, default=600, help="seconds to allow `hyperframes check` (default 600)")
    ap.add_argument("--dump-text", action="store_true", help="print every extracted text item to stderr (for tuning)")
    args = ap.parse_args(argv)

    report = Report()
    project, video = Path(args.project), Path(args.video)
    try:
        project, video = run(args, report)
    except Exception as e:  # fail safe: a crash must never let a video through
        report.error("checker_crashed", f"brand checker crashed: {type(e).__name__}: {e}", traceback=traceback.format_exc())
    result = report.to_dict()
    payload = json.dumps(result, indent=2, ensure_ascii=False)
    summary = summarize(result, project, video)
    if args.json_out and args.json_out != "-":
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json_out).write_text(payload + "\n", encoding="utf-8")
        print(summary)
    else:
        print(payload)
        print(summary, file=sys.stderr)
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())


#!/usr/bin/env python3
"""Extract the exam guide's text (stdlib only) into _private/guide_text.txt (git-ignored).

    python3 scripts/extract_guide_text.py "<path to the guide PDF>"

The PDF is read in place (its path lives only in _private/LOCAL_SOURCES.md). The text is
for local scope extraction and the paraphrase check; it is never committed or rendered.
Handles FlateDecode streams, object streams and ToUnicode CMaps; enough for this guide.
"""
import re, sys, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = Path(sys.argv[1]).read_bytes()
objs = {int(m.group(1)): m.group(2) for m in re.finditer(rb"(\d+) 0 obj(.*?)endobj", data, re.S)}

def stream(o):
    m = re.search(rb"stream\r?\n(.*?)\r?\nendstream", o, re.S)
    if not m: return b""
    s = m.group(1)
    if b"FlateDecode" in o:
        try: return zlib.decompress(s)
        except Exception:
            try: return zlib.decompressobj().decompress(s)
            except Exception: return b""
    return s

for n, o in list(objs.items()):
    if b"/ObjStm" in o:
        s = stream(o); first = int(re.search(rb"/First (\d+)", o).group(1))
        hdr = list(map(int, s[:first].split()))
        for i in range(0, len(hdr), 2):
            st = first + hdr[i + 1]; en = first + hdr[i + 3] if i + 3 < len(hdr) else len(s)
            objs.setdefault(hdr[i], s[st:en])

def ref(o, key):
    m = re.search(rb"/" + key + rb"\s+(\d+) 0 R", o); return int(m.group(1)) if m else None

def cmap(n):
    s = stream(objs[n]); mp = {}
    for blk in re.findall(rb"beginbfchar(.*?)endbfchar", s, re.S):
        for a, b in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            mp[int(a, 16)] = bytes.fromhex(b.decode()).decode("utf-16-be", "replace")
    for blk in re.findall(rb"beginbfrange(.*?)endbfrange", s, re.S):
        for a, b, c in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            a, b, base = int(a, 16), int(b, 16), int(c, 16)
            for k in range(a, b + 1): mp[k] = chr(base + k - a)
    return mp

def fonts(page):
    r = ref(page, b"Resources"); res = objs[r] if r else page
    fm = re.search(rb"/Font\s*(<<.*?>>|\d+ 0 R)", res, re.S)
    if not fm: return {}
    fd = fm.group(1)
    if fd.endswith(b"R"): fd = objs[int(fd.split()[0])]
    out = {}
    for name, n in re.findall(rb"/(\w+)\s+(\d+) 0 R", fd):
        f = objs.get(int(n), b""); tu = ref(f, b"ToUnicode")
        out[name] = (cmap(tu) if tu else {}, b"Identity-H" in f)
    return out

def decode(s, font):
    mp, two = font
    codes = [int.from_bytes(s[i:i + 2], "big") for i in range(0, len(s) - 1, 2)] if two else list(s)
    return "".join(mp.get(c, "" if two else chr(c)) for c in codes)

def pstr(tok):
    if tok.startswith(b"<"): return bytes.fromhex(re.sub(rb"\s", b"", tok[1:-1]).decode())
    t, out, i = tok[1:-1], bytearray(), 0
    while i < len(t):
        c = t[i]
        if c == 92:
            i += 1; e = t[i:i + 1]
            if e in b"01234567":
                j = i
                while j < len(t) and j < i + 3 and t[j:j + 1] in b"01234567": j += 1
                out.append(int(t[i:j], 8) & 255); i = j; continue
            out += {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f"}.get(e, e)
        else: out.append(c)
        i += 1
    return bytes(out)

def kids(n):
    o = objs[n]
    if re.search(rb"/Type\s*/Page\b", o): return [n]
    m = re.search(rb"/Kids\s*\[(.*?)\]", o, re.S)
    return [p for k in re.findall(rb"(\d+) 0 R", m.group(1)) for p in kids(int(k))]

root = [n for n, o in objs.items() if re.search(rb"/Type\s*/Pages", o) and b"/Parent" not in o][0]
tokre = re.compile(rb"\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>|\[|\]|/\w+|-?[\d.]+|[A-Za-z'\"*]+")
pages = []
for pi, pn in enumerate(kids(root), 1):
    page = objs[pn]; fs = fonts(page)
    cs = re.search(rb"/Contents\s*(\[.*?\]|\d+ 0 R)", page, re.S).group(1)
    content = b"".join(stream(objs[int(k)]) for k in re.findall(rb"(\d+) 0 R", cs))
    out, font, stack, arr, lasty = [], ({}, False), [], None, [None]
    for t in tokre.findall(content):
        if t == b"[": arr = []; continue
        if t == b"]": stack.append(arr); arr = None; continue
        if arr is not None:
            if t[:1] in b"(<": arr.append(pstr(t))
            else:
                try:
                    if float(t) < -200: arr.append(b" ")
                except ValueError: pass
            continue
        if t == b"Tf":
            if len(stack) >= 2 and isinstance(stack[-2], bytes): font = fs.get(stack[-2][1:], ({}, False))
        elif t in (b"Tj", b"'", b'"'):
            if stack and isinstance(stack[-1], bytes): out.append(decode(stack[-1], font))
        elif t == b"TJ":
            if stack and isinstance(stack[-1], list): out.append("".join(" " if x == b" " else decode(x, font) for x in stack[-1]))
        elif t in (b"Td", b"TD"):
            try: ty = float(stack[-1])
            except Exception: ty = 1
            if abs(ty) > 0.5: out.append("\n")
        elif t == b"Tm":
            try: y = float(stack[-1])
            except Exception: y = None
            if y != lasty[0]: out.append("\n"); lasty[0] = y
        elif t == b"T*": out.append("\n")
        if t[:1] in b"(<": stack.append(pstr(t))
        elif t[:1] == b"/" or re.fullmatch(rb"-?[\d.]+", t): stack.append(t)
        else: stack = []
    pages.append(f"===== PAGE {pi} =====\n" + re.sub(r"\n\s*\n+", "\n", "".join(out)))
dest = ROOT / "_private/guide_text.txt"
dest.write_text("\n".join(pages), encoding="utf-8")
print(f"{len(pages)} pages -> {dest.relative_to(ROOT)}")

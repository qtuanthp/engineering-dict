import json, re, sys, glob, os, collections
D = sys.argv[1]; OUT = sys.argv[2]
TOP = {
 "el": "electrical-engineering electricity electrical electromagnetism energy power-engineering",
 "ee": "electronics signal-processing telecommunications radio telephony circuits",
 "sc": "semiconductors semiconductor",
 "it": "computing programming software computer computer-hardware networking databases cryptography computing-theory graphical-user-interface computer-graphics internet operating-systems",
 "ai": "artificial-intelligence machine-learning",
 "rb": "robotics cybernetics control-theory automation",
 "me": "mechanical-engineering mechanical mechanics manufacturing tools metallurgy machining",
 "au": "automotive vehicles motor-racing",
 "ae": "aerospace aeronautics aviation rocketry astronautics spaceflight",
 "mi": "military war weaponry firearms navy naval artillery",
 "cv": "construction architecture civil-engineering building masonry",
 "md": "medicine anatomy pathology pharmacology surgery immunology physiology neurology cardiology oncology dentistry ophthalmology dermatology psychiatry virology medical",
 "ec": "economics finance accounting banking commerce insurance marketing management",
}
T2D = {t: d for d, ts in TOP.items() for t in ts.split()}
KW = [("sc", re.compile(r"\bsemiconduct|\btransistor|\bwafer\b|\bdoping\b|\bp-n junction", re.I)),
      ("ai", re.compile(r"machine learning|neural network|artificial intelligence|deep learning", re.I)),
      ("rb", re.compile(r"\brobot|\bservomechanism|\bactuator\b|control system", re.I))]
def doms_of(topics, gloss):
    d = {T2D[t] for t in topics if t in T2D}
    for c, rx in KW:
        if rx.search(gloss): d.add(c)
    return d
ORDER = list(TOP)
srt = lambda s: sorted(s, key=ORDER.index)
cut = lambda s, n=320: s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + "…"

entries = []; by_head = collections.defaultdict(list)
for line in open(f"{D}/en_filtered.jsonl"):
    e = json.loads(line)
    senses = []; alld = set()
    for s in e["s"]:
        d = doms_of(s["t"], s["g"]); alld |= d
        senses.append({"g": cut(s["g"]), "d": srt(d), "x": cut(s["x"][0], 200) if s["x"] else None})
    vi = list(dict.fromkeys(t["w"].strip() for t in e["vi"] if t["w"].strip()))
    if not vi and not alld: continue
    if not vi:  # keep domain senses plus first sense
        senses = [s for k, s in enumerate(senses) if s["d"] or k == 0]
    keep = [k for k, x in enumerate(senses) if x["d"]][:5]
    gen = [k for k, x in enumerate(senses) if not x["d"]][:max(2, 6 - len(keep))]
    senses = [senses[k] for k in sorted(keep + gen)]
    rec = {"w": e["w"], "p": e["p"], "ipa": e["ipa"], "d": srt(alld), "vi": vi[:10], "s": senses}
    by_head[e["w"].lower()].append(len(entries)); entries.append(rec)
print("en", len(entries), file=sys.stderr)

# Vietnamese -> English (Wiktionary)
vi_entries = []; added_rev = 0
for line in open(f"{D}/vi.jsonl"):
    e = json.loads(line)
    if e.get("pos") in ("character", "symbol"): continue
    gl = []
    for s in e.get("senses", []):
        g = (s.get("glosses") or [""])[-1]
        if g and "form-of" not in s.get("tags", []): gl.append(g)
    if not gl: continue
    ipa = next((p["ipa"] for p in e.get("sounds", []) if "ipa" in p and "Hà-Nội" in p.get("tags", [])), None) or \
          next((p["ipa"] for p in e.get("sounds", []) if "ipa" in p), None)
    vi_entries.append({"w": e["word"], "l": "vi", "p": e.get("pos"), "ipa": ipa, "s": [{"g": cut(g)} for g in gl[:5]]})
    # reverse: short glosses become Vietnamese equivalents of English headwords
    for g in gl[:4]:
        for part in re.split(r"[;,] ", re.sub(r"\(.*?\)", "", g)):
            part = part.strip().lower()
            if part.startswith("to "): part = part[3:]
            if 0 < len(part.split()) <= 3 and part in by_head:
                for i in by_head[part][:2]:
                    if e["word"] not in entries[i]["vi"] and len(entries[i]["vi"]) < 14:
                        entries[i]["vi"].append(e["word"]); added_rev += 1
print("vi", len(vi_entries), "reverse links", added_rev, file=sys.stderr)

# Wikidata technical terms
WD = {"electronic": "ee", "semiconductor_dev": "sc", "hardware": "it", "software": "it", "machine": "me", "tool": "me",
      "aircraft": "ae", "spacecraft": "ae", "weapon": "mi", "vehicle": "au", "building": "cv", "disease": "md", "electric_machine": "el"}
wd_new = wd_merge = 0
for name, dom in WD.items():
    p = f"{D}/wd/{name}.json"
    if not os.path.exists(p): continue
    try: rows = json.load(open(p))["results"]["bindings"]
    except Exception: continue
    for r in rows:
        en = r["en"]["value"].strip(); vi = r["vi"]["value"].strip()
        den = r.get("den", {}).get("value", ""); dvi = r.get("dvi", {}).get("value", "")
        if vi.lower() == en.lower() or re.search(r"\d", en) or len(en.split()) > 5: continue
        if en[0].isupper() and not en.isupper(): continue   # proper names / product models
        if re.search(r"\b(model|series|family|class|aircraft by|developed by|manufactured by)\b", den, re.I) and dom in ("ae", "au", "me", "mi"): continue
        d = dom
        if dom == "au" and re.search(r"aircraft|airplane|helicopter|glider|airship|rocket|spacecraft", den, re.I): d = "ae"
        if dom == "au" and re.search(r"ship|boat|vessel|submarine", den, re.I): d = "mi" if re.search(r"military|naval|war", den, re.I) else None
        if d is None: continue
        hs = by_head.get(en.lower())
        if hs:
            e = entries[hs[0]]
            if vi not in e["vi"]: e["vi"].insert(0, vi)
            if d not in e["d"]: e["d"] = srt(set(e["d"]) | {d})
            wd_merge += 1
        else:
            rec = {"w": en, "p": "term", "ipa": None, "d": [d], "vi": [vi], "s": [{"g": cut(den), "d": [d], "x": None}] if den else [], "dvi": dvi or None}
            by_head[en.lower()].append(len(entries)); entries.append(rec); wd_new += 1
print("wikidata new", wd_new, "merged", wd_merge, file=sys.stderr)

def trim(r):
    if r.get("l") == "vi": return r
    if r["vi"]:
        seen = set(); vv = []
        for v in r["vi"]:
            if v.lower() not in seen: seen.add(v.lower()); vv.append(v)
        r["vi"] = vv
        for k, x in enumerate(r["s"]):
            x["g"] = cut(x["g"], 240)
            x["x"] = cut(x["x"], 140) if x.get("x") and k < 2 else None
    else:
        ds = [x for x in r["s"] if x["d"]] or r["s"][:1]
        r["s"] = [{"g": cut(x["g"], 220), "d": x["d"]} for x in ds[:3]]
    return r
entries = [trim(r) for r in entries]
core = [r for r in entries if r["vi"]] + vi_entries
terms = [r for r in entries if not r["vi"]]
def clean(r):
    r = {k: v for k, v in r.items() if v not in (None, [], "")}
    if "s" in r: r["s"] = [{k: v for k, v in s.items() if v not in (None, [], "")} for s in r["s"]]
    return r
for name, rows in (("dict.json", core), ("terms.json", terms)):
    fp = os.path.join(OUT, name)
    with open(fp, "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(clean(r), ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]\n")
    print(name, len(rows), "MB", round(os.path.getsize(fp)/1e6, 1), file=sys.stderr)
cnt = collections.Counter(d for r in entries for d in r.get("d", []))
print(dict(cnt), file=sys.stderr)

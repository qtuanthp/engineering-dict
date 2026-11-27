import sys, json, collections
out = open(sys.argv[1], "w")
topic_count = collections.Counter()
n = kept = 0
for line in sys.stdin:
    n += 1
    try: e = json.loads(line)
    except Exception: continue
    vi = [t for t in e.get("translations", []) if t.get("code") == "vi" and t.get("word")]
    for s in e.get("senses", []):
        for t in s.get("translations", []) or []:
            if t.get("code") == "vi" and t.get("word"): vi.append(t)
    senses = []
    has_topic = False
    for s in e.get("senses", []):
        g = (s.get("glosses") or [""])[-1]
        if not g: continue
        tp = sorted(set(s.get("topics", []) or []))
        for t in tp: topic_count[t] += 1
        if tp: has_topic = True
        ex = [x.get("text") for x in (s.get("examples") or []) if x.get("text")][:1]
        senses.append({"g": g, "t": tp, "x": ex})
    if not vi and not has_topic: continue
    ipa = next((p["ipa"] for p in e.get("sounds", []) if "ipa" in p), None)
    rec = {"w": e.get("word"), "p": e.get("pos"), "ipa": ipa, "s": senses[:8],
           "vi": [{"w": t["word"], "sense": t.get("sense", "")} for t in vi][:12]}
    out.write(json.dumps(rec, ensure_ascii=False) + "\n"); kept += 1
    if n % 200000 == 0: print(n, kept, file=sys.stderr, flush=True)
json.dump(topic_count.most_common(), open(sys.argv[1] + ".topics.json", "w"))
print("done", n, kept, file=sys.stderr)

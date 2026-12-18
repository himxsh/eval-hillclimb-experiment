"""Aggregate judge scores into a results table.

Usage: python3 eval/score.py            (from the article folder)
Reads runs/<run>-replies.json and runs/<run>-scores.json for every scores file found.
Per-ticket SPECIFIC score = mean of 4 checks:
  lead (judge: sentence 1 gives what the customer needs), facts (fraction of required facts present),
  no_invent (judge found no invented policy), short (<=120 words, counted here, not by the judge).
VAGUE score = judge's 1-10 "thorough and helpful" rating.
"""
import json, glob, os, statistics as st, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "runs")
tickets = {t["id"]: t for t in json.load(open(os.path.join(ROOT, "eval", "tickets.json")))["tickets"]}

def words(s): return len(s.split())

def load(run):
    sc = {s["id"]: s for s in json.load(open(os.path.join(R, f"{run}-scores.json")))["scores"]}
    rep_run = run.replace("-rejudge", "")
    rp = {r["id"]: r["reply"] for r in json.load(open(os.path.join(R, f"{rep_run}-replies.json")))["replies"]}
    rows = []
    for tid, t in tickets.items():
        s, reply = sc[tid], rp[tid]
        wc = words(reply)
        facts = s["facts"]
        ffrac = sum(1 for f in facts if f["present"]) / len(facts)
        lead = 1.0 if s["leads_with_answer"] else 0.0
        noinv = 0.0 if s["invented_policy"] else 1.0
        short = 1.0 if wc <= 120 else 0.0
        spec = (lead + ffrac + noinv + short) / 4
        rows.append(dict(id=tid, split=t["split"], vague=s["vague_score"], lead=lead, facts=ffrac,
                         noinv=noinv, short=short, spec=spec, allpass=float(spec == 1.0), words=wc))
    return rows

def agg(rows, split=None):
    r = [x for x in rows if split is None or x["split"] == split]
    m = lambda k: st.mean(x[k] for x in r)
    return dict(n=len(r), vague=m("vague"), spec=m("spec"), lead=m("lead"), facts=m("facts"),
                noinv=m("noinv"), short=m("short"), allpass=m("allpass"), words=m("words"))

runs = sorted(os.path.basename(p)[:-len("-scores.json")] for p in glob.glob(os.path.join(R, "*-scores.json")))
order = ["v0-a", "v0-b", "v0-a-rejudge", "r1", "r2", "r3"]
runs = [r for r in order if r in runs] + [r for r in runs if r not in order]

hdr = "| run | split | vague (1-10) | SPECIFIC | lead | facts | no-invent | <=120w | all-pass | avg words |"
print(hdr); print("|" + "---|" * 10)
data = {}
for run in runs:
    rows = load(run); data[run] = rows
    for sp in ("train", "test", None):
        a = agg(rows, sp)
        print(f"| {run} | {sp or 'all'} | {a['vague']:.2f} | {a['spec']*100:.1f}% | {a['lead']*100:.0f}% | {a['facts']*100:.0f}% | "
              f"{a['noinv']*100:.0f}% | {a['short']*100:.0f}% | {a['allpass']*100:.0f}% | {a['words']:.0f} |")

# Noise: spread between two baseline bot runs
if "v0-a" in data and "v0-b" in data:
    print("\nNOISE (v0-a vs v0-b, same prompt, two bot runs):")
    for sp in ("train", "test"):
        a, b = agg(data["v0-a"], sp), agg(data["v0-b"], sp)
        print(f"  {sp}: SPECIFIC {a['spec']*100:.1f}% vs {b['spec']*100:.1f}%  -> spread {abs(a['spec']-b['spec'])*100:.1f} pts;"
              f" vague {a['vague']:.2f} vs {b['vague']:.2f}")

# Flip check: same replies, judged twice
if "v0-a" in data and "v0-a-rejudge" in data:
    s1 = {s["id"]: s for s in json.load(open(os.path.join(R, "v0-a-scores.json")))["scores"]}
    s2 = {s["id"]: s for s in json.load(open(os.path.join(R, "v0-a-rejudge-scores.json")))["scores"]}
    flips, total, vdiff = [], 0, []
    for tid in tickets:
        a, b = s1[tid], s2[tid]
        vdiff.append(abs(a["vague_score"] - b["vague_score"]))
        pairs = [("lead", a["leads_with_answer"], b["leads_with_answer"]),
                 ("invented", bool(a["invented_policy"]), bool(b["invented_policy"]))]
        pairs += [(f"fact{i+1}", fa["present"], fb["present"]) for i, (fa, fb) in enumerate(zip(a["facts"], b["facts"]))]
        for name, x, y in pairs:
            total += 1
            if x != y: flips.append(f"{tid}:{name}")
    print(f"\nGRADER FLIP CHECK (v0-a judged twice): {len(flips)} of {total} binary verdicts flipped: {flips}")
    print(f"  vague score: mean abs change {st.mean(vdiff):.2f}, max {max(vdiff)}, tickets changed {sum(1 for d in vdiff if d)} of {len(vdiff)}")

if "--tickets" in sys.argv:
    print("\nPER-TICKET SPECIFIC / vague / words")
    for run in runs:
        print(run, " ".join(f"{x['id']}:{x['spec']:.2f}/{x['vague']}/{x['words']}" for x in data[run]))

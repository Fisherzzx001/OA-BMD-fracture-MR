#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 read-only baseline probe: zone ownership, word/multiset counts, generators."""
import re, os, glob, subprocess
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
text = open(SRC, encoding="utf-8").read()
lines = text.split("\n")

def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def wordlike(s):
    return len(re.findall(r"[A-Za-z][A-Za-z0-9'\-]*", s))

# zone boundaries (same as 465/469)
ai = text.find("**Objective.**")
ci = text.find("**Conclusions.**", ai)
tail = text[ci:]; em = re.search(r"\n---", tail)
ae = ci + (em.start() if em else len(tail))
leg = text.find("## Figure legends")
body = "\n".join(l for l in text[ae:leg].splitlines() if not l.strip().startswith("|"))
abstract_zone = text[ai:ae]
print("=== ZONES (char offsets) ===")
print(f"ai={ai} ci={ci} ae={ae} leg={leg}")
print(f"abstract zone words={wordlike(abstract_zone)}")
print(f"body zone words={wordlike(body)}")
print(f"multiset n={sum(stats_nums(text).values())}")
print(f"SRC count('9/10')={text.count('9/10')}")

# line -> zone ownership
def line_zone(n):
    start = sum(len(x)+1 for x in lines[:n-1])
    end = start + len(lines[n-1])
    if ai <= start and end <= ae: return "ABSTRACT_ZONE"
    if ae < start < leg:
        if lines[n-1].strip().startswith("|"): return "BODY_TABLE(not counted)"
        return "BODY_ZONE"
    if start >= leg: return "AFTER_LEGEND"
    return "PRE_ABSTRACT"

targets = [27,55,69,75,101,119,129,135,239,308,410,412,506,591,592,596,597]
print("\n=== TARGET LINE OWNERSHIP ===")
for n in targets:
    print(f"L{n}: {line_zone(n)} | {lines[n-1][:70]}")

print("\n=== CANON references in gates ===")
for f in sorted(glob.glob(os.path.join(ROOT,"code","*.py"))):
    t = open(f,encoding="utf-8",errors="replace").read()
    if "r19_canon" in t or "canon_r19" in t:
        print(f"  {os.path.basename(f)}: r19_canon imported/called")

print("\n=== cover / README / preprint generators ===")
for pat in ["cover","Cover","README","preprint","Preprint","build_submission","build_maintext"]:
    hits=[]
    for f in glob.glob(os.path.join(ROOT,"code","*.py"))+glob.glob(os.path.join(ROOT,"*.py")):
        t=open(f,encoding="utf-8",errors="replace").read()
        if pat.lower() in t.lower(): hits.append(os.path.basename(f))
    print(f"  {pat}: {sorted(set(hits))}")

print("\n=== HEAD baseline ===")
print(subprocess.check_output(["git","rev-parse","--short","HEAD"],cwd=ROOT).decode().strip())
print(subprocess.check_output(["git","status","--short"],cwd=ROOT).decode().strip() or "(clean)")

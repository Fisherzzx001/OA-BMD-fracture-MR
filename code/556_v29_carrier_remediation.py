#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R35/v2.9 atomic carrier remediation (digit-neutral).

Writes the v2.9 archive statement to every reader-facing carrier:
  * docs/08 + Manuscript_Ready/01_Manuscript.md
      "Zenodo v2.8 archive is a historical snapshot; ... pinned to commit 88190e9 ..."
        -> "Zenodo v2.9 archive contains the submitted version; ... pinned to 88190e9 ..."
      This is a one-for-one v2.8 -> v2.9 token swap: numeric multiset stays 4254.
  * Manuscript_Ready/README.md version paragraph
  * SOURCE_VERSION.txt (both locations), regenerated from code/553's template
      so the SHA256 of code/553 itself stays correct.

All writes use mkstemp -> os.close(fd) -> io.open(newline="\\n") -> os.replace.
Run: python code/556_v29_carrier_remediation.py          # dry-run
     python code/556_v29_carrier_remediation.py --apply  # write
"""
import hashlib
import importlib.util
import io
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv
MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"
README = "Manuscript_Ready/README.md"

DA_OLD = ("The Zenodo v2.8 archive is a historical snapshot; the analysis reported here is "
          "pinned to repository commit 88190e9 (with per-file SHA256 in SOURCE_VERSION.txt), "
          "and later commits change wording, verification and packaging only, not any "
          "reported statistic.")
DA_NEW = ("The Zenodo v2.9 archive contains the submitted version; the analysis reported here "
          "is pinned to repository commit 88190e9 (with per-file SHA256 in SOURCE_VERSION.txt), "
          "and no reported statistic changed between the archived versions.")

README_OLD = ("The analysed source version is pinned to repository commit `88190e9`; the Zenodo\n"
              "v2.8 deposit is a historical snapshot of the archive state and is not the\n"
              "version analysed here. `SOURCE_VERSION.txt` records the pinned commit and")
README_NEW = ("The analysed source version is pinned to repository commit `88190e9`; the Zenodo\n"
              "v2.9 deposit contains the submitted version, while v2.8 is a historical snapshot.\n"
              "`SOURCE_VERSION.txt` records the pinned commit and")


def atomic(path, text):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".v29_")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    os.replace(tmp, path)


def main():
    cache = {}
    bad = []

    def load(rel):
        if rel not in cache:
            p = os.path.join(ROOT, rel)
            cache[rel] = io.open(p, encoding="utf-8", newline="").read().replace("\r\n", "\n")
        return cache[rel]

    def edit(rel, old, new, want=1):
        t = load(rel)
        c = t.count(old)
        if c != want:
            bad.append((rel, old[:60], c, want))
            return
        cache[rel] = t.replace(old, new)

    for rel in (MD, MIR):
        edit(rel, DA_OLD, DA_NEW)
    edit(README, README_OLD, README_NEW)

    # SOURCE_VERSION from the (already v2.9-updated) generator template
    spec = importlib.util.spec_from_file_location(
        "r34carrier", os.path.join(ROOT, "code", "553_r34_carrier_remediation.py"))
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    sv = gen.source_version_text()
    if "v2.9" not in sv or "Analysis version commit: 88190e9" not in sv:
        bad.append(("SOURCE_VERSION", "v2.9/commit pin", 0, 1))
    for rel in ("submission_package/SOURCE_VERSION.txt", "Manuscript_Ready/SOURCE_VERSION.txt"):
        cache[rel] = sv

    if bad:
        for rel, label, c, want in bad:
            print("MISMATCH %s count=%d want=%d :: %s" % (rel, c, want, label))
        raise SystemExit(1)

    if not APPLY:
        print("DRY-RUN OK: %d carrier files" % len(cache))
        print("  target md5(SRC):",
              hashlib.md5(cache[MD].encode("utf-8")).hexdigest())
        return
    for rel, text in cache.items():
        atomic(os.path.join(ROOT, rel), text)
    print("APPLIED: wrote %d carrier files" % len(cache))


if __name__ == "__main__":
    main()

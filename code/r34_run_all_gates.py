"""R34 read-only gate aggregator — runs the 34 canonical gates and summarizes.

Parses output text (gate scripts often exit 0 even on FAIL). No file writes.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATES = [
    "148_oac_compliance.py",
    "149b_verify_reported_values.py",
    "173_verify_s9_table.py",
    "182_final_qc.py",
    "310_assert_no_regression.py",
    "331_verify_plink_bed_decode.py",
    "334_data_level_trust_but_verify.py",
    "336_verify_wordcount_docx.py",
    "448_n3n7_verify_carriers.py",
    "450_cross_table_consistency.py",
    "454_n8n11_verify.py",
    "457_p0_2_verify.py",
    "459_m1m4_verify.py",
    "461_d1d3_verify.py",
    "463_x1x6_verify.py",
    "465_p0p1p2_verify.py",
    "467_y1y4_verify.py",
    "469_z1z2_invariant_verify.py",
    "471_w1w6_verify.py",
    "473_round14_verify.py",
    "475_deposit_result_semantic_verify.py",
    "477_round16_verify.py",
    "479_round17_verify.py",
    "485_round18_verify.py",
    "488_r19_verify.py",
    "491_r20_verify.py",
    "496_r22_verify.py",
    "508_r23_verify.py",
    "513_r24_verify.py",
    "516_r25_verify.py",
    "534_r29_zip_verify.py",
    "r29_delivery_consistency_verify.py",
    "r30_delivery_consistency_verify.py",
    "r33_delivery_parity_verify.py",
]


def verdict(text, rc):
    fails = []
    for ln in text.splitlines():
        s = ln.strip()
        if re.match(r"^(FAIL|✗)\b", s) or s.startswith("FAIL "):
            fails.append(s[:180])
        if re.match(r"^\[FAIL\]", s):
            fails.append(s[:180])
    m = re.search(r"RESULT:\s*(\d+)\s*PASS\s*/\s*(\d+)\s*FAIL", text)
    summary = m.group(0) if m else ""
    if "VERDICT: DO NOT SUBMIT" in text or "OVERALL OAC COMPLIANT: NO" in text:
        fails.append("negative overall verdict")
    if rc != 0 and not fails:
        fails.append("exit code %d" % rc)
    return fails, summary


def main():
    bad = []
    for g in GATES:
        p = os.path.join(ROOT, "code", g)
        try:
            r = subprocess.run([sys.executable, p], cwd=ROOT, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=180)
            text = r.stdout + "\n" + r.stderr
            fails, summary = verdict(text, r.returncode)
        except Exception as ex:
            fails, summary = [repr(ex)], ""
        tag = "OK  " if not fails else "FAIL"
        print("%s %-42s %s" % (tag, g, summary))
        if fails:
            bad.append(g)
            for f in fails[:8]:
                print("      " + f)
    print("\nTOTAL %d gates, %d OK, %d FAIL" % (len(GATES), len(GATES) - len(bad), len(bad)))
    if bad:
        print("FAILED: " + ", ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

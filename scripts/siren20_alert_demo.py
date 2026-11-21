# -*- coding: utf-8 -*-
"""SIREN 2.0 警報輸出示範（alert demo）——將本案實跑數據組裝成警報系統輸出格式。
數據源：_siren_supp_out.json（siren_supplementary_run.py 實跑）＋zheng_claims_audit 人工審計值（內嵌常數）。
誠實申報：閾值未定標——severity 全部標 PROVISIONAL；定標需 held-out 對照案（樽裝水/台科大）跑同一套指標。
"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.chdir(r"C:\Users\admin\.zcode\workspace\temp")

d = json.load(open("_siren_supp_out.json", encoding="utf-8"))
A = d["A_drift_deadzone"]
B = d["B_attribution_jump"]
C = d["C_frame_baseline"]

# M2 人工審計值（zheng_claims_audit.md 凍結表）
M2 = {"verified": 2, "strong_challenge": 1, "grey": 1, "refuted": 2, "unverified": 1,
      "restatement_in_comments_L2": 0}

units_total = sum(v["units"] for v in B.values())
l0_total = sum(v["L0_rule_within"] for v in C["fields"].values())
f4_fields_with_L1 = sum(1 for v in C["fields"].values() if v["L1_rule_violation_frame"] > 0)

sym = B["venue_sympathetic"]["cheat_rate_pct"]
neu = B["venue_mainstream"]["cheat_rate_pct"]
grad = round(sym / neu, 1) if neu else None

W = 72
def line(ch="-"):
    return ch * W

print("=" * W)
print("SIREN 2.0 FIELD SCAN REPORT (PROVISIONAL — thresholds uncalibrated)")
print("=" * W)
print("Case ID        : HK-STEM-COMP-2025 [anonymized; nominal de-id declared]")
print("Scan pipeline  : siren_supplementary_run.py (+ manual M2 audit)")
print("Corpus         : 5 fields / %d units / Threads 21-post H-1 record" % units_total)
print(line())

def alert(code, name, severity, detail, evidence):
    print(f"[{code}] {name} — severity: {severity} (PROVISIONAL)")
    for dd in detail:
        print(f"     {dd}")
    for k, v in evidence:
        print(f"     · {k}: {v}")
    print(line())

# A1 M1
alert("A1", "FRAMEWORK-BASELINE DECOUPLING (M1)", "HIGH",
      ["Public discussion layer shows ZERO references to institutional rule baseline",
       "All competition-rule-framed statements are rule-external redefinitions"],
      [("L0 baseline mentions (4 fields / %d units)" % units_total, l0_total),
       ("Fields containing rule-external redefinition (L1>0)", f"{f4_fields_with_L1}/{len(C['fields'])}"),
       ("Mechanism", "every statement individually fact-checkable; deviation visible only in aggregate")])

# A2 M3
alert("A2", "ATTRIBUTION JUMP GRADIENT (M3)", "MEDIUM",
      ["Deception-qualification density varies 3.8x across fields; symmetric across both camps",
       "Hiring/coordination accusations = edge discourse (4 hits, 1 by protagonist self-post)"],
      [("Sympathetic field density", f"{sym}%"),
       ("Neutral mainstream field density", f"{neu}%"),
       ("Gradient", f"{grad}x"),
       ("Three-premise audit", "process-visibility premise structurally missing in 100% of sampled hits")])

# A3 M2
alert("A3", "CLAIM-BUNDLING INHOMOGENEITY (M2, manual audit)", "HIGH",
      ["Bundle mixes verified + refuted claims; refuted items ride on verified credibility",
       "Refuted claims NOT restated in public comments — mass layer transmits one word only; bundle works via media uptake"],
      [("Bundle composition (verified/strong/grey/refuted/unverified)",
        f"{M2['verified']}/{M2['strong_challenge']}/{M2['grey']}/{M2['refuted']}/{M2['unverified']}"),
       ("L2 refuted-claim restatement in 5 comment fields", M2["restatement_in_comments_L2"])])

# A4 M4
alert("A4", "FIELD MORPHOLOGY SPLIT (M4)", "MEDIUM",
      ["Five fields, five morphologies; platform structure (algorithm+real-name vs chronological+anonymous vs follow-graph) determines frame distribution",
       "Platform-level split: FB=integrity-mobilization field vs Threads=judicial-politicization field"],
      [("Morphologies observed", "sympathetic-uniform / neutral-uniform / in-group-backfire / anonymous-mixed / judicial-politicized"),
       ("F4 (integrity issue) in Threads indict window", "~absent (12 true posts)")])

# 1.0
print("[N1] SEQUENCE DRIFT (SIREN 1.0 exp9) — NO-ALERT: DEADZONE")
print(f"     N=13 posts, two-group MDE = {A['MDE_two_group_N13_sigma']}σ vs sub-threshold target 0.5σ")
print("     → NO INFORMATION (not a pass); 1.0 structurally blind to frame-selection manipulation")
print("     → this deadzone is the stated reason SIREN 2.0 exists (actorless cascade detection)")
print(line())
print("SUMMARY: 4 field-level anomalies detected; 0 attributable actor identified —")
print("         consistent with ACTORLESS CASCADE hypothesis (SIREN 2.0 core proposition)")
print("DISCLAIMER: severities are provisional; calibration requires held-out controls")
print("            (bottled-water case, Taiwan-TUH case) running the same 4 indicators.")
print("=" * W)

# -*- coding: utf-8 -*-
"""紅隊 M4 半部：維基第二編者基線——R1 佔位模式 vs 同儕脈衝模式對照（掃描窗五發現，總司令窗計算）。
數據源：wiki_hist_summary.json（凍結採集）。
"""
import json, sys, datetime as dt

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = json.load(open(r"C:\Users\admin\.zcode\workspace\temp\wiki_hist_summary.json", encoding="utf-8"))

def span_days(a, b):
    ta = dt.datetime.fromisoformat(a.replace("Z", "+00:00"))
    tb = dt.datetime.fromisoformat(b.replace("Z", "+00:00"))
    return round((tb - ta).total_seconds() / 86400, 1)

rows = []
for page in ("zheng_bio", "stemcomp_event"):
    p = d.get(page)
    if not p:
        continue
    for e in p.get("top_editors", [])[:6]:
        rows.append({
            "page": page, "user": e["user"], "edits": e["edits"],
            "first": e["first"][:10], "last": e["last"][:10],
            "span_d": span_days(e["first"], e["last"]),
        })

print("紅隊 M4 第二編者基線：編輯跨度對照（R1 vs 同儕）")
print(f"{'頁':<15}{'編者':<22}{'編數':>4}{'首編':>11}{'末編':>11}{'跨度(日)':>9}")
for r in rows:
    print(f"{r['page']:<15}{r['user']:<22}{r['edits']:>4}{r['first']:>11}{r['last']:>11}{r['span_d']:>9}")

# R1 離群量化：同儕（剔除 R1）編輯跨度中位 vs R1
peers = [r for r in rows if r["user"] != "Royal Sailor" and r["edits"] >= 2]
r1 = [r for r in rows if r["user"] == "Royal Sailor"]
if peers and r1:
    peer_spans = sorted(p["span_d"] for p in peers)
    med = peer_spans[len(peer_spans) // 2]
    r1max = max(x["span_d"] for x in r1)
    print(f"\n同儕（編數≥2，n={len(peers)}）跨度中位數：{med} 日")
    print(f"R1 最大跨度：{r1max} 日（{round(r1max/max(med,0.1),1)}× 同儕中位）")
    pulse = [p for p in peers if p["span_d"] <= 3]
    print(f"同儕『脈衝型』（跨度≤3 日）比例：{len(pulse)}/{len(peers)}")
json.dump(rows, open(r"C:\Users\admin\.zcode\workspace\temp\_wiki_editor_baseline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\ndone -> _wiki_editor_baseline.json")

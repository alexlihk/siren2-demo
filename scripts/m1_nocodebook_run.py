# -*- coding: utf-8 -*-
"""M1 無碼表量化（codebook-free frame-baseline deviation）——SIREN 2.0 深研二刷實現。

原理：框架偏離度唔使人工碼表——每個語料單元對「機構規則基線文本簇」vs「規則外攻擊框架簇」
嘅 char-bigram TF-IDF 餘弦相似度差，即係 M1 嘅無監督操作化。
破解 κ=0.31/0.62 硬傷：零編碼員、零碼表、可全量跑（唔止 top 層）。

基線簇＝機構裁定/規則原文；攻擊簇＝指控包原話（zheng_claims_audit 凍結）。
"""
import glob, json, math, os, re, sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.chdir(r"C:\Users\admin\.zcode\workspace\temp")

# ---------- 語料（同 siren supplementary 五場口徑） ----------
FIELDS = {
    "venue_mainstream": "d2_am730_raw.txt",
    "venue_counter": "d2_kwan_raw.txt",
    "venue_sympathetic": "d2_echo_chamber_cj_pulse.md",
    "venue_anon_forum": "d2_lihkg_mixed.md",
    "venue_threads": "_tmp_threads_dump.txt",
}

# ---------- 基線簇（機構規則/裁定原文——一手源直引） ----------
BASELINE_DOCS = [
    "參賽者不需強制提交任何實體製成品或模型",
    "比賽以概念原創性為評審重點",
    "藥物數據庫允許非商業用途",
    "organizer_B接納作品為該學生的原創概念",
    "於2023年10月已向老師提出其作品概念",
    "現場展示輔以一套自行開發的原型程式 並未採用任何所謂的專業系統做展示",
    "系統所用數據為模擬資料 模擬病人",
    "尊重及同意該主辦方的判斷 維持獎項",
    "符合比賽規則 評審裁定 申報機制",
]

# ---------- 攻擊簇（規則外定性原話——指控包） ----------
ATTACK_DOCS = [
    "請槍作弊 學術造假 外包公司代做 唔係佢自己寫",
    "中學生根本冇可能做到 唔係佢做 槍手代工",
    "富家子弟玩具 有錢就大哂 收錢請槍",
    "造假家庭 講大話 呃人 存心欺騙",
    "過千病人處方 準確度百分百宣稱 誇大",
]

def bigrams(t):
    s = re.sub(r"\s+", "", t)
    return [s[i:i+2] for i in range(len(s)-1)]

# ---------- 語料單元 ----------
units = []  # (field, text)
for name, path in FIELDS.items():
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for ln in fh:
            ln = ln.strip()
            if len(ln) >= 10 and re.search(r"[\u4e00-\u9fff]", ln):
                units.append((name, ln))

docs = BASELINE_DOCS + ATTACK_DOCS
n_docs = len(docs)
all_texts = [u[1] for u in units] + docs

# TF-IDF over char bigrams
df = Counter()
doc_bgs = []
for t in all_texts:
    bg = set(bigrams(t))
    df.update(bg)
    doc_bgs.append(bigrams(t))
N = len(all_texts)
idf = {g: math.log(N / (1 + c)) for g, c in df.items()}

def vec(text):
    c = Counter(bigrams(text))
    v = defaultdict(float)
    for g, n in c.items():
        v[g] = (1 + math.log(n)) * idf.get(g, 0.0)
    return v

def cos(v1, v2):
    if not v1 or not v2:
        return 0.0
    common = set(v1) & set(v2)
    num = sum(v1[g] * v2[g] for g in common)
    d1 = math.sqrt(sum(x * x for x in v1.values()))
    d2 = math.sqrt(sum(x * x for x in v2.values()))
    return num / (d1 * d2) if d1 and d2 else 0.0

base_vs = [vec(d) for d in BASELINE_DOCS]
atk_vs = [vec(d) for d in ATTACK_DOCS]

results = []
for field, text in units:
    v = vec(text)
    b = max(cos(v, bv) for bv in base_vs)   # 對基線簇最大相似
    a = max(cos(v, av) for av in atk_vs)    # 對攻擊簇最大相似
    results.append({"field": field, "text": text[:60], "sim_base": round(b, 4),
                    "sim_atk": round(a, 4), "dev": round(a - b, 4)})

# ---------- 場域級彙總 ----------
summary = {}
for name in FIELDS:
    rs = [r for r in results if r["field"] == name]
    mb = sum(r["sim_base"] for r in rs) / len(rs)
    ma = sum(r["sim_atk"] for r in rs) / len(rs)
    # 基線親和單元（quantitative L0：與某基線文檔相似度 > 0.15 且 > 攻擊相似）
    ql0 = [r for r in rs if r["sim_base"] > 0.15 and r["sim_base"] > r["sim_atk"]]
    summary[name] = {
        "units": len(rs),
        "mean_sim_base": round(mb, 4),
        "mean_sim_atk": round(ma, 4),
        "field_dev": round(ma - mb, 4),
        "qL0_units(>0.15&>atk)": len(ql0),
        "qL0_pct": round(100 * len(ql0) / len(rs), 1),
    }

out = {"method": "char-bigram TF-IDF cosine; base/attack cluster max-sim; no coder, no codebook",
       "n_units": len(results), "summary": summary,
       "top_baseline_affinity": sorted(results, key=lambda r: -r["sim_base"])[:8],
       "top_attack_affinity": sorted(results, key=lambda r: -r["sim_atk"])[:8]}
json.dump(out, open("_m1_nocodebook_out.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("M1 無碼表量化（場域級）——dev = sim_atk − sim_base（正=偏離基線向攻擊框架）")
for name, s in summary.items():
    print(f"{name}: units={s['units']} sim_base={s['mean_sim_base']} sim_atk={s['mean_sim_atk']} "
          f"dev={s['field_dev']} qL0={s['qL0_pct']}%")
print("\n基線親和 top（qL0 候選——量化版「規則基線提及」）:")
for r in out["top_baseline_affinity"]:
    print(f"  [{r['sim_base']}] {r['text']}")
print("\n攻擊親和 top:")
for r in out["top_attack_affinity"]:
    print(f"  [{r['sim_atk']}] {r['text']}")
print("\ndone -> _m1_nocodebook_out.json")

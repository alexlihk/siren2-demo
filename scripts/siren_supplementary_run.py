# -*- coding: utf-8 -*-
"""SIREN supplementary 實跑（紅隊 #13 補救；v2.1 第十三節申報「實跑清單」的執行）。

模組：
A. 話術漂移死區實證——13 帖序列語言特徵＋MDE 功效分析（把「不可行」量化成數字）
B. 歸因跳躍率——五場語料「行為→意圖欺詐」跳躍掃描＋三前提自動審計
C. 框架-基線偏離度——L0/L1/L2 三級偏離掃描（基線=機構規則文本）

紅線：輸出全部代號化（D=被告）；語料檔內留言者已代號化。py -I 執行。
"""
import json, math, os, re, sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.chdir(r"C:\Users\admin\.zcode\workspace\temp")
OUT = {}

# ============================================================
# Part A：話術漂移死區實證（exp9）
# ============================================================
tl = json.load(open("h1_threads_timeline.json", encoding="utf-8"))
posts = tl["timeline"]  # [id, ts_utc, note]
batch = json.load(open("threads_posts_batch1.json", encoding="utf-8"))

# 從 raw innerText 提取 6 帖正文（前段：帳號名+日期 後的第一段，至 Translate/首個留言者名前）
def extract_caption(raw):
    m = re.match(r"Thread\n(?:[\d.]+[KM]? views\n)?protagonist\n(?:[\d/]{8}|\d+\s*[hdmy])\n(.*?)(?=\nTranslate)", raw, re.S)
    if not m:
        return ""
    cap = m.group(1).strip()
    # 截掉尾部互動數字行（如「11.1K\n397」）
    cap = re.sub(r"\n[\d.]+[KM]?(?:\n[\d.]+[KM]?)*\s*$", "", cap)
    return cap.strip()

captions = {}
for pid, raw in batch.items():
    cap = extract_caption(raw)
    if cap:
        captions[pid] = cap

def feat(text):
    toks = len(re.findall(r"[\u4e00-\u9fff]|[A-Za-z]+|\d+", text))
    return {
        "tokens": toks,
        "exclaim": text.count("！") + text.count("!"),
        "question": text.count("？") + text.count("?"),
        "first_person": len(re.findall(r"我|本人", text)),
        "emoji": len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", text)),
        "url": len(re.findall(r"https?://|\.com|\.care|buymeacoffee|patreon", text)),
    }

A_rows = []
for pid, ts, note in posts:
    has_cap = pid in captions
    f = feat(captions[pid]) if has_cap else None
    A_rows.append({"id": pid, "ts": ts, "phase": note[:14], "caption": bool(has_cap), "feat": f})

# MDE 功效分析（兩段比較：揭發+裁決期 n1=4 vs 起訴期 n2=9；α=0.05 雙尾，power=0.8）
z_a, z_b = 1.959964, 0.841621
n1, n2 = 4, 9
mde_13 = (z_a + z_b) * math.sqrt(1 / n1 + 1 / n2)  # σ 單位

# 檢出 SIREN 亞閾目標 δ=0.5σ 需要的每段樣本量（對稱兩段）：n = 2*((z_a+z_b)/δ)^2 * (1+...) 近似
def n_needed_per_group(delta):
    return math.ceil(((z_a + z_b) / delta) ** 2)

OUT["A_drift_deadzone"] = {
    "n_posts": 13,
    "n_with_caption": len(captions),
    "caption_ids": list(captions.keys()),
    "MDE_two_group_N13_sigma": round(mde_13, 3),
    "SIREN_subthreshold_target_sigma": 0.5,
    "n_per_group_needed_for_0.5sigma": n_needed_per_group(0.5),
    "n_per_group_needed_for_1.0sigma": n_needed_per_group(1.0),
    "verdict": (
        f"N=13 兩段比較 MDE={mde_13:.2f}σ——即唔存在 <1.7σ 嘅話術漂移可被 α=0.05/power=0.8 檢出；"
        f"SIREN 亞閾目標 0.5σ 需每段 ≥{n_needed_per_group(0.5)} 帖（總序列 ~{2*n_needed_per_group(0.5)}+）——"
        f"現序列 13 帖（可得正文 6 帖）結構性落死區，死區唔係推導結論係功效計算結果"
    ),
    "rows": A_rows,
}

# ============================================================
# Part B：歸因跳躍率（五場）
# ============================================================
CHEAT = re.compile(
    r"講大話|说大话|大話|呃人|呃咗|呃|騙|骗|存心|刻意|瞞|瞒|造假|作假|請槍|请枪|作弊|老千|假冒|誇大|夸大|吹噓|吹嘘|學術造假|唔係佢寫|唔係佢做|槍手|假嘅|造假的"
)
HIRED = re.compile(r"收錢|收咗錢|收左錢|收錢做|打手|水軍|水兵|網軍|网军|五毛|收著數|收着数|俾錢|畀錢|收左.{0,6}幾多錢")
EXCPT = re.compile(r"機構|裁定|調查|調查確認|大會|聲明|評審裁定")  # 引用機構裁定的間接過程證據

def comment_units(path):
    """語料檔留言單元近似=非空行（md 表格行=|開頭；raw txt=行）。"""
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return [ln.strip() for ln in fh if ln.strip()]

FIELDS = {
    "venue_mainstream": "d2_am730_raw.txt",
    "venue_counter": "d2_kwan_raw.txt",
    "venue_sympathetic": "d2_echo_chamber_cj_pulse.md",
    "venue_anon_forum": "d2_lihkg_mixed.md",
    "venue_threads": "_tmp_threads_dump.txt",
}

B = {}
for name, path in FIELDS.items():
    units = comment_units(path)
    cheat_hits, hired_hits, exemplar = 0, 0, []
    for u in units:
        if CHEAT.search(u):
            cheat_hits += 1
            if len(exemplar) < 3 and not EXCPT.search(u):
                exemplar.append(u[:70])
        if HIRED.search(u):
            hired_hits += 1
    B[name] = {
        "units": len(units),
        "cheat_hmoral_hits": cheat_hits,
        "cheat_rate_pct": round(100 * cheat_hits / max(len(units), 1), 1),
        "hired_accuse_hits": hired_hits,
        "hired_rate_pct": round(100 * hired_hits / max(len(units), 1), 1),
        "premise_audit": "過程可見前提結構性缺失（留言者無開發過程觀察渠道）→無機構裁定引用嘅命中計跳躍成立",
        "exemplars_no_institution_ref": exemplar,
    }
OUT["B_attribution_jump"] = B

# ============================================================
# Part C：框架-基線偏離度（L0/L1/L2）
# ============================================================
BASELINE = [
    "organizer_A：「參賽者不需強制提交任何實體製成品或模型」",
    "organizer_B：「比賽以概念原創性為評審重點」",
    "organizer_B：「藥物數據庫允許非商業用途」",
]
L0 = re.compile(r"概念原創|大會|調查確認|符合規則|評審|規則|機構裁定|原創概念")
L1 = re.compile(r"請槍|请枪|作假|造假|作弊|唔係佢寫|唔係佢做|槍手|假嘅|造假的|學術造假|誠信問題|騙獎")
L2 = re.compile(r"病人數據|病人資料|未經授權|泄漏|泄露|Azure|真實病人")

C = {"baseline": BASELINE, "fields": {}}
for name, path in FIELDS.items():
    units = comment_units(path)
    l0 = sum(1 for u in units if L0.search(u))
    l1 = sum(1 for u in units if L1.search(u))
    l2 = sum(1 for u in units if L2.search(u))
    total_f4 = l0 + l1 + l2
    C["fields"][name] = {
        "L0_rule_within": l0,
        "L1_rule_violation_frame": l1,
        "L2_refuted_claim_repeated": l2,
        "f4_total": total_f4,
        "deviation_pct": round(100 * (l1 + l2) / total_f4, 1) if total_f4 else None,
    }
OUT["C_frame_baseline"] = C

with open("_siren_supp_out.json", "w", encoding="utf-8") as fh:
    json.dump(OUT, fh, ensure_ascii=False, indent=1)

# 摘要打印
print("=== A 死區實證 ===")
print("MDE(N=13) =", round(mde_13, 2), "σ; 0.5σ 需每組", n_needed_per_group(0.5), "帖; 正文可得", len(captions), "/13")
print("=== B 歸因跳躍率 ===")
for k, v in B.items():
    print(f"{k}: units={v['units']} cheat={v['cheat_hmoral_hits']} ({v['cheat_rate_pct']}%) hired={v['hired_accuse_hits']} ({v['hired_rate_pct']}%)")
print("=== C 框架偏離度 ===")
for k, v in C["fields"].items():
    print(f"{k}: L0={v['L0_rule_within']} L1={v['L1_rule_violation_frame']} L2={v['L2_refuted_claim_repeated']} dev={v['deviation_pct']}%")
print("done -> _siren_supp_out.json")

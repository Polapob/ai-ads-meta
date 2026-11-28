#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""วิเคราะห์ข้อมูล Meta Ads Manager (CSV export)

Usage:
  python analyze_meta_ads.py <file.csv> [--currency THB] [--min-spend 2000] [--out report.md]

- รองรับชื่อคอลัมน์ภาษาอังกฤษ/ไทยแบบที่ export มา (ถูก normalize ให้อัตโนมัติ)
- คำนวณ CTR / CPC / CPM / CPA / ROAS และเทียบแต่ละ Ad กับมัธยฐานของบัญชี
- ออกคำแนะนำ: Pause / Scale / Refresh creative / Check targeting
- นำ report ที่ได้ออกไปใช้ต่อใน Prompt #7 ของ prompts/meta-ads-prompt-pack.md
"""
import argparse
import csv
import io
import statistics
import sys
from collections import OrderedDict
from pathlib import Path

# (canonical key) -> synonyms ที่อาจเจอในหัวคอลัมน์
SYNONYMS = OrderedDict([
    ("name", ["ad name", "creative name", "ad", "creative"]),
    ("campaign", ["campaign name", "campaign"]),
    ("adset", ["ad set name", "adset name", "ad set", "adset"]),
    ("date", ["date"]),
    ("impressions", ["impressions (all)", "impressions", "impr."]),
    ("clicks", ["clicks (all)", "link clicks", "total clicks", "clicks (link)", "clicks"]),
    ("spend", ["spend (thb)", "spend (usd)", "cost (thb)", "cost (usd)", "spend", "cost", "amount spent"]),
    ("conversions", ["conversions", "results", "purchases", "purchase", "leads", "actions"]),
    ("revenue", ["purchase value", "conversion value", "revenue"]),
    ("frequency", ["frequency"]),
])

_SYNONYM_SORTED = sorted(
    [(len(s), k, s) for k, syns in SYNONYMS.items() for s in syns],
    reverse=True,
)


def map_header(h: str):
    norm = (h or "").strip().lower()
    if not norm:
        return None
    for _, k, s in _SYNONYM_SORTED:      # exact match ก่อน (synonym ยาวสุดก่อน)
        if norm == s:
            return k
    for _, k, s in _SYNONYM_SORTED:      # substring fallback
        if s in norm:
            return k
    return None


def parse_num(v):
    if v is None:
        return 0.0
    s = str(v).replace(",", "").replace("฿", "").replace("$", "").replace("%", "").strip()
    if not s or s in ("-", "--", "N/A", ""):
        return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def money(v):
    return f"{v:,.2f}"


def main():
    ap = argparse.ArgumentParser(description="วิเคราะห์ Meta Ads CSV")
    ap.add_argument("csv_file", help="ไฟล์ CSV ที่ export จาก Ads Manager")
    ap.add_argument("--currency", default="THB", help="สกุลเงิน (ใช้แสดงในรายงาน)")
    ap.add_argument("--min-spend", type=float, default=2000,
                    help="งบขั้นต่ำ (บาท) ก่อนออก recommendation (default: 2000)")
    ap.add_argument("--out", help="เขียนรายงาน Markdown ไปยังไฟล์นี้")
    args = ap.parse_args()

    path = Path(args.csv_file)
    if not path.exists():
        sys.exit(f"ไม่พบไฟล์: {path}")
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    rows = list(csv.DictReader(io.StringIO(text)))
    if not rows:
        sys.exit("CSV ว่าง — ลอง export ใหม่จาก Ads Manager")

    keymap = {}
    for col in rows[0].keys():
        k = map_header(col)
        if k and k not in keymap:
            keymap[k] = col
    if "spend" not in keymap or "impressions" not in keymap:
        sys.exit("ไม่มีคอลัมน์ Spend/Impressions — คอลัมน์ที่เจอ: " + ", ".join(rows[0].keys()))

    groups = OrderedDict()
    for r in rows:
        name = (r.get(keymap.get("name")) or "").strip() if "name" in keymap else ""
        camp = (r.get(keymap.get("campaign")) or "").strip() if "campaign" in keymap else ""
        adset = (r.get(keymap.get("adset")) or "").strip() if "adset" in keymap else ""
        key = " | ".join(x for x in (camp, adset, name) if x) or "ทั้งหมด"
        g = groups.setdefault(key, {"spend": 0.0, "impr": 0.0, "clicks": 0.0, "conv": 0.0, "rev": 0.0, "dates": []})
        g["spend"] += parse_num(r.get(keymap.get("spend")))
        g["impr"] += parse_num(r.get(keymap.get("impressions")))
        if "clicks" in keymap:
            g["clicks"] += parse_num(r.get(keymap.get("clicks")))
        if "conversions" in keymap:
            g["conv"] += parse_num(r.get(keymap.get("conversions")))
        if "revenue" in keymap:
            g["rev"] += parse_num(r.get(keymap.get("revenue")))
        if "date" in keymap:
            d = (r.get(keymap.get("date")) or "").strip()
            if d:
                g["dates"].append(d)

    for g in groups.values():
        g["ctr"] = 100.0 * g["clicks"] / g["impr"] if g["impr"] else 0.0
        g["cpm"] = 1000.0 * g["spend"] / g["impr"] if g["impr"] else 0.0
        g["cpc"] = g["spend"] / g["clicks"] if g["clicks"] else 0.0
        g["cpa"] = (g["spend"] / g["conv"]) if g["conv"] else None
        g["roas"] = (g["rev"] / g["spend"]) if g["spend"] and g["rev"] else None

    med_ctr = statistics.median([g["ctr"] for g in groups.values()])
    med_cpm = statistics.median([g["cpm"] for g in groups.values()])
    cpas = [g["cpa"] for g in groups.values() if g["cpa"] is not None]
    med_cpa = statistics.median(cpas) if cpas else None

    tot = {k: sum(g[k] for g in groups.values()) for k in ("spend", "impr", "clicks", "conv", "rev")}
    dates = [d for g in groups.values() for d in g["dates"]]
    span = f"{min(dates)} → {max(dates)}" if dates else "— (ไม่พบคอลัมน์ Date)"

    L = []
    L.append(f"# รายงานวิเคราะห์ Meta Ads ({args.currency})")
    L.append("")
    L.append(f"**ช่วงเวลา:** {span}  |  **จำนวน Ads ที่วิเคราะห์:** {len(groups)}")
    L.append("")
    L.append("## ภาพรวม")
    L.append(f"- งบรวม: **{money(tot['spend'])} {args.currency}**")
    L.append(f"- Impressions: {int(tot['impr']):,}  |  Clicks: {int(tot['clicks']):,}")
    if tot["impr"]:
        L.append(f"- CTR: {100.0 * tot['clicks'] / tot['impr']:.2f}%")
    if tot["clicks"]:
        L.append(f"- CPC: {money(tot['spend'] / tot['clicks'])}")
    if tot["conv"]:
        L.append(f"- Conversions: {int(tot['conv'])}  |  CPA: {money(tot['spend'] / tot['conv'])}")
    if tot["rev"] and tot["spend"]:
        L.append(f"- Revenue: {money(tot['rev'])}  |  ROAS: {tot['rev'] / tot['spend']:.2f}x")
    if med_cpa:
        L.append(f"- **CPA มัธยฐานของบัญชี: {money(med_cpa)}** (เกณฑ์เทียบ: ต่ำกว่า 0.7x = scale / สูงกว่า 1.5x = pause)")
    L.append("")

    top = sorted(groups.items(), key=lambda kv: kv[1]["spend"], reverse=True)[:5]
    L.append("## 5 Ads ใช้งบมากสุด")
    L.append("")
    L.append("| Ad | งบ | Imp | CTR | CPA |")
    L.append("|---|---|---|---|---|")
    for k, g in top:
        cpa = money(g["cpa"]) if g["cpa"] is not None else "—"
        L.append(f"| {k.replace('|', '·')} | {money(g['spend'])} | {int(g['impr']):,} | {g['ctr']:.2f}% | {cpa} |")
    L.append("")

    recs = {"pause": [], "scale": [], "refresh": [], "target": []}
    for k, g in groups.items():
        if g["spend"] < args.min_spend:
            continue
        if med_cpa:
            if g["cpa"] is not None and g["cpa"] > 1.5 * med_cpa:
                recs["pause"].append(
                    f"**{k}** — CPA {money(g['cpa'])} สูง {g['cpa'] / med_cpa:.1f}x ของมัธยฐาน ({money(med_cpa)}) → พิจารณา pause")
            elif g["cpa"] is not None and g["cpa"] < 0.7 * med_cpa and g["conv"] >= 3:
                recs["scale"].append(
                    f"**{k}** — CPA {money(g['cpa'])} ต่ำกว่ามัธยฐาน {100.0 * (1 - g['cpa'] / med_cpa):.0f}% (conv {int(g['conv'])}) → scale +20-30%/วัน")
        if g["ctr"] < min(1.0, 0.8 * med_ctr):
            recs["refresh"].append(
                f"**{k}** — CTR {g['ctr']:.2f}% ต่ำกว่าเกณฑ์ (~1% และต่ำกว่า 80% ของมัธยฐาน) → creative ต้อง refresh")
        if g["cpm"] > 1.5 * med_cpm:
            recs["target"].append(
                f"**{k}** — CPM {money(g['cpm'])} สูงผิดปกติ (>1.5x มัธยฐาน {money(med_cpm)}) → เช็ค targeting/placement")

    L.append("## คำแนะนำ (อัตโนมัติ)")
    for title, items in [
        ("⛔ Pause", recs["pause"]),
        ("🚀 Scale", recs["scale"]),
        ("🎨 Refresh Creative", recs["refresh"]),
        ("🎯 Check Targeting", recs["target"]),
    ]:
        L.append(f"### {title} ({len(items)})")
        if items:
            for it in items:
                L.append(f"- {it}")
        else:
            L.append("- (ไม่มี)")
        L.append("")
    L.append("> หมายเหตุ: คำแนะนำนี้เป็นกฎอัตโนมัติ — ก่อนตัดสินใจจริงเทียบบริบทด้วย (เช่น Remarketing CPM สูงเป็นเรื่องปกติ)")
    L.append("> ขั้นตอนต่อไป: นำรายงานนี้ไปวางใน **Prompt #7** ของ prompts/meta-ads-prompt-pack.md เพื่อวิเคราะห์เชิงกลยุทธ์ต่อ")

    report = "\n".join(L)
    print(report)
    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(report + "\n", encoding="utf-8")
        print(f"\n[บันทึกแล้ว: {outp}]")


if __name__ == "__main__":
    main()

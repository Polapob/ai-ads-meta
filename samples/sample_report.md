# รายงานวิเคราะห์ Meta Ads (THB)

**ช่วงเวลา:** 2026-11-01 → 2026-11-06  |  **จำนวน Ads ที่วิเคราะห์:** 12

## ภาพรวม
- งบรวม: **81,100.00 THB**
- Impressions: 526,000  |  Clicks: 7,750
- CTR: 1.47%
- CPC: 10.46
- Conversions: 191  |  CPA: 424.61
- **CPA มัธยฐานของบัญชี: 524.17** (เกณฑ์เทียบ: ต่ำกว่า 0.7x = scale / สูงกว่า 1.5x = pause)

## 5 Ads ใช้งบมากสุด

| Ad | งบ | Imp | CTR | CPA |
|---|---|---|---|---|
| UGC - Broad · UGC 1 · UGC Review 1 | 10,800.00 | 60,000 | 2.50% | 360.00 |
| Launch เซรั่มหน้าใส · Test B - Social Proof · Social Proof v1 | 9,600.00 | 52,000 | 2.38% | 234.15 |
| UGC - Broad · Broad · Broad Test | 9,000.00 | 90,000 | 0.50% | 1,800.00 |
| UGC - Broad · UGC 2 · UGC Review 2 | 8,800.00 | 55,000 | 1.16% | 977.78 |
| Launch เซรั่มหน้าใส · Test A - Pain Hook · Pain Hook v1 | 8,200.00 | 45,000 | 1.82% | 341.67 |

## คำแนะนำ (อัตโนมัติ)
### ⛔ Pause (4)
- **Launch เซรั่มหน้าใส | Test C - Story | Story v1** — CPA 900.00 สูง 1.7x ของมัธยฐาน (524.17) → พิจารณา pause
- **Remarketing - 7 วัน | Viewed Video | Viewed Video v1** — CPA 1,200.00 สูง 2.3x ของมัธยฐาน (524.17) → พิจารณา pause
- **UGC - Broad | UGC 2 | UGC Review 2** — CPA 977.78 สูง 1.9x ของมัธยฐาน (524.17) → พิจารณา pause
- **UGC - Broad | Broad | Broad Test** — CPA 1,800.00 สูง 3.4x ของมัธยฐาน (524.17) → พิจารณา pause

### 🚀 Scale (5)
- **Launch เซรั่มหน้าใส | Test A - Pain Hook | Pain Hook v1** — CPA 341.67 ต่ำกว่ามัธยฐาน 35% (conv 24) → scale +20-30%/วัน
- **Launch เซรั่มหน้าใส | Test B - Social Proof | Social Proof v1** — CPA 234.15 ต่ำกว่ามัธยฐาน 55% (conv 41) → scale +20-30%/วัน
- **Remarketing - 7 วัน | Cart Abandon | Cart Abandon v1** — CPA 142.11 ต่ำกว่ามัธยฐาน 73% (conv 19) → scale +20-30%/วัน
- **UGC - Broad | UGC 1 | UGC Review 1** — CPA 360.00 ต่ำกว่ามัธยฐาน 31% (conv 30) → scale +20-30%/วัน
- **UGC - Broad | Before After | Before After** — CPA 266.67 ต่ำกว่ามัธยฐาน 49% (conv 21) → scale +20-30%/วัน

### 🎨 Refresh Creative (3)
- **Launch เซรั่มหน้าใส | Test C - Story | Story v1** — CTR 0.70% ต่ำกว่าเกณฑ์ (~1% และต่ำกว่า 80% ของมัธยฐาน) → creative ต้อง refresh
- **UGC - Broad | Education | Educational** — CTR 0.65% ต่ำกว่าเกณฑ์ (~1% และต่ำกว่า 80% ของมัธยฐาน) → creative ต้อง refresh
- **UGC - Broad | Broad | Broad Test** — CTR 0.50% ต่ำกว่าเกณฑ์ (~1% และต่ำกว่า 80% ของมัธยฐาน) → creative ต้อง refresh

### 🎯 Check Targeting (1)
- **Remarketing - 7 วัน | Cart Abandon | Cart Abandon v1** — CPM 300.00 สูงผิดปกติ (>1.5x มัธยฐาน 180.00) → เช็ค targeting/placement

> หมายเหตุ: คำแนะนำนี้เป็นกฎอัตโนมัติ — ก่อนตัดสินใจจริงเทียบบริบทด้วย (เช่น Remarketing CPM สูงเป็นเรื่องปกติ)
> ขั้นตอนต่อไป: นำรายงานนี้ไปวางใน **Prompt #7** ของ prompts/meta-ads-prompt-pack.md เพื่อวิเคราะห์เชิงกลยุทธ์ต่อ

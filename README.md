# Meta AI Ads — ระบบ AI ช่วยยิง Ads บน Meta (Facebook/Instagram)

## ภาพรวม 3 เฟส

| เฟส | ทำอะไร | ต้องใช้ | ใช้ได้เมื่อไหร่ |
|---|---|---|---|
| **1. Creative & Copy** | AI สร้าง hook, ข้อความโฆษณา, หัวข้อ, A/B variants, แนะนำ audience | Claude (Pro 699 ใช้ได้เลย) + `prompts/meta-ads-prompt-pack.md` | **วันนี้** ไม่ต้องต่อระบบอะไร |
| **2. วิเคราะห์ข้อมูล** | วิเคราะห์ผล Ads (export CSV จาก Ads Manager) → บอกว่า pause ตัวไหน scale ตัวไหน | `scripts/analyze_meta_ads.py` | เมื่อมีแคมเปญแรกบินอยู่ |
| **3. Automation** | ดึงข้อมูล/สั่งปรับงบ/หยุดโฆษณาอัตโนมัติ + รายงานรายวัน | Meta Marketing API + token | เมื่อ trust ระบบวิเคราะห์แล้ว |

## เฟส 1 — Workflow (เริ่มได้เลย)

1. เติมข้อมูลสินค้าใน **Prompt Pack → จุดที่ 0** (หนึ่งครั้ง)
2. ยิง Prompt #1 → ได้ 10 hooks
3. ยิง Prompt #2 → primary text 5 tone × 2 ความยาว
4. ยิง Prompt #3 → headline/description/CTA
5. ยิง Prompt #4 → audience 3 ชุด + Prompt #5 → A/B matrix
6. นำไปสร้าง asset → ตั้งแคมเปญใน Ads Manager

## เฟส 2 — วิเคราะห์ข้อมูล

1. Export CSV จาก **Meta Ads Manager** (เลือกคอลัมน์: Ad Name, Campaign Name, Date, Impressions, Clicks, Spend, Conversions)
2. รัน:
   ```
   python scripts/analyze_meta_ads.py <file.csv> --currency THB --min-spend 2000 --out report.md
   ```
3. สคริปต์คำนวณ CTR/CPC/CPA/ROAS เทียบกับมัธยฐานของบัญชี แล้วออกคำแนะนำ pause / scale / refresh
4. นำ `report.md` ไปวางใน **Prompt #7** ให้ Claude วิเคราะห์เชิงกลยุทธ์ต่อ

## Meta Benchmarks (ใช้เทียบผล)

- **CTR (link):** 1–1.5% ผ่านเกณฑ์, ต่ำกว่า ~0.8% = creative ต้องเปลี่ยน
- **CPM:** เทียบมัธยฐานของบัญชีตัวเอง (แต่ละ niche ต่างกันมาก)
- **CPA:** ต่ำกว่า 0.7× มัธยฐาน = scale, สูงกว่า 1.5× = พิจารณา pause

## เฟส 3 — Automation (Meta Marketing API)

สิ่งที่ต้องเตรียม (ฝั่งเขา):
1. สิทธิ์ **Admin ใน Meta Business** (business.facebook.com) — บัญชีที่ต้องยิง Ads
2. [Meta for Developers](https://developers.facebook.com) → สร้าง App ชนิด **Business** → เพิ่ม product **Marketing API**
3. ขอ permissions: `ads_read` (เริ่มจาก read-only ก่อน), `ads_management`, `business_management`
   - **ธุรกิจตัวเอง = standard access ได้เลย ไม่ต้อง App Review** (ต้อง review เฉพาะเมื่อจะเข้าถึงธุรกิจคนอื่น)
4. สร้าง **System User** ใน Business Settings → Generate Token (ตั้งไม่ให้หมดอายุ)

ลำดับ automation ที่แนะนำ:
1. **Read-only** — ดึง performance รายวัน → สร้างรายงาน (safe ที่สุด)
2. **แนะนำแล้วคนกด confirm** — AI เสนอ pause/scale, คนสั่งอนุมัติ
3. **Auto เต็มตัว** — auto pause/raise budget ตาม threshold ที่ตั้งไว้

## ไฟล์ในโปรเจกต์

| ไฟล์ | หน้าที่ |
|---|---|
| `prompts/meta-ads-prompt-pack.md` | Prompt pack 8 ชุด สำหรับ Claude |
| `scripts/analyze_meta_ads.py` | วิเคราะห์ CSV จาก Ads Manager |
| `samples/sample_meta_ads.csv` | ข้อมูลตัวอย่างสำหรับเทสต์ |
| `samples/sample_report.md` | ตัวอย่างรายงานที่สคริปต์สร้าง |

## แหล่งข้อมูล benchmark

- DAAT × Kantar (เม็ดเงินโฆษณาไทย): https://daat.in.th
- Meta Advertising Guide: https://www.facebook.com/business/help

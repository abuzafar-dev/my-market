# ISO/IEC 25010 bo'yicha sifat bahosi — MyMarket

| Maydon | Qiymat |
|---|---|
| Hujjat ID | MM-QA-001 |
| Standartlar | ISO/IEC 25010:2023 (mahsulot sifati modeli), ISO/IEC 25023:2016 (sifat o'lchovlari), ISO/IEC 25040 (baholash jarayoni) |
| Versiya / sana | 1.0 / 2026-12-14 |
| Dalillar | [03-TEST-YAKUNIY-HISOBOTI.md](03-TEST-YAKUNIY-HISOBOTI.md), [dalillar/](dalillar/) |

ISO/IEC 25010:2023 mahsulot sifatini 9 ta xususiyatga ajratadi. Quyida har
biri uchun MyMarket'da nima o'lchangani, qanday o'lchangani va natija.
Baho: **A** — talab to'liq bajarilgan va o'lchangan; **B** — bajarilgan,
qisman o'lchangan; **C** — o'lchanmagan.

| # | Xususiyat (sub-xususiyat) | O'lchov (ISO/IEC 25023 uslubida) | Natija | Baho |
|---|---|---|---|---|
| 1 | **Funksional yaroqlilik** (Functional suitability) (to'liqlik, to'g'rilik, maqsadga muvofiqlik) | Talablar bo'yicha test o'tish ulushi = o'tgan / bajarilgan | 494 / 494 = 100% (9 skip PostgreSQL uchun); FR-01…FR-16 hammasi testga bog'langan | **A** |
| 2 | **Unumdorlik samaradorligi** (Performance efficiency) (vaqt xususiyati, resurslar, sig'im) | Javob vaqti p95; o'tkazuvchanlik (RPS); xotira | Load: p95 90 ms, 97,5 RPS; sig'im ~118 RPS; xotira ~540 MB barqaror | **A** (50 VU gacha) / **B** (300 VU) |
| 3 | **Muvofiqlik** (Compatibility: birga mavjudlik, o'zaro ishlash) | REST API orqali tashqi tizim bilan ishlash | WhatsApp Cloud API kanali (`test_channel`, `test_outbound`), Excel/CSV eksport | **B** |
| 4 | **O'zaro ta'sir qobiliyati** (Interaction capability: foydalanish qulayligi, o'rganish, xatodan himoya) | Xatoli kiritishning rad etilishi | Kasr dona, qoldiqdan ko'p sotuv, noto'g'ri sana — aniq xabar bilan rad (`test_api`, `test_boundaries`); UI uchun foydalanuvchi testi o'tkazilmagan | **B** |
| 5 | **Ishonchlilik** (Reliability: yetuklik, mavjudlik, nosozlikka chidamlilik, tiklanuvchanlik) | Yuklama ostida xato ulushi; takroriy so'rovga chidamlilik | Barcha k6 testlarida 5xx = 0%; idempotent sotuv (`client_id`), takror eslatma yo'q; kunlik backup (BACKUP.md) | **A** |
| 6 | **Xavfsizlik** (Security: konfidensiallik, yaxlitlik, mas'uliyat, autentiklik, chidamlilik) | Ruxsatsiz kirish urinishlarining rad etilishi | 34 ta multi-tenant test (boshqa do'kon ma'lumotiga kirish yo'q), 17 ta rol testi (sotuvchi → 403), webhook imzosi tekshiruvi, login blok | **A** |
| 7 | **Qo'llab-quvvatlanuvchanlik** (Maintainability: modullilik, qayta foydalanish, tahlil, o'zgartirish, testlanuvchanlik) | Kod qamrovi; statik tahlil | Qamrov 94%; `ruff check` — 0 xato; 127 fayl formatlangan; har log satrida `request_id` | **A** |
| 8 | **Moslashuvchanlik** (Flexibility: moslashish, o'rnatish, almashtirish) | Turli muhitlarda o'rnatilishi | Docker Compose bilan bir buyruqda o'rnatish; SQLite (test) va PostgreSQL (prod) bilan ishlaydi; 320 px telefondan monitorgacha | **B** |
| 9 | **Bexatarlik** (Safety) — foydalanuvchi va mulkka zarar yetkazmaslik | Moliyaviy ma'lumot yaxlitligi | Qoldiq = kirim − sotuv, summa = qatorlar yig'indisi, to'lov qarzdan oshmaydi (integration testlari) | **A** |

## Xulosa
9 ta xususiyatdan 6 tasi **A**, 3 tasi **B** darajada. Asosiy kamchiliklar:
foydalanish qulayligi foydalanuvchilar bilan sinalmagan (4), 300 VU dan
yuqori yuklamada javob vaqti mezondan oshadi (2) va soak test o'tkazilmagan
(5). Bular [03-TEST-YAKUNIY-HISOBOTI.md](03-TEST-YAKUNIY-HISOBOTI.md) 6-bandidagi
tavsiyalarga kiritilgan.

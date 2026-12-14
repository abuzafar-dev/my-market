# MyMarket — testlash hisoboti

> ISO/IEC/IEEE 29119-3 va ISO/IEC 25010 bo'yicha rasmiylashtirilgan hujjatlar, test loglari va skrinshotlar: [docs/testlash/](testlash/README.md).

Sana: 2026-12-07. Loyiha: "Mening Bozorim" (Django 6 + DRF, PostgreSQL, Vue 3).

## I. Test darajalari: Unit → Integration → System

Funksional testlar Django test runner bilan ishlaydi (`make test`).
Demo do'kon (`seed_demo` buyrug'i) uchun uch darajada alohida test fayllari yozilgan:

| Daraja | Fayl | Testlar | Nimani tekshiradi |
|---|---|---|---|
| **Unit** | `apps/shops/test_seed_demo_unit.py` | 18 | Har bir yordamchi funksiya alohida: tannarx hisobi (`_cost`), ish vaqti ichidagi vaqt (`_opening_hours_moment`), rasm nusxalash, katalog fayli (100 ta mahsulot, barcode'lar noyob, narxlar musbat) |
| **Integration** | `apps/shops/test_seed_demo_integration.py` | 16 | Buyruq haqiqiy baza bilan birga: qoldiq = kirim − sotuv (FIFO), sotuv summasi qatorlari yig'indisiga teng, qarz yozuvlari, qayta ishga tushirish hech narsani o'zgartirmaydi |
| **System** | `apps/shops/test_seed_demo_system.py` | 11 | Butun tizim faqat HTTP API orqali, haqiqiy login bilan: egasi hisobot va dashboard'ni ko'radi, sotuvchi hisobotni ko'ra olmaydi (403), sotuvchi sotuv qiladi va qoldiq 1 taga kamayadi |

Natija: **45 ta testning hammasi o'tdi** (`Ran 45 tests ... OK`).
Butun loyiha bo'yicha 488 ta test bor: 478 tasi o'tdi, 9 tasi o'tkazib yuborildi (skip). Bitta fayl (`test_seed_demo_integration.py`) birinchi qatoridagi sintaksis xatosi tufayli yuklanmadi; xato tuzatilgach, uning 16 ta testi ham o'tdi.

```bash
DJANGO_SETTINGS_MODULE=config.settings.test .venv/bin/python manage.py test \
  apps.shops.test_seed_demo_unit apps.shops.test_seed_demo_integration apps.shops.test_seed_demo_system
```

## II. Unumdorlik testlari (Performance)

**Test muhiti:** gunicorn (4 worker), PostgreSQL 17 (Docker, alohida baza), `DEBUG=False`.
Demo do'kon: 100 mahsulot, 700 sotuv. k6 va server bitta noutbukda ishladi
(Intel Core i7-13620H, 16 oqim) — shuning uchun mutlaq raqamlar alohida serverdagidan pastroq.

**Ssenariy** (har bir virtual foydalanuvchi = sotuvchi): login → mahsulotlar ro'yxati →
qidiruv → dashboard → sotuv (1–3 mahsulot) → 1–2 s kutish → takror.

**Mezonlar (thresholds):** xatolar < 1%, so'rovlarning 95% i < 800 ms, sotuvlarning 95% i < 1,5 s.

| Test | Yuklama | So'rovlar | Xato | O'rtacha | p95 | RPS | Natija |
|---|---|---|---|---|---|---|---|
| Smoke | 1 foydalanuvchi, 30 s | 105 | 0% | 37 ms | 62 ms | 3 | ✅ |
| **Load** | 50 foydalanuvchi, 5 daq | 29 334 | 0% | 38 ms | **90 ms** | 98 | ✅ |
| **Stress** | 50 → 300 foydalanuvchi, 8 daq | 56 588 | 0% | 829 ms | **1,96 s** | 118 | ❌ (p95) |
| **Spike** | 10 → 300 → 10 foydalanuvchi (10 s da sakrash) | 9 136 | 0% | 2,15 s | **8,09 s** | 50 | ❌ (p95) |
| Soak | 30 foydalanuvchi, uzoq vaqt | — | — | — | — | — | ⏸ vaqt yetmadi |
| **JMeter** (load) | 50 thread, 75 s | 2 318 | 0% | 31 ms | **48 ms** | 30 | ✅ |

### Xulosalar

1. **Load:** odatiy eng band soatda (50 sotuvchi bir vaqtda) tizim juda tez —
   so'rovlarning 95% i 90 ms dan tez, 5 daqiqada 7 313 ta sotuv, birorta ham xato yo'q.
2. **Stress — sinish nuqtasi:** o'tkazuvchanlik taxminan **118 so'rov/s** da to'xtadi
   (50 foydalanuvchida 98 edi). Undan keyin foydalanuvchi qo'shilsa ham RPS oshmaydi —
   so'rovlar navbatda kutadi va javob vaqti o'sadi (p95 1,96 s). Ya'ni 4 ta gunicorn
   worker taxminan **60–70 bir vaqtdagi sotuvchigacha** yetadi.
   Muhimi: 300 foydalanuvchida ham **birorta xato (5xx, timeout) bo'lmadi** — tizim
   sekinlashdi, lekin yiqilmadi.
3. **Spike:** 10 soniyada 10 dan 300 foydalanuvchiga sakraganda ham **xato bo'lmadi**,
   lekin javob vaqti keskin oshdi (p95 8 s, eng sekini 19 s). Sotuvlarning p95 i 2,6 s —
   demak eng sekin so'rovlar, ehtimol, bir vaqtda kirgan 300 ta login (parol xeshi —
   og'ir hisob). Yechim: worker sonini oshirish yoki loginni oldindan "isitish".
4. **JMeter** k6 load natijasini tasdiqladi: 50 thread'da xato 0%, p95 48 ms.
   (JMeter'da har bir so'rov orasida kutish bor, shuning uchun RPS k6'dan past.)
5. **Xotira:** load va stress davomida gunicorn xotirasi ~540 MB da barqaror turdi
   (o'smadi) — xotira oqishi belgisi yo'q.
6. **Yaxshilash yo'llari:** gunicorn worker sonini oshirish (`--workers 2×CPU+1`),
   `gthread` worker, mahsulotlar ro'yxatini keshlash.

**Soak test** (`loadtest/k6/soak.js`) tayyor, lekin bugun vaqt yetmagani uchun
ishga tushirilmadi — uning ma'nosi soatlab ishlatishda: `k6 run -e DURATION=2h loadtest/k6/soak.js`.

JMeter HTML hisoboti: `loadtest/results/jmeter-report/index.html` (git'ga kirmaydi, lokal).

## III. Asboblar

| Asbob | Fayl | Ishga tushirish |
|---|---|---|
| **k6** | `loadtest/k6/{smoke,load,stress,spike,soak}.js` | `k6 run loadtest/k6/load.js` |
| **JMeter** | `loadtest/jmeter/mymarket.jmx` | `jmeter -n -t loadtest/jmeter/mymarket.jmx -l natija.jtl -e -o report/` |
| **LoadRunner** | — | Pullik (OpenText); bu loyihada ishlatilmadi, vazifasi JMeter bilan bir xil |

Serverni ishga tushirish va hamma testlar: `loadtest/README.md`.

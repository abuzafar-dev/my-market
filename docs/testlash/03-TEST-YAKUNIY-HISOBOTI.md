# Test yakuniy hisoboti (Test Completion Report) — MyMarket

| Maydon | Qiymat |
|---|---|
| Hujjat ID | MM-TCR-001 |
| Standart | ISO/IEC/IEEE 29119-3:2021 — 7.5 "Test completion report" |
| Bog'liq hujjatlar | [01-TEST-REJASI.md](01-TEST-REJASI.md), [02-TEST-SPETSIFIKATSIYASI.md](02-TEST-SPETSIFIKATSIYASI.md) |
| Versiya / sana | 1.0 / 2026-12-14 |
| Muallif | Abuzafar Eshboboyev |

## 1. Qisqacha xulosa

| Ko'rsatkich | Natija | Mezon | Holat |
|---|---|---|---|
| Funksional testlar | **503 ta: 494 o'tdi, 0 yiqildi, 9 skip** | 100% o'tadi | ✅ EC-1 |
| Kod qamrovi (`apps/`) | **94%** (3402 qatordan 195 tasi bajarilmagan) | ≥ 90% | ✅ EC-2 |
| Load (50 VU) xatolar | **0,00%** (29 334 so'rov) | < 1% | ✅ EC-3 |
| Load p95 / sotuv p95 | **90 ms / 102 ms** | < 800 ms / < 1,5 s | ✅ EC-4 |
| k6 checks | **100%** | > 99% | ✅ EC-5 |
| Ochiq kritik nuqsonlar | **0** | 0 | ✅ EC-6 |

**Qaror:** barcha chiqish mezonlari bajarildi. Tizim odatiy yuklamada (50 bir
vaqtdagi sotuvchi) talablarga mos. Sig'im chegarasi ~118 so'rov/s
(≈ 60–70 sotuvchi, 4 worker) — 4-bandda.

## 2. Bajarilgan ishlar va sanalar

| Sana | Ish | Dalil |
|---|---|---|
| 2026-12-07 | `seed_demo` uchun unit / integration / system testlari yozildi (45 ta) | `apps/shops/test_seed_demo_*.py` |
| 2026-12-07 | k6 smoke, load, stress, spike va JMeter load ishga tushirildi | [dalillar/k6-*.txt](dalillar/), [dalillar/jmeter-statistics.txt](dalillar/jmeter-statistics.txt) |
| 2026-12-14 | 45 ta demo testi qayta ishga tushirildi — `Ran 45 tests … OK` | [dalillar/01-unit-integration-system.log](dalillar/01-unit-integration-system.log) |
| 2026-12-14 | To'liq regressiya + qamrov — `Ran 503 tests … OK (skipped=9)`, 94% | [dalillar/02-toliq-test-toplami.log](dalillar/02-toliq-test-toplami.log) |

## 3. Funksional test natijalari

### 3.1 Demo do'kon (uch daraja)
| Daraja | Fayl | Testlar | Natija (2026-12-14) |
|---|---|---|---|
| Unit | `test_seed_demo_unit.py` | 18 | 18 / 18 ✅ |
| Integration | `test_seed_demo_integration.py` | 16 | 16 / 16 ✅ |
| System | `test_seed_demo_system.py` | 11 | 11 / 11 ✅ |
| **Jami** | | **45** | `Ran 45 tests in 9.445s — OK` |

### 3.2 To'liq to'plam
`Ran 503 tests in 176.495s — OK (skipped=9)`. Skip qilinganlar —
`apps/notifications/test_postgres_races.py` (PostgreSQL talab qiladi, R2).

### 3.3 Kod qamrovi (eng past modullar)
| Modul | Qamrov | Izoh |
|---|---|---|
| `notifications/management/commands/whatsapp_stats.py` | 0% | Faqat statistika chiqaradigan admin buyrug'i, testi yo'q |
| `notifications/tasks.py` | 75% | Celery qayta urinish tarmoqlari |
| `shops/models.py` | 82% | `__str__` va admin yordamchilari |
| `sales/admin.py` | 88% | Admin panel |
| Qolgan barcha modullar | ≥ 91% | `sales/services.py`, `debt/services.py`, `reports/services.py`, `seed_demo.py` — 100% |

## 4. Unumdorlik test natijalari (2026-12-07)

Muhit: gunicorn 4 worker, PostgreSQL 17 (Docker), `DEBUG=False`, k6 va server bitta noutbukda.

| ID | Test | Yuklama | So'rovlar | Xato | O'rtacha | p95 | RPS | Mezon |
|---|---|---|---|---|---|---|---|---|
| PT-01 | Smoke | 1 VU, 30 s | 109 | 0% | 26 ms | 46 ms | 3,4 | ✅ |
| PT-02 | **Load** | 50 VU, 5 daq | 29 334 | 0% | 38 ms | **90 ms** | 97,5 | ✅ |
| PT-03 | Stress | 50 → 300 VU | 56 588 | 0% | 829 ms | 1,96 s | 117,6 | ❌ p95 (kutilgan) |
| PT-04 | Spike | 10 → 300 → 10 VU | 9 136 | 0% | 2,15 s | 8,09 s | 50,4 | ❌ p95 (kutilgan) |
| PT-05 | Soak | 30 VU, uzoq | — | — | — | — | — | ⏸ o'tkazilmadi |
| PT-06 | JMeter load | 50 thread, 75 s | 2 318 | 0% | 31 ms | 48 ms | 30,3 | ✅ |

Manba fayllar: `dalillar/k6-smoke.txt`, `k6-load.txt`, `k6-stress.txt`,
`k6-spike.txt`, `jmeter-statistics.txt` (k6 / JMeter'ning o'z chiqishi,
o'zgartirilmagan).

### 4.1 Tahlil
1. **Load:** 50 sotuvchi bir vaqtda ishlaganda so'rovlarning 95% i 90 ms dan
   tez; 5 daqiqada 7 313 sotuv, birorta xato yo'q.
2. **Stress — sinish nuqtasi:** o'tkazuvchanlik ~118 so'rov/s da to'xtadi.
   Undan ortiq foydalanuvchi navbatda kutadi, javob vaqti o'sadi. 300 VU da
   ham 5xx yoki timeout bo'lmadi — tizim sekinlashadi, lekin yiqilmaydi.
3. **Spike:** 10 s ichida 300 foydalanuvchi kirganda eng sekin so'rovlar —
   login (parol xeshi og'ir hisob; JMeter'da login o'rtacha 291 ms, qolganlari 10–40 ms).
4. **JMeter** k6 natijasini mustaqil tasdiqladi: xato 0%, p95 48 ms.
5. **Xotira:** load va stress davomida gunicorn ~540 MB da barqaror — oqish belgisi yo'q.

## 5. Nuqsonlar va hodisalar (incidents)

| ID | Tavsif | Jiddiylik | Holat |
|---|---|---|---|
| INC-01 | `test_seed_demo_integration.py` birinchi qatoridagi sintaksis xatosi tufayli fayl yuklanmadi (16 test ishlamadi) | O'rta (test kodi) | ✅ Tuzatildi, 16 test o'tdi (2026-12-07) |
| INC-02 | 300 VU da p95 1,96 s (stress), 8,09 s (spike) — EC-4 dan oshdi | Past (sig'im chegarasi, xato emas) | Qabul qilindi; tavsiyalar 6-bandda |
| INC-03 | Soak test o'tkazilmadi | — | Keyingi siklga ko'chirildi (R3) |

## 6. Tavsiyalar
- gunicorn worker sonini oshirish (`--workers 2×CPU+1`) yoki `gthread` worker.
- Mahsulotlar ro'yxatini keshlash; ko'p login bir vaqtda bo'lsa — token muddatini uzaytirish.
- Soak testni kamida 2 soat ishga tushirish: `k6 run -e DURATION=2h loadtest/k6/soak.js`.
- `whatsapp_stats` buyrug'i va `notifications/tasks.py` qayta urinish tarmoqlariga test qo'shish.

## 7. Qoldiq risklar
Rejadagi R1–R4 ([01-TEST-REJASI.md, 6-band](01-TEST-REJASI.md#6-test-risklari)):
R1 (bitta noutbuk) va R3 (soak yo'q) ochiq qoladi, R2 PostgreSQL CI orqali
yopiladi, R4 hujjat va skript bilan nazorat qilinadi.

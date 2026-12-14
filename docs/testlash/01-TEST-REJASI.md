# Test rejasi (Test Plan) — MyMarket "Mening Bozorim"

| Maydon | Qiymat |
|---|---|
| Hujjat ID | MM-TP-001 |
| Standart | ISO/IEC/IEEE 29119-3:2021, 7.2-band "Test plan" tuzilmasi |
| Sifat modeli | ISO/IEC 25010:2023 (sifat xususiyatlari), o'lchovlar — ISO/IEC 25023 |
| Versiya | 1.0 |
| Sana | 2026-12-14 |
| Muallif | Abuzafar Eshboboyev |
| Test obyekti | `abuzafar-dev/my-market`, `test/performance-k6-jmeter` tarmog'i |
| Holat | Tasdiqlangan, bajarilgan (natija: [03-TEST-YAKUNIY-HISOBOTI.md](03-TEST-YAKUNIY-HISOBOTI.md)) |

## 1. Kirish

### 1.1 Maqsad
MyMarket kichik do'konlar uchun kassa va ombor tizimi. Bu reja tizimning
talablarga mos ishlashini ([TZ.md](../TZ.md), FR-01…FR-16, NFR-01…NFR-09)
va yuklama ostida qanday ishlashini tekshirish tartibini belgilaydi.

### 1.2 Tegishli hujjatlar
| Hujjat | Fayl |
|---|---|
| Texnik topshiriq va talablar | [docs/TZ.md](../TZ.md) |
| Test spetsifikatsiyasi va kuzatuv matritsasi | [02-TEST-SPETSIFIKATSIYASI.md](02-TEST-SPETSIFIKATSIYASI.md) |
| Test yakuniy hisoboti | [03-TEST-YAKUNIY-HISOBOTI.md](03-TEST-YAKUNIY-HISOBOTI.md) |
| ISO/IEC 25010 sifat bahosi | [04-ISO-25010-SIFAT-BAHOSI.md](04-ISO-25010-SIFAT-BAHOSI.md) |
| Unumdorlik testlari yo'riqnomasi | [loadtest/README.md](../../loadtest/README.md) |
| Dastlabki testlash hisoboti (2026-12-07) | [docs/TESTLASH-HISOBOTI.md](../TESTLASH-HISOBOTI.md) |

## 2. Test doirasi (Scope)

### 2.1 Testlanadigan qismlar
| Modul | Kod | Talablar |
|---|---|---|
| Kirish, do'kon, foydalanuvchilar | `apps/shops` | FR-01…FR-03 |
| Katalog, partiya (FIFO), hisobdan chiqarish | `apps/catalog` | FR-04…FR-07 |
| Sotuv va bekor qilish | `apps/sales` | FR-08, FR-09 |
| Nasiya daftari | `apps/debt` | FR-10 |
| Dashboard, hisobot, eksport | `apps/reports` | FR-11…FR-13 |
| WhatsApp eslatmalari | `apps/notifications` | FR-14…FR-16 |
| Xavfsizlik, rollar, kuzatuv | `apps/common` | NFR-01, NFR-04, NFR-06 |
| Demo do'kon (`seed_demo`) | `apps/shops/management/commands/seed_demo.py` | demo ma'lumotlar |
| REST API yuklama ostida | gunicorn + PostgreSQL | NFR-01, NFR-02 |

### 2.2 Doiradan tashqari
- Vue 3 frontend (o'z Vitest testlari CI'da alohida ishlaydi).
- Haqiqiy WhatsApp Cloud API (tashqi xizmat — testlarda soxta kanal ishlatiladi).
- Ishlab chiqarish serveri: unumdorlik testlari **faqat** lokal test mashinasida.
- Soak test (uzoq yuklama) — skript tayyor, bu siklda ishga tushirilmadi (6-band, R3).

## 3. Test strategiyasi

### 3.1 Test darajalari
| Daraja | Maqsad | Asbob | Qayerda |
|---|---|---|---|
| Unit (modul) | Har bir funksiya alohida, bazasiz yoki minimal baza bilan | Django test runner (`unittest`) | `apps/*/test*.py` |
| Integration | Modullar + haqiqiy baza birga (FIFO, qarz, hisobot) | Django `TestCase`, SQLite (xotirada) | `apps/*/tests.py`, `test_seed_demo_integration.py` |
| System | Butun tizim faqat HTTP API orqali, haqiqiy login bilan | DRF `APIClient` | `test_seed_demo_system.py`, `test_api.py` |
| Performance | Javob vaqti, o'tkazuvchanlik, sinish nuqtasi | k6 v2.3, Apache JMeter 5.6.3 | `loadtest/` |

### 3.2 Test turlari va loyihalash usullari (ISO/IEC/IEEE 29119-4)
| Usul | Qo'llanishi |
|---|---|
| Ekvivalent sinflar | Rol bo'yicha ruxsat (egasi / sotuvchi), to'lov turi (naqd / karta / qarz) |
| Chegaraviy qiymatlar | `apps/sales/test_boundaries.py` — bekor qilish chegarasi: bugun 00:00:00 / kecha 23:59:59, UTC kechqurun = Toshkentda ertasi kun; dona mahsulotda kasr miqdor rad etiladi, kg da ruxsat. Hisobot: hafta boshi (dushanba) va oyning 1-kuni |
| Holatlar o'tishi | Eksport ishi: `pending → running → done/failed`; WhatsApp xabari holatlari |
| Xato taxmini | Bir xil `client_id` bilan qayta yuborilgan sotuv ikki marta yozilmaydi; qayta yuborilgan qarz sotuvi daftarga bir marta yoziladi (idempotentlik) |
| Tuzilma (oq quti) | Qator qamrovi `coverage.py` bilan o'lchanadi |
| Yuklama profillari | smoke, load, stress, spike, soak (`loadtest/k6/*.js`) |

### 3.3 Test muhiti
| Element | Qiymat |
|---|---|
| OT | Linux 7.0 (Ubuntu), Intel Core i7-13620H, 16 oqim, 16 GB RAM (15 GiB ko'rinadi) |
| Python / Django / DRF | 3.14.4 / 6.1.1 / 3.18.2 |
| Funksional testlar bazasi | SQLite (xotirada), `config.settings.test` |
| Unumdorlik bazasi | PostgreSQL 17 (Docker, alohida `mymarket-perf-db` konteyneri, port 5440) |
| Unumdorlik serveri | gunicorn 4 worker, `config.settings.perf` (`DEBUG=False`, rate limit o'chirilgan) |
| Ma'lumotlar | `seed_demo`: 100 mahsulot, ~700 sotuv, qarzdor mijozlar |

### 3.4 Kirish mezonlari (Entry criteria)
- Kod `ruff` tekshiruvidan va migratsiya tekshiruvidan o'tgan.
- Test ma'lumotlari (`seed_demo`) xatosiz yaratiladi.
- Unumdorlik testi uchun server `GET /healthz/` ga 200 qaytaradi.

### 3.5 Chiqish mezonlari (Exit / completion criteria)
| # | Mezon | Chegara |
|---|---|---|
| EC-1 | Funksional testlar | 100% o'tadi (skip faqat PostgreSQL talab qiladiganlar uchun) |
| EC-2 | Kod qamrovi (`apps/`, qatorlar) | ≥ 90% |
| EC-3 | Load testda xatolar | < 1% |
| EC-4 | Load testda javob vaqti | p95 < 800 ms; sotuv p95 < 1,5 s |
| EC-5 | k6 tekshiruvlari (checks) | > 99% |
| EC-6 | Ochiq "kritik" nuqsonlar | 0 |

Stress va spike testlari **sinish nuqtasini topish** uchun — ularda EC-4 dan
oshish kutiladi va nuqson emas, balki sig'im chegarasi sifatida qayd etiladi.

### 3.6 To'xtatish va qayta boshlash
Test muhiti ishlamasa (baza yoki server ko'tarilmasa) yoki bir yugurishda
5xx xatolar 5% dan oshsa — test to'xtatiladi, sabab tuzatilgach qayta boshlanadi.

## 4. Test natijalari (deliverables)
- Test loglari: [dalillar/](dalillar/) (`01-unit-integration-system.log`, `02-toliq-test-toplami.log`, `k6-*.txt`, `jmeter-statistics.txt`).
- Skrinshotlar: [skrinshotlar/](skrinshotlar/).
- Test yakuniy hisoboti: [03-TEST-YAKUNIY-HISOBOTI.md](03-TEST-YAKUNIY-HISOBOTI.md).

## 5. Rollar va jadval
| Ish | Mas'ul | Sana |
|---|---|---|
| Unit/integration/system testlarini yozish | A. Eshboboyev | 2026-12-07 |
| Unumdorlik testlari (k6, JMeter) | A. Eshboboyev | 2026-12-07 |
| To'liq regressiya va qamrov o'lchovi | A. Eshboboyev | 2026-12-14 |
| Hujjatlashtirish va GitHub'ga yuklash | A. Eshboboyev | 2026-12-14 |

## 6. Test risklari
| ID | Risk | Ehtimol / Ta'sir | Chora |
|---|---|---|---|
| R1 | k6 va server bitta noutbukda — CPU uchun raqobat | Yuqori / O'rta | Natijalar faqat o'zaro solishtiriladi, mutlaq raqam sifatida emas |
| R2 | SQLite PostgreSQL'dagi poyga holatlarini ko'rsatmaydi | O'rta / O'rta | `test_postgres_races.py` (9 test) PostgreSQL CI'da ishlaydi |
| R3 | Soak test o'tkazilmadi — xotira oqishi uzoq vaqtda yashirin qolishi mumkin | O'rta / O'rta | Load/stress davomida xotira kuzatildi (~540 MB barqaror); soak keyingi siklga |
| R4 | Perf sozlamalari tasodifan haqiqiy serverga qo'yilishi | Past / Yuqori | `config.settings.perf` faqat `loadtest/run-server.sh` ichida, README da ogohlantirish |

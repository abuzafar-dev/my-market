# Testlash hujjatlari (ISO/IEC/IEEE 29119-3, ISO/IEC 25010)

MyMarket uchun test hujjatlari xalqaro standart tuzilmasida. Hamma raqamlar
haqiqiy test yugurishlaridan olingan — xom chiqishlar [dalillar/](dalillar/)
papkasida, ekran tasvirlari [skrinshotlar/](skrinshotlar/) papkasida.

| # | Hujjat | Standart | Mazmuni |
|---|---|---|---|
| 1 | [01-TEST-REJASI.md](01-TEST-REJASI.md) | ISO/IEC/IEEE 29119-3, Test plan | Doira, strategiya, muhit, kirish/chiqish mezonlari, risklar |
| 2 | [02-TEST-SPETSIFIKATSIYASI.md](02-TEST-SPETSIFIKATSIYASI.md) | 29119-3, Test design / case / procedure | 503 test tarkibi, talab → test → sifat kuzatuv matritsasi |
| 3 | [03-TEST-YAKUNIY-HISOBOTI.md](03-TEST-YAKUNIY-HISOBOTI.md) | 29119-3, Test completion report | Natijalar, qamrov, unumdorlik, nuqsonlar, tavsiyalar |
| 4 | [04-ISO-25010-SIFAT-BAHOSI.md](04-ISO-25010-SIFAT-BAHOSI.md) | ISO/IEC 25010:2023, 25023 | 9 ta sifat xususiyati bo'yicha baho |

## Asosiy natijalar

| Ko'rsatkich | Qiymat |
|---|---|
| Funksional testlar (2026-12-14) | 503 ta — **OK** (494 o'tdi, 9 skip — PostgreSQL talab qiladi) |
| Demo do'kon testlari: unit / integration / system | 18 / 16 / 11 — **45 ta, hammasi o'tdi** |
| Kod qamrovi | **94%** |
| k6 load (50 foydalanuvchi, 2026-12-07) | xato 0%, p95 **90 ms**, 97,5 so'rov/s |
| k6 stress (300 gacha) | xato 0%, sinish nuqtasi ~**118 so'rov/s** |
| JMeter load (50 thread) | xato 0%, p95 **48 ms** |

## Dalillar

| Fayl | Nima |
|---|---|
| [dalillar/01-unit-integration-system.log](dalillar/01-unit-integration-system.log) | 45 ta demo testining to'liq chiqishi (`-v 2`) |
| [dalillar/02-toliq-test-toplami.log](dalillar/02-toliq-test-toplami.log) | 503 test + `coverage report` |
| [dalillar/k6-smoke.txt](dalillar/k6-smoke.txt), [k6-load.txt](dalillar/k6-load.txt), [k6-stress.txt](dalillar/k6-stress.txt), [k6-spike.txt](dalillar/k6-spike.txt) | k6 xulosa chiqishi |
| [dalillar/jmeter-statistics.txt](dalillar/jmeter-statistics.txt) | JMeter HTML hisobotidagi `statistics.json` dan |

## Skrinshotlar

| | |
|---|---|
| ![45 test](skrinshotlar/01-unit-integration-system.png) | ![503 test va qamrov](skrinshotlar/02-toliq-test-qamrov.png) |
| ![k6 load](skrinshotlar/03-k6-load.png) | ![k6 stress](skrinshotlar/04-k6-stress.png) |
| ![JMeter](skrinshotlar/05-jmeter.png) | |

# Test spetsifikatsiyasi va kuzatuv matritsasi — MyMarket

| Maydon | Qiymat |
|---|---|
| Hujjat ID | MM-TDS-001 |
| Standart | ISO/IEC/IEEE 29119-3:2021 — 8.2 "Test design specification", 8.3 "Test case specification", 8.4 "Test procedure specification" |
| Bog'liq reja | [01-TEST-REJASI.md](01-TEST-REJASI.md) (MM-TP-001) |
| Versiya / sana | 1.0 / 2026-12-14 |

## 1. Test to'plami tarkibi (503 ta test, 28 modul)

| Ilova | Test modullari | Testlar |
|---|---|---|
| `apps/catalog` | `tests`, `test_manage`, `test_scale` | 46 |
| `apps/common` | `tests`, `test_security`, `test_roles`, `test_request_id`, `test_observability`, `test_celery_health` | 88 |
| `apps/debt` | `tests` | 9 |
| `apps/notifications` | `test_api`, `test_channel`, `test_consent`, `test_outbound`, `test_reminders`, `test_templates`, `test_webhook`, `test_postgres_races` | 153 |
| `apps/reports` | `tests`, `test_export_jobs` | 77 |
| `apps/sales` | `tests`, `test_api`, `test_boundaries` | 46 |
| `apps/shops` | `tests`, `test_commands`, `test_seed_demo_unit`, `test_seed_demo_integration`, `test_seed_demo_system` | 84 |
| **Jami** | | **503** |

Sanoq `unittest` loader orqali olindi (2026-12-14). 9 ta test
(`test_postgres_races`) faqat PostgreSQL'da ishlaydi — SQLite'da avtomatik skip.

## 2. Kuzatuv matritsasi: talab → test → ISO/IEC 25010 xususiyati

| Talab | Mazmuni | Test holatlari (misollar) | ISO/IEC 25010:2023 |
|---|---|---|---|
| FR-01 | Telefon + parol bilan kirish | `shops.tests`: `test_number_without_country_code_logs_in`, `test_wrong_number_is_still_rejected` | Funksional to'liqlik; Xavfsizlik → autentiklik |
| FR-02 | Token yangilash va chiqish | `test_deactivated_user_cannot_refresh`, `test_missing_cookie_is_401` | Xavfsizlik → konfidensiallik |
| FR-04, FR-05 | Mahsulot, partiya (FIFO) | `catalog.tests`: `test_qty_remaining_cannot_go_negative`; `sales.tests`: `test_consumes_oldest_batch_first`, `test_splits_across_batches_when_one_is_insufficient` | Funksional to'g'rilik |
| FR-08 | Sotuv | `sales.test_api`: `test_a_cash_sale_is_created`, `test_selling_more_than_is_in_stock_is_refused`, `test_pieces_must_be_whole` | Funksional to'g'rilik |
| FR-08 | Takroriy so'rovga chidamlilik | `test_repeated_client_id_is_idempotent`, `test_recovers_from_true_race_on_client_id` | Ishonchlilik → nosozlikka chidamlilik |
| FR-09 | Sotuvni bekor qilish | `test_cancel_restocks_batches`, `sales.test_boundaries`: `test_boundary_today_00_00_00`, `test_boundary_yesterday_23_59_59` | Funksional to'g'rilik |
| FR-10 | Qarz daftari | `debt.tests`: `test_add_payment_decreases_balance`, `test_multiple_partial_payments_reconcile` | Funksional to'g'rilik |
| FR-11, FR-12 | Dashboard, davr hisoboti | `reports.tests`: `test_any_past_day_can_be_opened`, `test_month_series_lists_every_day_up_to_today_and_puts_sales_on_today` | Funksional to'g'rilik |
| FR-13 | Excel/CSV eksport (Celery) | `reports.test_export_jobs`: `test_post_queues_a_job_and_returns_202`, `test_polling_reports_done_with_a_download_url` | Funksional moslik; Unumdorlik → vaqt |
| FR-14 | WhatsApp roziligi | `notifications.test_consent`: `test_customer_without_consent_gets_nothing`, `test_phone_change_invalidates_consent_and_needs_a_fresh_one` | Xavfsizlik → konfidensiallik |
| FR-15 | Qarz eslatmalari | `test_reminders`: `test_repeated_runs_and_concurrent_workers_do_not_duplicate`, `test_only_inside_sending_hours` | Ishonchlilik |
| FR-16 | Webhook | `test_webhook`: `test_invalid_signature_is_403_and_nothing_is_stored`, `test_body_altered_after_signing_is_rejected` | Xavfsizlik → yaxlitlik |
| NFR-01 | Yuklama, rate limit | `common.tests` (throttle), k6 `load.js` / `stress.js`, JMeter | Unumdorlik → sig'im |
| NFR-02 | Javob vaqti | k6 thresholds, `catalog.test_scale`: `test_product_list_query_count_does_not_grow_with_the_page` | Unumdorlik → vaqt xususiyati, resurslardan foydalanish |
| NFR-04 | Xavfsizlik, multi-tenant | `common.test_security` (34 test): `test_cannot_read_or_edit_another_shops_product`, `test_lists_and_reports_only_show_own_shop`; `common.test_roles` (17 test) | Xavfsizlik → konfidensiallik, mas'uliyat |
| NFR-06 | Kuzatuv (request_id) | `common.test_request_id`: `test_each_request_gets_its_own_id`, `test_log_inside_a_request_carries_its_id` | Qo'llab-quvvatlanuvchanlik → tahlil qilinuvchanlik |
| Demo | `seed_demo` buyrug'i | 3-band (45 test) | Funksional to'g'rilik; Qo'llab-quvvatlanuvchanlik → testlanuvchanlik |

## 3. Demo do'kon testlari — uch daraja (2026-12-07 da yozilgan)

### 3.1 Unit — `apps/shops/test_seed_demo_unit.py` (18 test)
| ID | Test holati | Usul | Kutilgan natija |
|---|---|---|---|
| UT-01 | `test_cost_is_about_eighty_percent_rounded_down_to_hundreds` | Ekvivalent sinf | Tannarx ≈ 80%, yuzlikka pastga yaxlitlangan |
| UT-02 | `test_cost_never_drops_below_one_hundred` | Chegaraviy qiymat | Eng arzon narxda ham tannarx ≥ 100 |
| UT-03 | `test_cost_is_always_a_whole_hundred_and_below_the_price` | Xossa testi | Tannarx < narx, 100 ga karrali |
| UT-04 | `test_opening_hours_moment_stays_within_opening_hours` | Chegaraviy qiymat | Vaqt ish soatlari ichida |
| UT-05 | `test_same_seed_gives_the_same_moments` | Determinizm | Bir xil seed → bir xil natija |
| UT-06 | `test_there_are_exactly_one_hundred_products` | Ma'lumot tekshiruvi | Katalogda aynan 100 mahsulot |
| UT-07 | `test_barcodes_and_names_are_unique` | Ma'lumot tekshiruvi | Barcode va nomlar takrorlanmaydi |
| UT-08 | `test_prices_are_positive_whole_sums` | Chegaraviy qiymat | Narxlar musbat butun son |
| UT-09 | `test_every_image_exists_and_is_a_jpeg` | Ma'lumot tekshiruvi | Har bir rasm mavjud, JPEG |
| UT-10 | `test_photo_is_copied_into_media_once` | Xato taxmini | Rasm `media/` ga bir marta nusxalanadi |
| … | qolgan 8 ta (`CatalogueFileTests`, `TimeHelperTests`) | | to'liq ro'yxat: [dalillar/01-unit-integration-system.log](dalillar/01-unit-integration-system.log) |

### 3.2 Integration — `apps/shops/test_seed_demo_integration.py` (16 test)
| ID | Test holati | Kutilgan natija |
|---|---|---|
| IT-01 | `test_stock_left_equals_delivered_minus_sold` | Qoldiq = kirim − sotuv (FIFO) |
| IT-02 | `test_sale_totals_match_their_lines` | Sotuv summasi = qatorlar yig'indisi |
| IT-03 | `test_every_debt_sale_has_one_ledger_entry_with_a_due_date` | Har bir qarz sotuvi — bitta yozuv, muddati bilan |
| IT-04 | `test_payments_never_exceed_what_was_owed` | To'lov qarzdan oshmaydi |
| IT-05 | `test_second_run_changes_nothing` | Buyruq ikkinchi marta ishga tushsa hech narsa o'zgarmaydi (idempotent) |
| IT-06 | `test_sales_are_spread_over_the_month_inside_opening_hours` | Sotuvlar oy bo'ylab, ish vaqtida |
| … | qolgan 10 ta | log faylida |

### 3.3 System — `apps/shops/test_seed_demo_system.py` (11 test, faqat HTTP API)
| ID | Test holati | Kutilgan natija |
|---|---|---|
| ST-01 | `test_owner_and_seller_can_log_in_with_the_published_password` | Ikkala rol ham kiradi (200) |
| ST-02 | `test_product_list_shows_one_hundred_products_with_photos_and_stock` | 100 mahsulot, rasm va qoldiq bilan |
| ST-03 | `test_seller_sees_products_but_not_the_reports` | Sotuvchi hisobotga kira olmaydi (403) |
| ST-04 | `test_seller_can_ring_up_a_sale_on_the_demo_stock` | Sotuv 201, qoldiq 1 taga kamayadi |
| ST-05 | `test_monthly_report_is_filled_in` | Oylik hisobotda ma'lumot bor |
| ST-06 | `test_low_stock_list_can_be_exported` | Tugayotganlar ro'yxati eksport qilinadi |
| … | qolgan 5 ta | log faylida |

## 4. Unumdorlik testlari spetsifikatsiyasi

**Foydalanuvchi yo'li** (`loadtest/k6/lib/shop.js`, JMeter'da aynan shunday):
login → mahsulotlar ro'yxati → qidiruv → dashboard → sotuv (1–3 mahsulot) → 1–2 s kutish → takror.

| ID | Test | Asbob / fayl | Yuklama profili | O'tish mezoni |
|---|---|---|---|---|
| PT-01 | Smoke | k6 `smoke.js` | 1 VU, 30 s | EC-3…EC-5 |
| PT-02 | Load | k6 `load.js` | 0 → 50 VU, 3 daq ushlab turish | EC-3…EC-5 |
| PT-03 | Stress | k6 `stress.js` | 50 → 100 → 200 → 300 VU | Sinish nuqtasini topish; xato < 1% |
| PT-04 | Spike | k6 `spike.js` | 10 → 300 VU (10 s da) → 10 | Yiqilmaslik; xato < 1% |
| PT-05 | Soak | k6 `soak.js` | 30 VU, `DURATION` | Vaqt o'tishi bilan degradatsiya yo'q |
| PT-06 | Load (JMeter) | `jmeter/mymarket.jmx` | 50 thread, 75 s | Xato < 1%, p95 < 800 ms |

## 5. Test protsedurasi (qayta bajarish)

```bash
# 1) Demo do'kon testlari (45 ta)
DJANGO_SETTINGS_MODULE=config.settings.test .venv/bin/python manage.py test \
  apps.shops.test_seed_demo_unit apps.shops.test_seed_demo_integration apps.shops.test_seed_demo_system -v 2

# 2) To'liq to'plam + qamrov
DJANGO_SETTINGS_MODULE=config.settings.test .venv/bin/python -m coverage run --source=apps \
  --omit='*/migrations/*,*/test*.py,*/tests.py,*/testing.py' manage.py test
.venv/bin/python -m coverage report

# 3) Unumdorlik (1-terminal: server, 2-terminal: test)
./loadtest/run-server.sh --reset
k6 run loadtest/k6/load.js
```

# Performance tests (k6 + JMeter)

How fast the API is, and how it holds up, under many sellers working at once.
Functional tests (unit / integration / system) live with the apps and run with
`make test`; this folder is only about speed and stability under load.

| Test | Tool | Load shape | Question it answers |
|---|---|---|---|
| smoke | k6 `k6/smoke.js` | 1 user, 30 s | Do the script and server work at all? |
| load | k6 `k6/load.js` | 0 → 50 users, hold 3 min | Within the thresholds at normal peak? |
| stress | k6 `k6/stress.js` | 50 → 100 → 200 → 300 users | Where does it break, does it recover? |
| spike | k6 `k6/spike.js` | 10 → 300 users in 10 s, back to 10 | Does it survive a sudden crowd? |
| soak | k6 `k6/soak.js` | 30 users for `DURATION` (default 30 min) | Does anything degrade over time (memory, DB)? |
| load | JMeter `jmeter/mymarket.jmx` | `-Jthreads` users for `-Jduration` s | The same journey in JMeter, with an HTML report |

Every test runs the same journey (`k6/lib/shop.js`, mirrored in the `.jmx`):
a seller logs in, then loops — product list, search, dashboard, a sale with
1–3 items — with 1–2 s of think time. Before the test the owner tops up stock,
so a long run measures speed, not "out of stock" errors.

Thresholds (shared by every k6 test): under 1% failed requests, 95% of
requests under 800 ms, 95% of sales under 1.5 s, over 99% checks passing.

## Running

Tools: [k6](https://grafana.com/docs/k6/latest/set-up/install-k6/) and
[Apache JMeter 5.6](https://jmeter.apache.org/download_jmeter.cgi) (needs Java), plus Docker.

```bash
# terminal 1 — the system under test (own Postgres in Docker on :5440,
# demo shop, gunicorn with 4 workers on :8000). --reset starts from a clean DB.
./loadtest/run-server.sh

# terminal 2 — one test…
k6 run loadtest/k6/smoke.js
k6 run -e USERS=100 loadtest/k6/load.js
k6 run -e DURATION=4h loadtest/k6/soak.js
jmeter -n -t loadtest/jmeter/mymarket.jmx -Jthreads=50 -Jrampup=30 -Jduration=180 \
       -l loadtest/results/jmeter.jtl -e -o loadtest/results/jmeter-report

# …or all of them in a row (~35 min), results in loadtest/results/
./loadtest/run-all.sh
```

The server uses `config.settings.perf`: production-like (DEBUG off, gunicorn,
PostgreSQL) but with rate limits lifted — one test user sends far more
requests than a person, and the throttle would otherwise answer 429 instead of
measuring the app. **Never point these tests at a real server**, and never use
the perf settings outside a test machine.

Load generator and server run on the same machine here, so they compete for
CPU: absolute numbers are lower than on a dedicated server. Compare runs with
each other, not with production.

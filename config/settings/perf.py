"""Settings for performance testing (k6 / JMeter, see loadtest/README.md).

Close to production — DEBUG off, gunicorn, PostgreSQL — so the numbers mean
something, but pointed at a throwaway database of its own so a load test
never writes thousands of sales into the developer's dev data.

Never use this on a real server: the rate limits are lifted, because a load
test sends far more requests per user than any person would, and the
throttle would answer 429 instead of measuring the app.
"""

from urllib.parse import urlparse

from decouple import config

from .base import *  # noqa: F403

DEBUG = False  # DEBUG keeps every SQL query in memory — a soak test would leak
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# A database of its own: the Postgres container loadtest/run-server.sh starts.
_perf_db = urlparse(
    config(
        "PERF_DATABASE_URL",
        default="postgres://perf:perf@127.0.0.1:5440/mymarket_perf",  # pragma: allowlist secret
    )
)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": _perf_db.path.lstrip("/"),
        "USER": _perf_db.username,
        "PASSWORD": _perf_db.password,
        "HOST": _perf_db.hostname,
        "PORT": _perf_db.port,
        "CONN_MAX_AGE": 60,
    },
}

MEDIA_ROOT = BASE_DIR / ".perf-media"  # noqa: F405

REST_FRAMEWORK = {
    **REST_FRAMEWORK,  # noqa: F405
    "DEFAULT_THROTTLE_RATES": {
        **REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"],  # noqa: F405
        "anon": "1000000/min",
        "user": "1000000/min",
        "writes": "1000000/min",
        "login": "1000000/min",
        "exports": "1000000/min",
        "reminders": "1000000/min",
    },
}

# No Redis needed: nothing here relies on shared counters once the limits are
# lifted, and the Excel export (Celery) is not part of the load scenario.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "my-market-perf",
    }
}

STORAGES = {
    **STORAGES,  # noqa: F405
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

# WhatsApp must never be reached from a load test.
WHATSAPP_ACCESS_TOKEN = ""
WHATSAPP_PHONE_NUMBER_ID = ""
WHATSAPP_API_BASE = "http://whatsapp.invalid"

"""Django settings for CyberSafe."""
import os
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parent.parent

if load_dotenv is not None:
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        load_dotenv(env_file)


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-cybersafe-dev-key-change-in-production-7f4e91c2b8a3",
)
DEBUG = _env_bool("DJANGO_DEBUG", "RENDER" not in os.environ)


def _normalize_host(raw: str) -> str:
    host = raw.strip()
    if not host:
        return ""
    if "://" in host:
        host = urlparse(host).hostname or ""
    else:
        host = host.split("/", 1)[0]
    return host.strip()


def _normalize_origin(raw: str) -> str:
    value = raw.strip().rstrip("/")
    if not value:
        return ""
    if "://" in value:
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            return ""
        return f"{parsed.scheme}://{parsed.netloc}"
    host = value.split("/", 1)[0].strip()
    return f"https://{host}" if host else ""


def _build_allowed_hosts() -> list[str]:
    hosts: list[str] = []
    seen: set[str] = set()

    def _add(raw_host: str) -> None:
        host = _normalize_host(raw_host)
        if host and host.lower() not in seen:
            hosts.append(host)
            seen.add(host.lower())

    raw_allowed = os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost,testserver")
    for raw_host in raw_allowed.split(","):
        _add(raw_host)

    for env_name in ("RENDER_EXTERNAL_HOSTNAME", "VERCEL_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
        _add(os.environ.get(env_name, ""))

    return hosts


def _build_csrf_trusted_origins() -> list[str]:
    origins: list[str] = []
    seen: set[str] = set()

    def _add(raw_origin: str) -> None:
        origin = _normalize_origin(raw_origin)
        if origin and origin.lower() not in seen:
            origins.append(origin)
            seen.add(origin.lower())

    for raw_origin in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(","):
        _add(raw_origin)

    for env_name in (
        "RENDER_EXTERNAL_URL",
        "RENDER_EXTERNAL_HOSTNAME",
        "VERCEL_URL",
        "VERCEL_PROJECT_PRODUCTION_URL",
    ):
        _add(os.environ.get(env_name, ""))

    return origins


ALLOWED_HOSTS = _build_allowed_hosts()
CSRF_TRUSTED_ORIGINS = _build_csrf_trusted_origins()

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core.apps.CoreConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "cybersafe_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "cybersafe_project.wsgi.application"
ASGI_APPLICATION = "cybersafe_project.asgi.application"


def _build_database_config() -> dict:
    conn_max_age = int(os.environ.get("DB_CONN_MAX_AGE", "60"))
    database_url = os.environ.get("DATABASE_URL", "").strip()
    if database_url:
        parsed = urlparse(database_url)
        if parsed.scheme in {"postgres", "postgresql"}:
            query_options = {
                key: values[-1]
                for key, values in parse_qs(parsed.query).items()
                if values
            }
            config = {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": unquote(parsed.path.lstrip("/")) or "cybersafe",
                "USER": unquote(parsed.username) if parsed.username is not None else "postgres",
                "PASSWORD": unquote(parsed.password) if parsed.password is not None else "",
                "HOST": parsed.hostname or "localhost",
                "PORT": str(parsed.port or 5432),
                "CONN_MAX_AGE": conn_max_age,
                "CONN_HEALTH_CHECKS": True,
            }
            if query_options:
                config["OPTIONS"] = query_options
            return config
        if parsed.scheme == "sqlite":
            raw_path = unquote(parsed.path)
            if raw_path.startswith("/"):
                raw_path = raw_path[1:]
            sqlite_path = raw_path or str(BASE_DIR / "db.sqlite3")
            return {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": sqlite_path,
            }

    engine = os.environ.get("DB_ENGINE", "sqlite").strip().lower()
    if engine in {"postgres", "postgresql"}:
        config = {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "cybersafe"),
            "USER": os.environ.get("POSTGRES_USER", "postgres"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
            "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": conn_max_age,
            "CONN_HEALTH_CHECKS": True,
        }
        sslmode = os.environ.get("POSTGRES_SSLMODE", "").strip()
        if sslmode:
            config["OPTIONS"] = {"sslmode": sslmode}
        return config

    return {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }


DATABASES = {"default": _build_database_config()}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage.CompressedManifestStaticFilesStorage"
            if not DEBUG
            else "django.contrib.staticfiles.storage.StaticFilesStorage"
        ),
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"
LOGOUT_REDIRECT_URL = "home"

SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = False  # Read cleanly by same-origin fetch() for CSRF header
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = _env_bool("DJANGO_SESSION_COOKIE_SECURE", True)
    CSRF_COOKIE_SECURE = _env_bool("DJANGO_CSRF_COOKIE_SECURE", True)
    SECURE_SSL_REDIRECT = _env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
    SECURE_REDIRECT_EXEMPT = [r"^api/health/?$"]
    SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_SECURE_HSTS_SECONDS", "3600"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = _env_bool("DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS", True)
    SECURE_HSTS_PRELOAD = _env_bool("DJANGO_SECURE_HSTS_PRELOAD", False)

# CyberSafe platform thresholds
QUIZ_PASS_PERCENTAGE = 70

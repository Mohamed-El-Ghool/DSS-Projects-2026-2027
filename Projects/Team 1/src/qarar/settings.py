"""Qarar 3l-Captin (FTIDSS) - Django settings.
Default database: SQL Server (FTIDSS_DB). Set FTIDSS_USE_SQLITE=1 for the no-SQL-Server demo mode."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-change-me-in-production")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["*"] if DEBUG else ["localhost", "127.0.0.1"]

INSTALLED_APPS = [
    "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
    "django.contrib.messages", "django.contrib.staticfiles", "core",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "qarar.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [], "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.debug", "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth", "django.contrib.messages.context_processors.messages",
        "core.context.roles",
    ]},
}]
WSGI_APPLICATION = "qarar.wsgi.application"

if os.environ.get("FTIDSS_USE_SQLITE") == "1":
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "demo.sqlite3"}}
else:
    _opts = {"driver": os.environ.get("FTIDSS_ODBC_DRIVER", "ODBC Driver 17 for SQL Server")}
    _user = os.environ.get("FTIDSS_USER", "")
    if not _user:   # Windows authentication
        _opts["extra_params"] = "Trusted_Connection=yes;TrustServerCertificate=yes"
    else:
        _opts["extra_params"] = "TrustServerCertificate=yes"
    DATABASES = {"default": {
        "ENGINE": "mssql",
        "NAME": os.environ.get("FTIDSS_DB", "FTIDSS_DB"),
        "HOST": os.environ.get("FTIDSS_HOST", "localhost"),
        "USER": _user, "PASSWORD": os.environ.get("FTIDSS_PASSWORD", ""),
        "OPTIONS": _opts,
    }}

AUTH_PASSWORD_VALIDATORS = []
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "login"
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Cairo"
USE_I18N = False
USE_TZ = False
STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

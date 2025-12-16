"""
Django settings for riseup project.
"""

from pathlib import Path
from datetime import timedelta
import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-p=4%n$c&-mzp6k)2$=#0ug16-=e)e2$g2efysdy1$7n@0g@wko'
DEBUG = True
ALLOWED_HOSTS = ["*"]  # devda hamma joydan ruxsat beramiz

# ==========================================================
#  DJANGO APPS
# ==========================================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Third-party
    'rest_framework',
    'corsheaders',
    # Local apps
    'core.apps.CoreConfig',
]

# ==========================================================
#  MIDDLEWARE
# ==========================================================
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # bu juda muhim!
    'django.middleware.common.CommonMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'core.middleware.DailyBonusMiddleware',  # Daily bonus middleware
]

ROOT_URLCONF = 'riseup.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'riseup.wsgi.application'

# ==========================================================
#  DATABASE
# ==========================================================
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "postgres",
        "USER": "postgres.owsaijcchqlifdmdtign",
        "PASSWORD": "Riseup_2025",
        "HOST": "aws-1-ap-southeast-1.pooler.supabase.com",
        "PORT": "6543",
        "OPTIONS": {
            "sslmode": "require",
            "connect_timeout": 10,
        },
        "CONN_MAX_AGE": 60, 
    }
}

# ==========================================================
#  PASSWORD VALIDATORS
# ==========================================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ==========================================================
#  LANGUAGE / TIMEZONE
# ==========================================================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
USE_TZ = True

# ==========================================================
#  STATIC FILES
# ==========================================================
STATIC_URL = 'static/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==========================================================
#  DJANGO REST FRAMEWORK
# ==========================================================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}

# ==========================================================
#  CORS (Frontend bilan aloqa uchun)
# ==========================================================
CORS_ALLOW_ALL_ORIGINS = True
# yoki xavfsiz variant (agar front 5500 portda ishlasa)
# CORS_ALLOWED_ORIGINS = ["http://127.0.0.1:5500"]

# ==========================================================
#  SIMPLE JWT CONFIG (Token muddati)
# ==========================================================
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'AUTH_HEADER_TYPES': ('Bearer',),
}

USE_TZ = True
TIME_ZONE = "Asia/Tashkent"

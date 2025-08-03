from pathlib import Path
from datetime import timedelta
import os
from dotenv import load_dotenv

load_dotenv()  # loads environment variables from .env

BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-h-j$u2h0*h(33zl#w++gnn6x0%-95vv^1&d+-itm&5($pkmu4w'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'invitation_system',
    'permissions',
    'auth_services',
    'services_circuit_breaker',
]

MIDDLEWARE = [
    'services_circuit_breaker.middleware.ExternalServiceCircuitBreakerMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'utils.middleware.TraceIDMiddleware',
]

ROOT_URLCONF = 'multi_tenant_platform.urls'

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

WSGI_APPLICATION = 'multi_tenant_platform.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = 'static/'

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'invitation_system.CustomUser'

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',          
        'rest_framework.renderers.BrowsableAPIRenderer',
    ],
}


# Use the console backend for emails

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
EMAIL_HOST = "localhost"
EMAIL_PORT = 1025
DEFAULT_FROM_EMAIL = "no-reply@yourdomain.com"

SITE_URL = "http://127.0.0.1:8000" 


REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}


SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),  # Set the access token to expire in 15 minutes
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),     # Set the refresh token to expire in 7 days
}


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,

    'formatters': {
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(asctime)s %(levelname)s %(name)s %(message)s %(trace_id)s %(service)s',
        },
        'simple': {
            'format': 'timestamp=%(asctime)s level=%(levelname)s logger=%(name)s msg="%(message)s"'
        },
    },

    'filters': {
        'context_filter': {
            '()': 'utils.logging_filters.TraceIDLogFilter',
        },
    },

    'handlers': {
        'app_file': {
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'app.log'),
            'formatter': 'json',
            'filters': ['context_filter'],  # Apply only to logs with valid service context
        },
        'circuit_breaker_file': {
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'circuit_breaker.log'),
            'formatter': 'simple',  # No filters, no trace_id injection
        },
    },

    'loggers': {
        # Main services with structured logs
        'auth_services': {
            'handlers': ['app_file'],
            'level': 'INFO',
            'propagate': False,
        },
        'invitation_services': {
            'handlers': ['app_file'],
            'level': 'INFO',
            'propagate': False,
        },

        # Circuit breaker logs go to a separate file with no context
        'service_circuit_breaker': {
            'handlers': ['circuit_breaker_file'],
            'level': 'INFO',
            'propagate': False,
        },

        # Optional: silence or customize root
        'django.request': {
            'handlers': ['app_file'],
            'level': 'WARNING',
            'propagate': False,
        },
    }
}


# mock endpoints for testing of stripe API's circuit breaker
CIRCUIT_BREAKER_MONITORED_ENDPOINTS = {
    "/api/circuit-breaker/charge/": "billing",
}

CIRCUIT_BREAKER_FAILURE_THRESHOLD = 3
CIRCUIT_BREAKER_TIME_WINDOW_SECONDS = 60
CIRCUIT_BREAKER_OPEN_SECONDS = 120


CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "unique-snowflake",
    }
}




STRIPE_SECRET_KEY = os.getenv("STRIPE_API_KEY")
if not STRIPE_SECRET_KEY:
    raise Exception("STRIPE_API_KEY environment variable not set!")

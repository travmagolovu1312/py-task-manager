from .base import *


DEBUG = False

ALLOWED_HOSTS = ['127.0.0.1', 'localhost']



# Database
# https://docs.djangoproject.com/en/6.1/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["POSTGERS_DB"],
        "USER": os.environ["POSTGRES_USER"],
        "PASSWORD": os.environ["POSTGERS_PASSWORD"],
        "HOST": os.environ["POSTGRES_HOST"],
        "PORT": int(os.environ["POSTGERS_DB_PORT"]),
        "OPTIONS": {
            "sslmode": "require",
        },
    }
}

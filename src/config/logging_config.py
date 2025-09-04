import logging.config
import os

from config import settings

os.makedirs(settings.LOG_DIRECTORY, exist_ok=True)

def init():
  logging.config.dictConfig({
    'version': 1,
    'disable_existing_loggers': False,
    "formatters": {
      "default": {
        "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
      },
    },
    "handlers": {
      "console": {
        "class": "logging.StreamHandler",
        "formatter": "default",
        "stream": "ext://sys.stdout",
      },
      "file": {
        "class": "logging.handlers.TimedRotatingFileHandler",
        "formatter": "default",
        "filename": os.path.join(settings.LOG_DIRECTORY, "app.log"),
        "when": "midnight",
        "interval": 1,
        "backupCount": 7,
        "encoding": "utf-8",
      },
    },
    "root": {
      "handlers": ["console", "file"],
      "level": "DEBUG" if settings.DEVELOPMENT_MODE else "INFO",
    },
  })
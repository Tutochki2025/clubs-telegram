from bot import run_bot
from config import logging_config
import logging

logging_config.init()
logger = logging.getLogger(__name__)

if __name__ == "__main__":
  run_bot()

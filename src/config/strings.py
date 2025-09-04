import os
import json5
from config import settings


with open(os.path.join(settings.RES_DIRECTORY, "strings.json5"), encoding="UTF-8") as f:
  messages = json5.load(f)
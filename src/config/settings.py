import os


# Constants
LOG_DIRECTORY = os.path.join(os.getcwd(), "..", "logs")
RES_DIRECTORY = os.path.join(os.getcwd(), "..", "resources")


# Environmental variables
DEVELOPMENT_MODE = os.getenv("ENVIRON") == "DEV"

BOT_TOKEN = os.getenv("BOT_TOKEN")

# OPENAI_TOKEN = os.getenv("OPENAI_TOKEN")
# BASE_URL = os.getenv("BASE_URL")

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME")

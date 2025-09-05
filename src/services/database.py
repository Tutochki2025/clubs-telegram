from motor.motor_asyncio import AsyncIOMotorClient
from config import settings

_client = AsyncIOMotorClient(settings.MONGO_URI)
_db = _client[settings.MONGO_DB_NAME]

def get_db():
  return _db


def get_clubs_col():
  return get_db()["clubs"]


def get_admins_col():
  return get_db()["admins"]


def get_requests_col():
  return get_db()["requests"]


def get_tokens_col():
  return get_db()["tokens"]


def get_events_col():
  return get_db()["events"]
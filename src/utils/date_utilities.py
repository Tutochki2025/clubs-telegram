from datetime import datetime
import zoneinfo

from config.strings import messages


tz = zoneinfo.ZoneInfo("Asia/Yekaterinburg")


def format_unix_timestamp(unix):
  dt = datetime.fromtimestamp(unix, tz=tz)
  day = dt.day
  month = messages[_named_month(dt.month)]
  year = dt.year
  hour = dt.hour
  minute = dt.minute

  return f"{day:02d} {month} {year}, {hour:02d}:{minute:02d}"


def to_unix_timestamp(text):
  dt = datetime.strptime(text, "%d.%m.%Y %H:%M")
  dt = datetime(dt.year, dt.month, dt.day, dt.hour, dt.minute, tzinfo=tz)
  return int(dt.timestamp())


def now():
  return int(datetime.now(tz=tz).timestamp())


def _named_month(month):
  match month:
    case 1: return "january"
    case 2: return "february"
    case 3: return "march"
    case 4: return "april"
    case 5: return "may"
    case 6: return "june"
    case 7: return "july"
    case 8: return "august"
    case 9: return "september"
    case 10: return "october"
    case 11: return "november"
    case 12: return "december"
  return None
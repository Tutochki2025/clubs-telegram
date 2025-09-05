import uuid
from dataclasses import dataclass

from services.database import get_events_col


@dataclass
class Event:
  id: str
  date: int
  name: str
  description: str
  club_key: str

events = {}
async def init_events():
  async for event in get_events_col().find({}):
    event_id = event["id"]
    events[event_id] = Event(
      id=event_id,
      date=event["date"],
      name=event["name"],
      description=event["description"],
      club_key=event["club_key"]
    )


def find_events(club_key: str):
  return [event for _, event in events.items() if event.club_key == club_key]


async def add_event(date: int, name: str, description: str, club_key: str):
  if any(event for _, event in events.items() if event.club_key == club_key and event.date == date and event.name == name):
    return False

  event_id = str(uuid.uuid4())
  events[event_id] = Event(event_id, date, name, description, club_key)

  await get_events_col().insert_one({
    "id": event_id,
    "date": date,
    "name": name,
    "description": description,
    "club_key": club_key
  })

  return True


async def remove_event(event_id: str):
  if event_id not in events:
    return False

  events.pop(event_id)
  await get_events_col().delete_one({ "id": event_id })

  return True

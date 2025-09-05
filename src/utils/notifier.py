from telegram.ext import ContextTypes

from config.clubs import clubs
from config.strings import messages
from services import events
from utils import date_utilities
from utils.date_utilities import format_unix_timestamp

THRESHOLDS = [
  7 * 24 * 60 * 60,
  3 * 24 * 60 * 60,
  1 * 24 * 60 * 60,
  6 * 60 * 60,
  30 * 60,
  0
]

# THRESHOLDS and MAPPING are separate because
# I'm writing this during an all-nighter at 7 AM
MAPPING = {
  7*24*60*60: "7d",
  3*24*60*60: "3d",
  1*24*60*60: "1d",
  6*60*60: "6h",
  30*60: "30m",
  0: "started"
}

TOLERANCE = 60

notified_already = set()


async def event_notifier(ctx: ContextTypes.DEFAULT_TYPE):
  monitored = [key for key, club in clubs.items() if club.monitored_by]
  target_events = [event for club_key in monitored for event in events.find_events(club_key)]

  now = date_utilities.now()

  for event in target_events:
    rem = event.date - now
    for threshold in THRESHOLDS:
      if abs(rem - threshold) > TOLERANCE:
        continue

      for monitoring_user in clubs[event.club_key].monitored_by:
        key = (event.id, threshold, monitoring_user)
        if key in notified_already:
          continue

        notified_already.add(key)
        await ctx.bot.send_message(
          chat_id=monitoring_user,
          text=messages[MAPPING[threshold]].format(event=event.name, date=format_unix_timestamp(event.date))
        )

        if threshold == 0:
          await events.remove_event(event.id)
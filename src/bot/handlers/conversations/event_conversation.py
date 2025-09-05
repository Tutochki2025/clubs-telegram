from telegram import Update
from telegram.ext import ContextTypes, ApplicationHandlerStop, ConversationHandler

from config.strings import messages
from services import events
from utils.date_utilities import to_unix_timestamp, now, format_unix_timestamp

WAITING_FOR_USER_INPUT_EVENTS = 20
WAITING_FOR_NAME_EVENTS = 21
WAITING_FOR_DESCRIPTION_EVENTS = 22


async def handle_user_input_events(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  try:
    date = to_unix_timestamp(update.effective_message.text)
  except ValueError:
    date = None

  if not date or date < now():
    await update.effective_message.reply_text(messages["specify-proper-date"])
    raise ApplicationHandlerStop

  ctx.user_data["adding_event"]["date"] = date

  await update.effective_message.reply_text(messages["send-event-name"])
  return WAITING_FOR_NAME_EVENTS


async def handle_name_events(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  name = update.effective_message.text

  intermediate = ctx.user_data["adding_event"]
  if any(event for _, event in events.events.items() \
         if event.club_key == intermediate["club"] and \
            event.date == intermediate["date"] and \
            event.name == name):
    await update.effective_message.reply_text(messages["event-exists"])
    return WAITING_FOR_NAME_EVENTS

  ctx.user_data["adding_event"]["name"] = name

  await update.effective_message.reply_text(messages["send-event-description"])
  return WAITING_FOR_DESCRIPTION_EVENTS


async def handle_description_events(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  ctx.user_data["adding_event"]["description"] = update.effective_message.text

  result = ctx.user_data["adding_event"]
  date = result["date"]
  name = result["name"]
  description = result["description"]
  club_key = result["club"]

  if not await events.add_event(
    date=date,
    name=name,
    description=description,
    club_key=club_key
  ):
    await update.effective_message.reply_text(messages["event-exists"])
    return WAITING_FOR_NAME_EVENTS

  await update.effective_message.reply_text(messages["event-added"].format(
    name=name, date=format_unix_timestamp(date))
  )

  return ConversationHandler.END

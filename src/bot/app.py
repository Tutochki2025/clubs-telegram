import asyncio
import zoneinfo

from mongopersistence import MongoPersistence
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ConversationHandler, Defaults

from bot.handlers import commands, callbacks
from config import settings
from config.clubs import init_clubs
from services.events import init_events
from services.tokens import init_tokens
from utils.notifier import event_notifier


def run_bot():
  async def init():
    await init_clubs()
    await init_tokens()
    await init_events()

  asyncio.get_event_loop().run_until_complete(init())

  builder = Application.builder().token(settings.BOT_TOKEN)

  builder.persistence(
    MongoPersistence(
      mongo_url=settings.MONGO_URI,
      db_name=settings.MONGO_DB_NAME,
      name_col_bot_data="bot-data",
      name_col_user_data="user-data",
      name_col_chat_data="chat-data",
      name_col_conversations_data="conversation-data",
      load_on_flush=False,
    )
  )

  builder.defaults(Defaults(
    tzinfo=zoneinfo.ZoneInfo("Asia/Yekaterinburg")
  ))

  app = builder.build()

  callback_query_handler = CallbackQueryHandler(callbacks.callback_handler)

  for name, cmd in {
    "start": commands.start,
    "admin": commands.admin_inst,
    "addcode": commands.add_code,
    "listrequests": commands.list_requests
  }.items():
    app.add_handler(CommandHandler(name, cmd))

  app.add_handler(ConversationHandler(
    entry_points=[callback_query_handler],
    fallbacks=[],
    states=callbacks.states,
  ))

  job_queue = app.job_queue
  job_queue.run_repeating(event_notifier, interval=30, first=0)

  app.run_polling()

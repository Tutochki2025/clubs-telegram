import asyncio

from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ConversationHandler

from mongopersistence import MongoPersistence

from bot.handlers import commands, callbacks
from config import settings
from config.clubs import init_clubs


def run_bot():
  asyncio.get_event_loop().run_until_complete(init_clubs())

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

  app = builder.build()

  callback_query_handler = CallbackQueryHandler(callbacks.callback_handler)
  app.add_handler(CommandHandler("start", commands.start))
  #app.add_handler(callback_query_handler)

  app.add_handler(ConversationHandler(
    entry_points=[callback_query_handler],
    fallbacks=[],
    states=callbacks.choose_interest_states,
  ))

  app.run_polling()

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from bot.keyboards import clubs_keyboard
from config.clubs import clubs
from config.strings import messages

WAITING_FOR_USER_INPUT_CLUBS = 10


async def handle_user_input_clubs(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  # msg = update.effective_message.text
  # target_clubs = find_matching(msg)
  target_clubs = [key for key in clubs.keys()]

  ctx.user_data["latest_clubs"] = target_clubs

  if target_clubs:
    await update.effective_message.reply_text(
      messages["clubs"],
      reply_markup=clubs_keyboard(target_clubs)
    )
    return ConversationHandler.END

  return WAITING_FOR_USER_INPUT_CLUBS

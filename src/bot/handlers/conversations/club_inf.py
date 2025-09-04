from telegram import Update
from telegram.ext import MessageHandler, filters, ContextTypes, ConversationHandler

from bot.keyboards import clubs_keyboard
from config.clubs import clubs
from config.strings import messages

WAITING_FOR_USER_INPUT = 10


async def handle_user_input(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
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

  return WAITING_FOR_USER_INPUT


choose_interest_states = {
  WAITING_FOR_USER_INPUT: [MessageHandler(
    # filters.TEXT & filters.ChatType.PRIVATE & (~filters.COMMAND),
    filters.ALL,
    handle_user_input
  )]
}

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from bot.keyboards import clubs_keyboard, return_to_moderate_keyboard
from config.clubs import clubs
from config.strings import messages

WAITING_FOR_NEW_LEADER = 102


async def handle_new_leader(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  club_key = ctx.user_data["changing_club"]
  club = clubs[club_key]

  new_leader = update.effective_message.text
  await club.change_leader(new_leader)
  await update.effective_message.reply_text(
    messages["leader-changed"],
    reply_markup=return_to_moderate_keyboard()
  )

  return ConversationHandler.END
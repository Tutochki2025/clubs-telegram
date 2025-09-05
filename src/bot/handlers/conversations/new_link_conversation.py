from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from bot.keyboards import return_to_moderate_keyboard
from config.clubs import clubs
from config.strings import messages

WAITING_FOR_NEW_LINK = 104


async def handle_new_link(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  club_key = ctx.user_data["changing_club"]
  club = clubs[club_key]

  new_link = update.effective_message.text
  await club.change_link(new_link)
  await update.effective_message.reply_text(
    messages["link-changed"],
    reply_markup=return_to_moderate_keyboard()
  )

  return ConversationHandler.END
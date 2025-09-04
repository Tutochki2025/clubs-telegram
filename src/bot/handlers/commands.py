from telegram import Update
# from telegram.constants import ChatAction
from telegram.ext import ContextTypes, ApplicationHandlerStop

from bot.keyboards import start_keyboard
from config.strings import messages


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  # await ctx.bot.send_chat_action(update.effective_chat.id, ChatAction.TYPING)
  await update.effective_message.reply_text(
    messages["intro"],
    reply_markup=start_keyboard(ctx)
  )


async def admin_auth(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  if not ctx.args:
    await update.effective_message.reply_text(messages["no-passkey"])
    raise ApplicationHandlerStop

  passkey = ctx.args[0]


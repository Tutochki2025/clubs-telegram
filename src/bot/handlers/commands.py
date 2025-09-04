from telegram import Update
# from telegram.constants import ChatAction
from telegram.ext import ContextTypes, ApplicationHandlerStop

from bot.keyboards import start_keyboard, request_syntax_keyboard
from config.clubs import clubs
from config.strings import messages
from services import hasher, tokens
from services.database import get_admins_col, get_requests_col


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  # await ctx.bot.send_chat_action(update.effective_chat.id, ChatAction.TYPING)
  await update.effective_message.reply_text(
    messages["intro"],
    reply_markup=start_keyboard(ctx)
  )


async def admin_inst(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  if ctx.user_data.get("admin", False):
    await update.effective_message.reply_text(messages["already-admin"])
    raise ApplicationHandlerStop

  if not ctx.args:
    await update.effective_message.reply_text(messages["no-passkey"])
    raise ApplicationHandlerStop

  passkey = ctx.args[0]

  print(f"Tokens: {tokens.tokens}")
  for token in tokens.tokens:
    print(f"Verifying {token} against {passkey}")
    if hasher.verify(token, passkey):
      await update.effective_message.reply_text(messages["now-admin"])
      await get_admins_col().insert_one({ "id": update.effective_user.id })
      await tokens.revoke_hashed_token(token)

      ctx.user_data["admin"] = True
      return

  await update.effective_message.reply_text(messages["bad-passkey"])
  raise ApplicationHandlerStop


async def add_code(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  if not ctx.user_data.get("admin", False):
    await update.effective_message.reply_text(messages["not-admin"])
    raise ApplicationHandlerStop

  if not ctx.args:
    await update.effective_message.reply_text(messages["no-code"])
    raise ApplicationHandlerStop

  token = ctx.args[0]
  if not await tokens.add_token(token):
    await update.effective_message.reply_text(messages["code-exists"])
    raise ApplicationHandlerStop

  await update.effective_message.reply_text(messages["code-added"].format(code=token))


async def list_requests(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  if not ctx.user_data.get("admin", False):
    await update.effective_message.reply_text(messages["not-admin"])
    raise ApplicationHandlerStop

  await update.effective_message.reply_text(messages["requests-header"])

  async for request in get_requests_col().find({}):
    user_id = request["user"]["id"]
    user_url = request["user"]["url"]
    user_name = request["user"]["name"]
    club_key = request["club_key"]

    club = clubs[club_key]
    if not club:
      continue

    await update.effective_message.reply_text(
      messages["request-syntax"].format(
        name=user_name,
        club=club.name
      ),
      reply_markup=request_syntax_keyboard(user_url, user_id, user_name, club_key)
    )

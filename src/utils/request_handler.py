from telegram import InlineKeyboardMarkup, InlineKeyboardButton, User
from telegram.ext import ContextTypes

from config.strings import messages
from services.database import get_admins_col, get_requests_col


async def notify_about_claim_request(url: str, user_name: str, club_name: str, ctx: ContextTypes.DEFAULT_TYPE):
  async for admin in get_admins_col():
    await ctx.bot.send_message(
      chat_id=admin["id"],
      text=messages["claim-notification"].format(name=user_name, club=club_name),
      reply_markup=InlineKeyboardMarkup([[
        InlineKeyboardButton(messages["claim-contact"], url=url)
      ]])
    )


async def save_request(user: User, club_key: str):
  await get_requests_col().insert_one({
    "user": {
      "id": user.id,
      "name": user.full_name
    },
    "club_key": club_key
  })


async def has_request(user: User, club_key: str):
  return await get_requests_col().find_one(
    { "user.id": user.id, "club_key": club_key }
  ) is not None
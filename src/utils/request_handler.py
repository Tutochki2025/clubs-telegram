from telegram import User
from telegram.ext import ContextTypes

from bot.keyboards import request_syntax_keyboard
from config.strings import messages
from services.database import get_admins_col, get_requests_col

ACCEPT_REQUEST = "accept-request"
DECLINE_REQUEST = "decline-request"


async def notify_about_claim_request(url: str, user_id: int, user_name: str, club_key, club_name: str, ctx: ContextTypes.DEFAULT_TYPE):
  async for admin in get_admins_col().find({}):
    await ctx.bot.send_message(
      chat_id=admin["id"],
      text=messages["claim-notification"].format(name=user_name, club=club_name),
      reply_markup=request_syntax_keyboard(url, user_id, user_name, club_key)
    )


async def save_request(user: User, club_key: str):
  await get_requests_col().insert_one({
    "user": {
      "id": user.id,
      "url": user.link,
      "name": user.full_name
    },
    "club_key": club_key
  })


async def has_request(user: User, club_key: str):
  return await get_requests_col().find_one({ "user.id": user.id, "club_key": club_key }) is not None
from telegram import CallbackQuery
from telegram.ext import ApplicationHandlerStop

import config
from bot.keyboards import START_KEYBOARD_CLUB, BACK_TO_CLUBS, start_keyboard, \
  BACK_TO_MENU, START_KEYBOARD_EVENTS, START_KEYBOARD_EXISTING, back_to_clubs_or_claim, yes_no_claim_keyboard, \
  CLUB_PAGE, CLUB_INFO, CLAIM_CLUB, CLAIM_CONFIRM, RETURN_TO_CLUB
from config.clubs import clubs
from utils import request_handler
from .conversations import *


# from config.clubs import find_matching


async def callback_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  query = update.callback_query
  await query.answer()

  data = query.data

  if data == START_KEYBOARD_CLUB:
    # await _handle_start_keyboard(query)
    await update.effective_message.reply_text(messages["speak"])
    return WAITING_FOR_USER_INPUT

  elif data == START_KEYBOARD_EVENTS:
    ...
  elif data == START_KEYBOARD_EXISTING:
    await _handle_start_keyboard(query, ctx)

  elif data.startswith(CLUB_PAGE): await _handle_clubs_keyboard(query, ctx)
  elif data.startswith(CLUB_INFO): await _handle_club_info(query)

  elif data == BACK_TO_MENU: await _handle_back_to_menu(query, ctx)
  elif data == BACK_TO_CLUBS: await _handle_start_keyboard(query, ctx)

  elif data.startswith(CLAIM_CLUB): await _handle_claim(query)
  elif data.startswith(CLAIM_CONFIRM): await _handle_claim_confirm(query, ctx)
  elif data.startswith(RETURN_TO_CLUB): await _handle_club_info(query)

  #elif data.startswith(ACCEPT_REQUEST): await _handle_accept_request(query)
  #elif data.startswith(DECLINE_REQUEST): await _handle_decline_request(query)

  return ConversationHandler.END


async def _handle_start_keyboard(query: CallbackQuery, ctx: ContextTypes.DEFAULT_TYPE):
  page = ctx.user_data.get("club_page", 0)
  target_clubs = ctx.user_data.get("latest_clubs", config.clubs)

  await query.edit_message_text(
    messages["clubs"],
    reply_markup=clubs_keyboard(target_clubs, page)
  )


async def _handle_clubs_keyboard(query: CallbackQuery, ctx: ContextTypes.DEFAULT_TYPE):
  page = int(query.data.split(" ")[1])
  target_clubs = ctx.user_data.get("latest_clubs", config.clubs)

  await query.edit_message_text(
    messages["clubs"],
    reply_markup=clubs_keyboard(target_clubs, page)
  )

  ctx.user_data["club_page"] = page


async def _handle_club_info(query: CallbackQuery):
  club = clubs[query.data.split(" ")[1]]
  club_key = [key for key, it in clubs.items() if it.name == club.name][0]

  await query.edit_message_text(
    messages["club-info"].format(
      name=club.name,
      leader=club.leader,
      description=club.description,
      link=club.link
    ),
    reply_markup=back_to_clubs_or_claim(club_key)
  )


async def _handle_back_to_menu(query: CallbackQuery, ctx: ContextTypes.DEFAULT_TYPE):
  await query.edit_message_text(
    messages["intro"],
    reply_markup=start_keyboard(ctx)
  )


async def _handle_claim(query: CallbackQuery):
  club_key = query.data.split(" ")[1]

  user = query.from_user
  if await request_handler.has_request(user, club_key):
    await query.edit_message_text(
      messages["has-claim"],
      reply_markup=back_to_clubs_or_claim(None)
    )
    raise ApplicationHandlerStop

  await query.edit_message_text(
    messages["claim-warning"],
    reply_markup=yes_no_claim_keyboard(club_key)
  )


async def _handle_claim_confirm(query: CallbackQuery, ctx: ContextTypes.DEFAULT_TYPE):
  club_key = query.data.split(" ")[1]
  club = clubs[club_key]

  user = query.from_user

  await request_handler.notify_about_claim_request(
    url=user.link, user_id=user.id, user_name=user.full_name,
    club_name=club.name, club_key=club_key, ctx=ctx
  )
  await request_handler.save_request(user, club_key)

  await query.edit_message_text(
    messages["requested-claim"].format(club=club.name),
    reply_markup=back_to_clubs_or_claim(None)
  )
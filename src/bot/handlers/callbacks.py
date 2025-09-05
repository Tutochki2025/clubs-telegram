from telegram import CallbackQuery

import config
from bot.keyboards import START_KEYBOARD_CLUB, BACK_TO_CLUBS, start_keyboard, \
  BACK_TO_MENU, START_KEYBOARD_EVENTS, START_KEYBOARD_EXISTING, back_to_clubs_or_claim, yes_no_claim_keyboard, \
  CLUB_PAGE, CLUB_INFO, CLAIM_CLUB, CLAIM_CONFIRM, RETURN_TO_CLUB, START_KEYBOARD_MODERATE, select_club_keyboard, \
  MODERATE_CLUB, moderate_club_keyboard, VIEW_EVENTS, CHANGE_INFORMATION, BACK_TO_MODERATE, events_keyboard, \
  LIST_EVENTS, delete_event_keyboard, DELETE_EVENT, CONFIRM_DELETE_EVENT, BACK_TO_EVENT, \
  delete_event_confirmation_keyboard, ADD_EVENT, MONITOR, STOP_MONITORING, change_keyboard, CHANGE_CLUB, \
  callback_constants, back_to_menu_keyboard
from config.clubs import clubs
from services.database import get_requests_col
from utils import request_handler
from utils.request_handler import ACCEPT_REQUEST, DECLINE_REQUEST
from .conversations import *
from .conversations.new_name_conversation import WAITING_FOR_NEW_NAME


# from config.clubs import find_matching


async def callback_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
  query = update.callback_query
  await query.answer()

  data = query.data

  if data.startswith(START_KEYBOARD_CLUB):
    await update.effective_message.reply_text(messages["speak"])
    return WAITING_FOR_USER_INPUT_CLUBS

  elif data.startswith(START_KEYBOARD_EVENTS): await _handle_view_monitored_events(query, update)
  elif data.startswith(START_KEYBOARD_EXISTING): await _handle_start_keyboard(query, ctx)
  elif data.startswith(START_KEYBOARD_MODERATE): await _handle_moderate_clubs(query)

  elif data.startswith(CLUB_PAGE): await _handle_clubs_keyboard(query, ctx)
  elif data.startswith(CLUB_INFO): await _handle_club_info(query)

  elif data.startswith(BACK_TO_MENU): await _handle_back_to_menu(query, ctx)
  elif data.startswith(BACK_TO_CLUBS): await _handle_start_keyboard(query, ctx)

  elif data.startswith(CLAIM_CLUB): await _handle_claim(query)
  elif data.startswith(CLAIM_CONFIRM): await _handle_claim_confirm(query, ctx)
  elif data.startswith(RETURN_TO_CLUB): await _handle_club_info(query)

  elif data.startswith(ACCEPT_REQUEST): await _handle_accept_request(query, ctx)
  elif data.startswith(DECLINE_REQUEST): await _handle_decline_request(query, ctx)

  elif data.startswith(MONITOR): await _handle_monitor(query)
  elif data.startswith(STOP_MONITORING): await _handle_stop_monitoring(query)

  elif data.startswith(MODERATE_CLUB): await _handle_moderate(query)

  elif data.startswith(VIEW_EVENTS): await _handle_events(query)
  elif data.startswith(CHANGE_INFORMATION): await _handle_change_info(query)
  elif data.startswith(BACK_TO_MODERATE): await _handle_moderate_clubs(query)

  elif data.startswith(CHANGE_CLUB):
    target, club_key = query.data.split(" ")
    await update.effective_message.reply_text(messages["input-new-value"])

    ctx.user_data["changing_club"] = club_key

    match target:
      case callback_constants.CHANGE_CLUB_NAME: return WAITING_FOR_NEW_NAME
      case callback_constants.CHANGE_CLUB_LEADER: return WAITING_FOR_NEW_LEADER
      case callback_constants.CHANGE_CLUB_DESCRIPTION: return WAITING_FOR_NEW_DESCRIPTION
      case callback_constants.CHANGE_CLUB_LINK: return WAITING_FOR_NEW_LINK


  elif data.startswith(LIST_EVENTS): await _handle_view_events(query, update)

  elif data.startswith(DELETE_EVENT): await _handle_delete_event(query)
  elif data.startswith(CONFIRM_DELETE_EVENT): await _handle_confirm_delete_event(query)
  elif data.startswith(BACK_TO_EVENT): await _handle_back_to_event(query)

  elif data.startswith(ADD_EVENT):
    club_key = query.data.split(" ")[1]
    ctx.user_data["adding_event"] = { "club": club_key }

    await update.effective_message.reply_text(messages["send-event-date"])
    return WAITING_FOR_USER_INPUT_EVENTS

  return ConversationHandler.END


async def _handle_view_monitored_events(query: CallbackQuery, update: Update):
  monitoring = [key for key, club in clubs.items() if query.from_user.id in club.monitored_by]
  if not monitoring:
    await query.edit_message_text(
      messages["not-monitoring-anything"],
      reply_markup=back_to_menu_keyboard()
    )
    raise ApplicationHandlerStop

  target_events = [event for club_key in monitoring for event in events.find_events(club_key)]
  for event in target_events:
    await update.effective_message.reply_text(
      messages["list-events-syntax"].format(
        date=format_unix_timestamp(event.date),
        name=event.name,
        description=event.description
      )
    )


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
    reply_markup=back_to_clubs_or_claim(club_key, query.from_user.id)
  )


async def _handle_back_to_menu(query: CallbackQuery, ctx: ContextTypes.DEFAULT_TYPE):
  await query.edit_message_text(
    messages["intro"],
    reply_markup=start_keyboard(ctx, query.from_user.id)
  )


async def _handle_claim(query: CallbackQuery):
  club_key = query.data.split(" ")[1]

  user = query.from_user

  existing = await request_handler.find_request(user, club_key)
  if existing is not None:
    await query.edit_message_text(
      messages["claim-already-declined" if existing.get("declined", False) else "has-claim"],
      reply_markup=back_to_clubs_or_claim(None, user.id)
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
    reply_markup=back_to_clubs_or_claim(None, user.id)
  )


async def _handle_accept_request(query: CallbackQuery, ctx: ContextTypes.DEFAULT_TYPE):
  split = query.data.split(" ")
  user_id = int(split[1])
  club_key = split[2]
  user_name = " ".join(split[3:])

  club = clubs[club_key]

  await ctx.bot.send_message(
    chat_id=user_id,
    text=messages["your-request-accepted"].format(club=club.name)
  )

  await query.edit_message_text(messages["accepted-request"].format(
    name=user_name,
    club=club.name
  ))

  await club.update_owner(user_id)
  await get_requests_col().delete_one({ "user.id": user_id })


async def _handle_decline_request(query: CallbackQuery, ctx: ContextTypes.DEFAULT_TYPE):
  split = query.data.split(" ")
  user_id = int(split[1])
  club_key = split[2]
  user_name = " ".join(split[3:])

  club = clubs[club_key]

  await ctx.bot.send_message(
    chat_id=user_id,
    text=messages["your-request-declined"].format(club=club.name)
  )

  await query.edit_message_text(messages["declined-request"].format(
    name=user_name,
    club=club.name
  ))

  await get_requests_col().update_one({ "user.id": user_id }, { "$set": { "declined": True } })


async def _handle_monitor(query: CallbackQuery):
  club_key = query.data.split(" ")[1]
  club = clubs[club_key]

  await query.edit_message_text(
    (messages["started-monitoring"].format(club=club.name) if await club.start_monitoring(query.from_user.id)
     else messages["already-monitoring"]),
    reply_markup=back_to_clubs_or_claim(club_key, query.from_user.id))


async def _handle_stop_monitoring(query: CallbackQuery):
  club_key = query.data.split(" ")[1]
  club = clubs[club_key]

  await query.edit_message_text(
    (messages["stopped-monitoring"].format(club=club.name) if await club.stop_monitoring(query.from_user.id)
     else messages["not-monitoring"]),
    reply_markup=back_to_clubs_or_claim(club_key, query.from_user.id))


async def _handle_moderate_clubs(query: CallbackQuery):
  target_clubs = [club for _, club in clubs.items() if club.owner == query.from_user.id]
  if not target_clubs:
    await query.edit_message_text(messages["not-moderating"])
    raise ApplicationHandlerStop

  await query.edit_message_text(
    messages["select-club"],
    reply_markup=select_club_keyboard(target_clubs)
  )


async def _handle_moderate(query: CallbackQuery):
  club_key = query.data.split(" ")[1]

  await query.edit_message_text(
    messages["select-moderate-option"],
    reply_markup=moderate_club_keyboard(club_key)
  )


async def _handle_events(query: CallbackQuery):
  club_key = query.data.split(" ")[1]

  await query.edit_message_text(
    messages["select-events-option"],
    reply_markup=events_keyboard(club_key)
  )


async def _handle_change_info(query: CallbackQuery):
  club_key = query.data.split(" ")[1]

  await query.edit_message_text(
    messages["select-change-option"],
    reply_markup=change_keyboard(club_key)
  )


async def _handle_view_events(query: CallbackQuery, update: Update):
  club_key = query.data.split(" ")[1]

  target_events = events.find_events(club_key)
  if not target_events:
    await query.edit_message_text(
      messages["no-events"],
      reply_markup=moderate_club_keyboard(club_key)
    )
    raise ApplicationHandlerStop

  await query.edit_message_text(messages["list-events-header"])

  for event in target_events:
    date = format_unix_timestamp(event.date)

    await update.effective_chat.send_message(
      messages["list-events-syntax"].format(
        date=date,
        name=event.name,
        description=event.description
      ),
      reply_markup=delete_event_keyboard(event.id)
    )


async def _handle_delete_event(query: CallbackQuery):
  event_id = query.data.split(" ")[1]

  await query.edit_message_text(
    messages["are-you-sure-delete-event"],
    reply_markup=delete_event_confirmation_keyboard(event_id)
  )


async def _handle_confirm_delete_event(query: CallbackQuery):
  event_id = query.data.split(" ")[1]

  if not await events.remove_event(event_id):
    await query.edit_message_text(messages["no-such-event"])
    raise ApplicationHandlerStop

  await query.edit_message_text(messages["event-deleted"])


async def _handle_back_to_event(query: CallbackQuery):
  event_id = int(query.data.split(" ")[1])

  event = events.events.get(event_id, None)
  if not event:
    await query.edit_message_text(messages["no-such-event"])
    raise ApplicationHandlerStop

  date = format_unix_timestamp(event.date)

  await query.edit_message_text(
    messages["list-events-syntax"].format(
      date=date,
      name=event.name,
      description=event.description
    ),
    reply_markup=delete_event_keyboard(event.id)
  )

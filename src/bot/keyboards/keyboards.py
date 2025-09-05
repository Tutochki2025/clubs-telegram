import math

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from config.clubs import clubs
from config.strings import messages
from .callback_constants import *


def start_keyboard(ctx: ContextTypes.DEFAULT_TYPE, user_id: int):
  btns = [
    [InlineKeyboardButton(messages["interests"], callback_data=START_KEYBOARD_CLUB)],
    [InlineKeyboardButton(messages["events"], callback_data=START_KEYBOARD_EVENTS)]
  ]

  target_clubs = ctx.user_data.get("latest_clubs", None)
  if target_clubs:
    btns.append([InlineKeyboardButton(messages["view-existing"], callback_data=START_KEYBOARD_EXISTING)])

  is_moderator = any(club for _, club in clubs.items() if club.owner == user_id)
  if is_moderator:
    btns.append([InlineKeyboardButton(messages["moderate-clubs"], callback_data=START_KEYBOARD_MODERATE)])

  btns.append([InlineKeyboardButton("УрФУ-го", url="https://github.com/Tutochki2025/urfu-go/releases/download/build3-1/urfu-go-build-3-1.apk")])

  return InlineKeyboardMarkup(btns)


def clubs_keyboard(clubs_keys, page: int = 0):
  keyboard = []

  (start, finish) = (page * 5, page * 5 + 4)

  target_clubs = dict([(key, club) for key, club in clubs.items() if key in clubs_keys])

  total = len(target_clubs)
  pages = math.ceil(total / 5.0)

  prev_page = InlineKeyboardButton(messages["prev"], callback_data=f"{CLUB_PAGE} {page-1}")
  next_page = InlineKeyboardButton(messages["next"], callback_data=f"{CLUB_PAGE} {page+1}")

  pagination = []

  if page != 0:
    pagination.append(prev_page)

  pagination.append(InlineKeyboardButton(f"{page + 1} / {pages}", callback_data="why?"))

  if page < (pages - 1):
    pagination.append(next_page)

  final = finish + 1 if finish < total else total + 1
  for key, club in list(target_clubs.items())[start:final]:
    keyboard.append([InlineKeyboardButton(club.name, callback_data=f"{CLUB_INFO} {key}")])

  keyboard.append(pagination)
  keyboard.append([InlineKeyboardButton(messages["back-menu"], callback_data=BACK_TO_MENU)])
  return InlineKeyboardMarkup(keyboard)


def back_to_clubs_or_claim(club_key: str, ctx: ContextTypes.DEFAULT_TYPE):
  btns = [InlineKeyboardButton(messages["back-clubs"], callback_data=BACK_TO_CLUBS)]
  club = None if club_key not in clubs else clubs[club_key]

  if club and club.owner is None:
    btns.append(InlineKeyboardButton(messages["claim"], callback_data=f"{CLAIM_CLUB} {club_key}"))

  markup = [btns]

  if club:
    if club_key in ctx.user_data.get("monitoring", []):
      markup.append([InlineKeyboardButton(messages["monitor"], callback_data=f"{MONITOR} {club_key}")])
    else:
      markup.append([InlineKeyboardButton(messages["stop-monitoring"], callback_data=f"{STOP_MONITORING} {club_key}")])

  return InlineKeyboardMarkup(markup)


def back_to_menu():
  return InlineKeyboardMarkup([[InlineKeyboardButton(messages["back-menu"], callback_data=BACK_TO_MENU)]])


def yes_no_claim_keyboard(club_key):
  return InlineKeyboardMarkup([
    [InlineKeyboardButton(messages["yes"], callback_data=f"{CLAIM_CONFIRM} {club_key}")],
    [InlineKeyboardButton(messages["no"], callback_data=f"{RETURN_TO_CLUB} {club_key}")]
  ])


def request_syntax_keyboard(user_url: str, user_id: int, user_name: str, club_key: str):
  # late import
  from utils.request_handler import ACCEPT_REQUEST, DECLINE_REQUEST
  return InlineKeyboardMarkup([
    [InlineKeyboardButton(messages["claim-contact"], url=user_url)],
    [
      InlineKeyboardButton(messages["accept-request"], callback_data=f"{ACCEPT_REQUEST} {user_id} {club_key} {user_name}"),
      InlineKeyboardButton(messages["decline-request"], callback_data=f"{DECLINE_REQUEST} {user_id} {club_key} {user_name}")
    ]
  ])


def select_club_keyboard(target_clubs):
  btns = []
  for club in target_clubs:
    btns.append([InlineKeyboardButton(club.name, callback_data=f"{MODERATE_CLUB} {club.key}")])
  return InlineKeyboardMarkup(btns)


def moderate_club_keyboard(club_key):
  return InlineKeyboardMarkup([
    [InlineKeyboardButton(messages["view-events"], callback_data=f"{VIEW_EVENTS} {club_key}")],
    [InlineKeyboardButton(messages["change-information"], callback_data=f"{CHANGE_INFORMATION} {club_key}")],
    [InlineKeyboardButton(messages["back-to-moderate"], callback_data=f"{BACK_TO_MODERATE}")]
  ])


def return_to_moderate_keyboard():
  return InlineKeyboardMarkup([[
    InlineKeyboardButton(messages["back-to-moderate"], callback_data=f"{BACK_TO_MODERATE}")
  ]])


def change_keyboard(club_key):
  return InlineKeyboardMarkup([
    [InlineKeyboardButton(messages["club-name"], callback_data=f"{CHANGE_CLUB_NAME} {club_key}")],
    [InlineKeyboardButton(messages["club-leader"], callback_data=f"{CHANGE_CLUB_LEADER} {club_key}")],
    [InlineKeyboardButton(messages["club-description"], callback_data=f"{CHANGE_CLUB_DESCRIPTION} {club_key}")],
    [InlineKeyboardButton(messages["club-link"], callback_data=f"{CHANGE_CLUB_LINK} {club_key}")],
    [InlineKeyboardButton(messages["back-to-moderate"], callback_data=f"{BACK_TO_MODERATE}")],
  ])


def events_keyboard(club_key):
  return InlineKeyboardMarkup([[
    InlineKeyboardButton(messages["list-events"], callback_data=f"{LIST_EVENTS} {club_key}"),
    InlineKeyboardButton(messages["add-event"], callback_data=f"{ADD_EVENT} {club_key}")
  ]])


def delete_event_keyboard(event_id):
  return InlineKeyboardMarkup([[
    InlineKeyboardButton(messages["delete-event"], callback_data=f"{DELETE_EVENT} {event_id}")
  ]])


def delete_event_confirmation_keyboard(event_id):
  return InlineKeyboardMarkup([[
    InlineKeyboardButton(messages["yes"], callback_data=f"{CONFIRM_DELETE_EVENT} {event_id}"),
    InlineKeyboardButton(messages["no"], callback_data=f"{BACK_TO_EVENT} {event_id}")
  ]])
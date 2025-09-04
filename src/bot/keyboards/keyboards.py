import math

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from config.clubs import clubs
from config.strings import messages

START_KEYBOARD_CLUB = "club@sk"
START_KEYBOARD_EVENTS = "events@sk"
START_KEYBOARD_EXISTING="existing@sk"

BACK_TO_CLUBS = "clubs@back"
BACK_TO_MENU = "menu@back"

CLUB_PAGE = "club-page"
CLUB_INFO = "club-info"

CLAIM_CLUB = "claim-club"
CLAIM_CONFIRM = "claim-confirm"
RETURN_TO_CLUB = "return"


def start_keyboard(ctx: ContextTypes.DEFAULT_TYPE):
  btns = [
    [InlineKeyboardButton(messages["interests"], callback_data=START_KEYBOARD_CLUB)],
    [InlineKeyboardButton(messages["events"], callback_data=START_KEYBOARD_EVENTS)]
  ]

  target_clubs = ctx.user_data.get("latest_clubs", None)
  if target_clubs:
    btns.append([InlineKeyboardButton(messages["view-existing"], callback_data=START_KEYBOARD_EXISTING)])

  return InlineKeyboardMarkup(btns)


def clubs_keyboard(clubs_keys, page: int = 0):
  keyboard = []

  (start, finish) = (page * 5, page * 5 + 4)

  target_clubs = dict([(key, club) for key, club in clubs.items() if key in clubs_keys])

  total = len(target_clubs)
  pages = math.ceil(total / 5.0)

  prev_page = InlineKeyboardButton("⬅️", callback_data=f"{CLUB_PAGE} {page-1}")
  next_page = InlineKeyboardButton("➡️️", callback_data=f"{CLUB_PAGE} {page+1}")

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


def back_to_clubs_or_claim(club_key):
  markup = [InlineKeyboardButton(messages["back-clubs"], callback_data=BACK_TO_CLUBS)]
  club = None if club_key not in clubs else clubs[club_key]

  if club and not club.is_owned:
    markup.append(InlineKeyboardButton(messages["claim"], callback_data=f"{CLAIM_CLUB} {club_key}"))

  return InlineKeyboardMarkup([markup])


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
      InlineKeyboardButton(messages["accept-request"], callback_data=f"{ACCEPT_REQUEST} {user_id} {user_name} {club_key}"),
      InlineKeyboardButton(messages["decline-request"], callback_data=f"{DECLINE_REQUEST} {user_id} {user_name} {club_key}")
    ]
  ])
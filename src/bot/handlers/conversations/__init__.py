from telegram.ext import MessageHandler

from .club_conversation import *
from .event_conversation import *
from .filters import limited_filter
from .new_description_conversation import WAITING_FOR_NEW_DESCRIPTION, handle_new_description
from .new_leader_conversation import WAITING_FOR_NEW_LEADER, handle_new_leader
from .new_link_conversation import WAITING_FOR_NEW_LINK, handle_new_link
from .new_name_conversation import WAITING_FOR_NEW_NAME, handle_new_name

states = {
  WAITING_FOR_USER_INPUT_CLUBS: [MessageHandler(limited_filter, handle_user_input_clubs)],

  WAITING_FOR_USER_INPUT_EVENTS: [MessageHandler(limited_filter, handle_user_input_events)],
  WAITING_FOR_NAME_EVENTS: [MessageHandler(limited_filter, handle_name_events)],
  WAITING_FOR_DESCRIPTION_EVENTS: [MessageHandler(limited_filter, handle_description_events)],

  WAITING_FOR_NEW_NAME: [MessageHandler(limited_filter, handle_new_name)],
  WAITING_FOR_NEW_LEADER: [MessageHandler(limited_filter, handle_new_leader)],
  WAITING_FOR_NEW_DESCRIPTION: [MessageHandler(limited_filter, handle_new_description)],
  WAITING_FOR_NEW_LINK: [MessageHandler(limited_filter, handle_new_link)]
}
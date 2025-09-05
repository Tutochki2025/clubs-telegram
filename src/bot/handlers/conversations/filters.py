from telegram.ext import filters

limited_filter = filters.TEXT & filters.ChatType.PRIVATE & (~filters.COMMAND)
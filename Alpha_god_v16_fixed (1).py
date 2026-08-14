import asyncio
import json
import os
import random
import sys
import logging
import io
import time
import math
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Dict
import pytz

# --- TELEGRAM LIBRARIES ---
try:
    from telegram import (
        Update, 
        InlineKeyboardButton, 
        InlineKeyboardMarkup, 
        ChatMember, 
        InputFile, 
        ChatPermissions,
        ReactionTypeEmoji,
        ChatAdministratorRights
    )
    from telegram.ext import (
        Application,
        CallbackQueryHandler,
        ContextTypes,
        MessageHandler,
        ChatMemberHandler,
        filters,
    )
    from telegram.request import HTTPXRequest
    from telegram.error import (
        RetryAfter, 
        Forbidden, 
        BadRequest, 
        NetworkError, 
        TimedOut, 
        ChatMigrated
    )
except ImportError:
    print("CRITICAL: python-telegram-bot is not installed. Run: pip install python-telegram-bot")
    sys.exit(1)

# --- AUDIO ENGINE (GTTS) ---
try:
    from gtts import gTTS
    HAS_GTTS = True
except ImportError:
    print("WARNING: gTTS not found. Voice commands will be disabled. Run: pip install gTTS")
    HAS_GTTS = False

# ==============================================================================
#                                CONFIGURATION
# ==============================================================================

# [TOKENS]
TOKENS = [

"8795582190:AAGBCnZcjNC8hCvLZ5pKHxQ28tO5BDyrc4c", 
"8631318503:AAGB4ILsRbxDD6nl3oXWOtDRXdXRRXz26hA", 
"8753635592:AAEcGwJJTJWu82lCPC68R33EdYg-LDhVfgE", 
"8730084518:AAELVXfAgYC7Kg97e-mgXo8H8uSBdMlRbqU", 
"8644637352:AAEaYw5UrZBjkjOupbXyMczcxu1h9o9m4jU", 
"8658751942:AAHwqS8DSMrIqVl-rGfJVguSzsiIXY6z0yI", 
"8748378674:AAFwSq_NTSwpmBbXSY6BEzE-00YRS0ht3yo", 
"8781480448:AAHr8seV1uUIgYIUpibzakLmNIMM5G-wwhs", 
"8554179431:AAEYCum3MFLbOFMrDyx4BVej79Kd8HurMW0", 
"8094462571:AAGf2tZmMoasN--wtu-xGyU_F_1xlc4aFMg"

]

# REPLACE THIS WITH YOUR ID
OWNER_ID = 8440144439

SUDO_FILE = "sudo_users.json"
LOG_FILE = "alpha_heavy.log"

# --- PREFIX CONFIGURATION ---
CMD_PREFIXES = ["!", ".", "/", "-", "?", "*", "$", "#", "&", "_"]

# --- EXTREME LOW DELAY TUNING (Set to 0.5ms) ---
DEFAULT_BURST_LIMIT = 5
DEFAULT_BURST_DELAY = 0.0005     # 0.5ms
DEFAULT_SWITCH_DELAY = 0.0005    # 0.5ms
DEFAULT_SPAM_INTERVAL = 0.0005   # 0.5ms
DEFAULT_MEDIA_DELAY = 0.005      # 5ms
DEFAULT_VN_DELAY = 0.01          # 10ms
DEFAULT_PIC_DELAY = 0.01         # 10ms
DEFAULT_RUSH_NC_SPEED = 0.005    # 5ms — permanent speed for glitchnc/crashnc/longnc rush mode (user-configurable via -setdelay rushnc <val>)

# --- REACTION CONFIG ---
DEFAULT_REACTION_POOL = ["🤣"]

# --- ADMIN RIGHTS CONFIGURATION ---
FULL_RIGHTS = ChatAdministratorRights(
    is_anonymous=False,
    can_manage_chat=True,
    can_delete_messages=True,
    can_manage_video_chats=True,
    can_restrict_members=True,
    can_promote_members=True,
    can_change_info=True,
    can_invite_users=True,
    can_pin_messages=True,
    can_post_stories=True,
    can_edit_stories=True,
    can_delete_stories=True,
    can_manage_topics=True
)

DEMOTE_RIGHTS = ChatAdministratorRights(
    is_anonymous=False,
    can_manage_chat=False,
    can_delete_messages=False,
    can_manage_video_chats=False,
    can_restrict_members=False,
    can_promote_members=False,
    can_change_info=False,
    can_invite_users=False,
    can_pin_messages=False,
    can_post_stories=False,
    can_edit_stories=False,
    can_delete_stories=False,
    can_manage_topics=False
)

# ==============================================================================
#                                TERMINAL UI
# ==============================================================================

class TerminalUI:
    @staticmethod
    async def boot_logo():
        os.system('cls' if os.name == 'nt' else 'clear')
        colors = ["\033[96m", "\033[92m", "\033[94m", "\033[95m"]
        reset = "\033[0m"
        logo = f"""
    {random.choice(colors)}██████╗   ██╗       ██████╗   ██╗  ██╗   ██████╗ 
██╔══██╗  ██║       ██╔══██╗  ██║  ██║  ██╔══██╗
███████║  ██║       ██████╔╝  ███████║  ███████║
██╔══██║  ██║       ██╔═══╝   ██╔══██║  ██╔══██║
██║  ██║  ███████╗  ██║       ██║  ██║  ██║  ██║
╚═╝  ╚═╝  ╚══════╝  ╚═╝       ╚═╝  ╚═╝  ╚═╝  ╚═╝{reset}
    {random.choice(colors)}[ CREDITS: 
        ✦ ~𝐀ʟᴘʜᴀ ʙʜᴀɢᴡᴀɴ🚩 
        ]{reset}
    """
        print(logo)
        frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        for i in range(30):
            sys.stdout.write(f"\r{random.choice(colors)}[{frames[i % len(frames)]}] INJECTING CORE LOGIC... {i*3.3:.0f}%{reset}")
            sys.stdout.flush()
            await asyncio.sleep(0.008)
        print(f"\n{random.choice(colors)}[✅] SYSTEM LIVE | SPEED: 0.5ms | OWNER: {OWNER_ID}{reset}\n")

# ==============================================================================
#                                ASSET LIBRARY
# ==============================================================================

NC_LINES = [
    " ᵀᵐᴷᶜ」🦋꙰  ~ ༈  ◠🇮🇳◡", " Teri माँ Dead 😂 ", " ᴛᴇʀᴀ ʙᴀᴀᴘ ᴄᴀʀᴘᴀɴᴛᴇʀ 🪚",
    " ᴛʀʏ ᴅᴀᴅɪ sʟᴜᴛ⚀︎", " ʏᴏᴜʀ ᴍᴏᴍ ᴡʜᴏʀᴇ👞", " ɢᴜʟᴀᴍ ɢᴀɴᴅ ᴋᴀ ᴊᴏʀ ʟɢᴀ😆",
    " ᴛᴇʀᴀ ʙᴀᴀᴘ 𝐀𝐋𝐏𝐇𝐀 😼", " ᴛᴇʀʏᴍᴀ ᴡᴇᴅs 𝐀𝐋𝐏𝐇𝐀🍇", " ʀɴᴅɪ ᴋᴀ ʟᴅᴄᴀ🍑",
    " ʜᴠᴀʙᴀᴀᴢ ᴄʜᴜᴅᴋᴇ ᴍʀᴀ🧖", " ʀᴀɴᴅɪ ᴋɪ ᴘᴀɪᴅᴀɪsʜ💔", " ᴄʜUD ɢʏɪ ᴍᴀᴀ ᴛᴇʀɪ 🤣",
    " ᴀʙʙᴜ ʙᴏʟ 𝐀𝐋𝐏𝐇𝐀 ᴋᴏ 😈", " ᴛᴇʀɪ ʙᴇʜᴇɴ ᴍᴇʀɪ ғᴀɴ 🥵", " ᴅᴇᴋʜ 𝐀𝐋𝐏𝐇𝐀 ᴋɪ ᴘᴏᴡᴇʀ 💪",
    " ᴀʙʙᴇ ɴᴀʟʟᴇ sᴜᴅʜᴀʀ ᴊᴀ 🤬", " ᴛᴇʀᴀ ᴋʜᴀɴᴅᴀᴀɴ ᴄʜUD ɢʏᴀ 💀", " ᴛᴇʀᴇ 𝐀𝐋𝐏𝐇𝐀 ᴘᴀᴘᴀ ᴀᴀʏᴇ ʜ 🦁",
    " ʙʜᴀᴀɢ ʙʜᴏsᴅɪᴋᴇ ʙʜᴀᴀɢ 🏃", " ᴛᴇʀɪ ᴍᴀᴀ ᴋᴀ ʙʜᴏsᴅᴀ 😹", " ɢᴀᴀɴᴅ ғᴀᴛᴛ ɢʏɪ? 🥺",
    " ᴋᴀ sʏsᴛᴇᴍ ʜᴀɴɢ ʙʏ 𝐀𝐋𝐏𝐇𝐀 💻", " ᴛᴇʀᴀ ʙᴀᴀᴘ ᴀᴀʏᴀ 🤬", " ᴍᴀᴀ ᴄʜUDᴀ ʟᴏᴅᴇ 🍑",
    " ʀᴀɴᴅɪ ʀᴏɴᴀ ᴍᴀᴛ ᴋᴀʀ 😭", " ᴛᴇʀɪ ᴍᴀᴀ ᴋɪ ᴄʜᴜᴛ ᴍᴇ ᴘᴀɪʀ 🦶", " 𝐀𝐋𝐏𝐇𝐀 ᴏɴ ᴛᴏᴘ 🔝",
    " ᴄʜᴀʟ ɴɪᴋᴀʟ ʟᴏᴅᴇ 🚪", " ᴛᴇʀɪ ᴍᴀᴀ ᴋᴀ ʀᴀᴘᴇ 🔞", " sᴀʏ 𝐀𝐋𝐏𝐇𝐀 ɪs ɢᴏᴅ ⚡",
    " ʙᴏᴛs ᴀʀᴇ ғᴜᴄᴋɪɴɢ ʏᴏᴜ 🤖", " ᴛᴇʀᴀ ʙᴀᴀᴘ ʜᴜ ᴍᴀɪ 🎅", " ᴀᴜᴋᴀᴀᴛ ᴍᴇ ʀᴇʜ 🤬",
    " ɢᴀᴀɴᴅ ᴍᴇ ᴅᴀɴᴅᴀ ᴅᴇ ᴅᴜɴɢᴀ 🎋", " ᴄʜᴜᴘ ᴋᴀʀ ʀᴀɴᴅɪ 🤫", " ᴛᴇʀɪ ʙᴇʜᴇɴ ᴄʜUD ɢʏɪ 💃",
    " ᴅᴇᴋʜ 𝐀𝐋𝐏𝐇𝐀 ᴋᴀ ᴋʜᴀᴜғ 😈", " ʙʜᴀᴀɢ ᴍᴀᴛ ʀᴀɴᴅɪ 🏃‍♀️", " ᴛᴇʀᴀ ɢʜᴀʀ ᴊᴀʏᴇɢᴀ 🏠",
    " ᴍᴀᴀ ᴄʜUDᴀ ᴀᴘɴɪ 🖕", " 𝐀𝐋𝐏𝐇𝐀 ᴏᴘ ʙᴏʟᴛᴇ 🔥", " sʏsᴛᴇᴍ ᴘʜᴀᴀᴅ ᴅᴇɴɢᴇ 💥",
    " ᴛᴇʀɪ ɢᴀᴀɴᴅ ʟᴀᴀʟ 🔴", " ʙᴏʟ ɴᴀ ᴍᴀᴅᴀʀᴄʜᴏᴅ 🗣️", " ʙᴏʟ 𝐀𝐋𝐏𝐇𝐀 ᴋɪ ᴊᴀɪ 🇮🇳"
]

# ── SLIDE LINES ── (copy of NC_LINES — edit freely for -slide command)
SLIDE_LINES = [
    " 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐑ɴᴅʏ 𝐇ᴀɪ 😅⚡",
    "  𝐂ʜᴀ𝐋 𝐑ɴᴅʏ𝐊 𝐌ᴀғ𝐈 𝐌ᴀɴ𝐆 𝐀ʟᴘʜᴀ 𝐃ᴀᴅᴅʏ 𝐊ᴇ 𝐏ᴀʀ𝐎 𝐓ᴀʟ𝐄 𝐆ɪR 𝐊ᴇ🩸😂🩸",
    "∅ 𝘛𝘩𝘪𝘴 𝘮𝘦𝘴𝘴𝘢𝘨𝘦 𝘤𝘢𝘯𝘯𝘰𝘵 𝘴𝘦𝘦𝘯 𝘣𝘦𝘤𝘢𝘶𝘴𝘦 𝘺𝘰𝘶 𝘢𝘳𝘦 chmr 𝘳𝘢𝘯𝘥",
    " 𝐓ᴜ𝐉ʜ𝐄 𝐑ᴇ𝐏ʟ𝐘 𝐊ʀ𝐍ᴇ 𝐊ɪ 𝐏ᴇ𝐑ᴍ𝐈ss𝐈ᴏ𝐍 𝐊ɪ𝐒ɴ𝐄 𝐃ɪ / ~ ? 😆😆😆😆",
    " 𝐂ʜᴜᴅᴅ 𝐊ʀ 𝐁ᴏʟᴇ 𝐀ʟᴘʜᴀ 𝐃ᴀᴅᴅʏ 𝐅ᴜᴄᴋ 𝐌ʏ 𝐌ᴏᴍ 😍💢",
    " 𝐇ᴀʀ 𝐆ʜᴀᴅɪ 𝐀ʟᴘʜᴀ 𝐃ᴀᴅᴅʏ 𝐒ᴇ  ᴛʀʏ ᴍᴀ ᴄᴜᴅᴇɢɪ 🕖🕐🕔🕑🕖🕑🕜🕗",
    "  𝐁ʜᴀɢ 𝐌ᴀᴛ 𝐑ɴᴅʏᴄᴇ 𝐁ᴀᴄʜʜᴇ😅😅 𝐀ᴊᴀ 𝐓ᴜᴊʜᴇ 𝐊ᴇɴɢ 𝐁ᴀɴᴀᴜ😅",
    " 𝐆ᴄ 𝐋ᴇᴀᴠᴇ 𝐂ʀ  𝐀ᴘʟʜᴀ 𝐀ʙʙᴜ 𝐒ᴇ 𝐂ʜᴜᴅᴋᴇ 😂💦",
    " ᴛᴇʀɪ ᶜʰⁱⁿᵃᵃʳ ᵐᵃᵃ ᵏᵒ लकड़गंज ˡᵉ ʲᵃᵃᵏᵉ ᶜʰᵘᵈʷᵃ दूंगा 𝐑ɴ𝐃ɪ𝐊🦖💨🔥 😑👌🏻",
    "𝐓ᴍᴋᴄ 𝐌ᴇ 𝐌ᴏᴏ𝐓 ᴄᴇ 💦 𝐔s𝐊ɪ 𝐏ᴀɴɪ 🌊 𝐊ɪ 𝐊ᴀᴍɪ 𝐃ᴏᴏʀ 𝐊ʀ𝐃ᴜ? 🤭🤭",
    "𝐓ʀʏ 𝐌ᴀ 𝐊ᴏ 𝐂ᴏᴅᴜɴɢᴀ 𝐀ᴀɴᴇ 𝐖ᴀʟɪ 6 𝐆ᴇɴᴇʀᴀᴛɪᴏɴ 𝐊ɪ 𝐒ᴇᴀʟ 𝐓ᴜᴛɪ 𝐇ᴜɪ 𝐍ɪᴋʟᴇɢɪ 🥵🤪",
    "𝐀ʀᴇʜ 𝐂ʜᴀ𝐋𝐋 𝐓ᴜ 𝐋ᴇ𝐆ᴀ 𝐀ʟᴘʜᴀ 𝐁ᴀᴀᴘ 𝐒ᴇ ᴩᴀ𝐍ɢ𝐀 .ᐟ    𝐓ᴇʀ𝐈 𝐁ᴇʜ𝐀𝐍 𝐊ᴏ 𝐂𝐇ᴏᴅ𝐔ɴ𝐆ᴀ ᴋ𝐑𝐊ᴇ ɴ𝐀ɴ𝐆ᴀ 𓍼🌙𓍼",
        "𝘾𝙔𝙐 𝙍𝙀 𝙍𝙉𝘿𝙔𝙆𝙀 𝘽𝘼𝘼𝙋 𝙎𝙀 𝘽𝙃𝙄𝘿𝙉𝙀 𝘼𝘼 𝙂𝙔𝘼?", "𝘾𝙃𝙇 𝘾𝙃𝙐𝘿 𝘼𝘽 𝙍𝙉𝘿 𝙆𝙀 𝙋𝙄𝙇𝙀𝙀",
    "𝙏𝙍𝙔 𝙈𝘼 𝙆𝙊 𝐀𝐋𝐏𝐇𝐀 𝘼𝘽𝘽𝙐 𝙋𝙀𝙇𝙀", "𝘾𝙃𝙐𝘿𝙂𝙀𝙂𝘼 𝙎𝘼𝘼𝙇 𝘽𝙃𝙍 𝙏𝙐𝙏𝙊 𝘽𝙀𝙏𝘼 🍑",
    "𝙔𝙀𝙃 𝙂𝙍𝙀𝙀𝙑 𝙁𝙔𝙏𝙀𝙍 𝙄𝙎𝙆𝙄 𝙈𝙆𝘽", "𝙃𝙑𝘼𝘽𝘼𝘼𝙕 𝘽𝘼𝙉𝙀𝙂𝘼 𝙏𝙈𝙍",
    "𝙅𝙇𝘿𝙄 𝙅𝙇𝘿𝙄 𝘾𝙃𝙐𝘿 𝐀𝐋𝐏𝐇𝐀 𝘼𝘽𝘽𝙐 𝘽𝙐𝙎𝙎𝙔 𝙃𝘼𝙄", "𝘾𝙑𝙍 𝙆𝙍 𝙈𝘼𝙅𝘽𝙐𝙍𝙄𝙔𝘼 𝙉𝘼 𝙎𝙐𝙉𝘼",
    "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝘼 𝙋𝘼𝙏𝙄 𝐀𝐋𝐏𝐇𝐀 𝙃𝘼𝙄", "𝘽𝙃𝘼𝘼𝙂 𝙈𝘼𝙏 𝙋𝙄𝙇𝙇𝙀 𝙊𝙔𝙀",
    "𝘼𝘽𝙀 𝙇𝙊𝘿𝙐 𝙏𝙀𝙍𝙄 𝙂𝘼𝙉𝘿 𝙈𝙀 𝘿𝘼𝙉𝘿??", "𝐀𝐋𝐏𝐇𝐀 𝙊𝙉 𝙏𝙊搬 𝘽𝘼𝘽𝙔",
    "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝙄 𝘾𝙃𝙐𝙏 𝙈𝙀 𝘽𝙊𝙏 𝙆𝘼 𝙇𝙐𝙉𝘿", "𝘽𝙃𝘼𝂂 𝘽𝙃𝙊𝙎𝘿𝙄𝙆𝙀 𝘽𝙃𝘼𝂂",
    "𝘼𝙋𝙉𝙄 𝘼𝙈𝙈𝙄 𝙆𝙊 𝘽𝙃𝙀𝙅 𝙋𝘼𝙉𝙄 𝙉𝙄𝙆𝘼𝙇𝙉𝘼 𝙃", "𝙏𝙀𝙍𝘼 𝙆𝙃𝘼𝙉𝘿𝘼𝙉 𝙆𝙃𝘼𝙏𝘼𝙈",
    "𝐀𝐋𝐏𝐇𝐀 𝙆𝙄 𝘿𝙀𝙃𝙎𝙃𝘼𝙏", "𝘽𝘼𝘼𝙋 𝙎𝙀 𝘽𝘼𝙆𝘾𝙃𝙊𝘿𝙄 𝙉𝙃𝙄",
    "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝙊 𝘾𝙃𝙊𝘿 𝘿𝙐𝙉𝙂𝘼", "𝙍𝘼𝙉𝘿𝙄 𝙆𝙀 𝘽𝘼𝘾𝘾𝙃𝙀",
    "𝘼𝐐???? 𝙈𝙀 𝙍𝙀𝙃 d   𝙊𝘿𝙀", "𝙏𝙀𝙍𝘼 𝘽𝘼𝘼𝙋 𝙃𝙐 𝙈𝘼𝙄",
    "𝘾𝙃𝘼𝙇 𝙉𝙄𝙆𝘼𝙇 𝘽𝙃𝙊𝙎𝘿𝙄𝙆𝙀", "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝘼 𝘽𝙃𝙊𝙎𝘿𝘼",
    "𝐀𝐋𝐏𝐇𝐀 𝙄𝙎 𝙂𝙊𝘿", 
    "𝙏𝙀𝙍𝙄 𝙂𝘼𝘼نڈ 𝙁𝘼𝘼𝘿 𝘿𝙐𝙉𝙂𝘼", "𝙈𝘼𝘼 𝘾𝙃𝙐𝘿𝘼 𝘼𝙋𝙉𝙄",
    "    𝐊ʏᴜ 𝐑ᴇ 𝐑ᴀɴᴅɪ 𝐌𝐀 ᴋᴇ 𝐋ᴀᴅᴄᴏ 𝐀𝐋𝐏𝐇𝐀 ᴀʙʙᴜ 𝐊ᴏ 𝐃ʙᴀ. ɴʜɪ 𝐏ᴀʀᴇ ᴄʏᴀ??🤬"
]

# ══════════════════════════════════════════════════════════════════
#  SPAM TEXT  —  Yahan apna text add karo  ↓↓↓
#  Har line ek alag spam message banega.
#  Format: "text line",
# ══════════════════════════════════════════════════════════════════
SPAM_LINES = [

    # ── ADD YOUR SPAM TEXT BELOW THIS LINE ──
"""🕸️⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗠ᴀ 𝗞ɪ 𝗖ʜᴜᴛ 𝗠ᴀɪ :➛ 𓂃˖˳·˖ ִֶָ ⋆🐞⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🌹⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗕ʜᴇɴ 𝗞ɪ 𝗖ʜᴜᴛ 𝗠ᴀɪ :➛ 𓂃˖˳·˖ ִֶָ ⋆🔥⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
💀⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗠ᴀᴀ 𝗞𝗮 𝗕ʜᴏꜱᴅᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆💀⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
⚡⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗗ᴀᴅɪ 𝗞ɪ 𝗖ʜᴜᴛ :➛ 𓂃˖˳·˖ ִֶָ ⋆⚡⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🖤⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗥ᴀɴᴅɪ 𝗞ᴀ 𝗕ᴀᴄʜᴄʜᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🖤⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🩸⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗠ᴀᴅᴀʀᴄʜᴏᴅ 𝗛ᴀɪ 𝗧ᴜ :➛ 𓂃˖˳·˖ ִֶָ ⋆🩸⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🔱⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗧ᴇʀᴀ 𝗕ᴀᴀᴘ 𝗖ʜᴜᴛɪʏᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🔱⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🌑⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗕ᴇʜɴᴄʜᴏᴅ 𝗞ᴀ 𝗕ᴀᴄʜᴄʜᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🌑⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🕷️⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗟ᴀᴜᴅᴀ ᴄʜᴜꜱ :➛ 𓂃˖˳·˖ ִֶָ ⋆🕷️⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🦴⋆⁺₊✧⋆. 𐙚˚࿔ {target} ??𝜚˚⋆ 𝗚ᴀɴᴅᴜ 𝗛ᴀɪ 𝗧ᴜ :➛ 𓂃˖˳·˖ ִֶָ ⋆🦴⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🌿⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗞ᴜᴛᴛᴇ 𝗞ᴀ ᴘɪʟʟᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🌿⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
💠⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗠ᴀ 𝗞ɪ 𝗔ɴᴋʜ :➛ 𓂃˖˳·˖ ִֶָ ⋆💠⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🎐⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗕ᴀᴄʜʜᴀ ʀᴀɴᴅɪ 𝗞ᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🎐⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🧿⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗗𝗼 𝗧ᴀᴋᴇ 𝗞ɪ 𝗔ᴜᴋᴀᴛ :➛ 𓂃˖˳·˖ ִֶָ ⋆🧿⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🪄⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗖ʜᴜᴛɪʏᴀ ɴᴜᴍʙᴀʀ 𝟭 :➛ 𓂃˖˳·˖ ִֶָ ⋆🪄⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🔥⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗡ᴀʟʟᴀ ʜᴀɪ 𝗧ᴜ :➛ 𓂃˖˳·˖ ִֶָ ⋆🔥⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🫀⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗠ᴀᴀ 𝗞ᴀ 𝗬ᴀᴀʀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🫀⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🌊⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗣ɪʟʟᴇ ᴋᴀ ʙᴀᴄʜᴄʜᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🌊⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
💣⋆⁺₊✧⋆. 𐙚˚࿔ {target} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗡ᴀɴɪ 𝗞ɪ 𝗖ʜᴜᴛ :➛ 𓂃˖˳·˖ ִֶָ ⋆💣⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🕸️⋆⁺₊✧⋆. 𐙚˚࿔ {target} ??𝜚˚⋆ 𝗧ᴇʀɪ 𝗠ᴀ 𝗞ɪ 𝗖ʜᴜᴛ 𝗠ᴀɪ :➛ 𓂃˖˳·˖ ִֶָ ⋆🐞⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆""",




    # ── END OF SPAM TEXT ──

]
# ══════════════════════════════════════════════════════════════════
# Agar SPAM_LINES empty rakho toh NC_LINES se auto-use hoga.
# ══════════════════════   ═══════════════════════════════════════════

RAID_TEXTS = [
    "𝘾𝙔𝙐 𝙍𝙀 𝙍𝙉𝘿𝙔𝙆𝙀 𝘽𝘼𝘼𝙋 𝙎𝙀 𝘽𝙃𝙄𝘿𝙉𝙀 𝘼𝘼 𝙂𝙔𝘼?", "𝘾𝙃𝙇 𝘾𝙃𝙐𝘿 𝘼𝘽 𝙍𝙉𝘿 𝙆𝙀 𝙋𝙄𝙇𝙀𝙀",
    "𝙏𝙍𝙔 𝙈𝘼 𝙆𝙊 𝐀𝐋𝐏𝐇𝐀 𝘼𝘽𝘽𝙐 𝙋𝙀𝙇𝙀", "𝘾𝙃𝙐𝘿𝙂𝙀𝙂𝘼 𝙎𝘼𝘼𝙇 𝘽𝙃𝙍 𝙏𝙐𝙏𝙊 𝘽𝙀𝙏𝘼 🍑",
    "𝙔𝙀𝙃 𝙂𝙍𝙀𝙀𝙑 𝙁𝙔𝙏𝙀𝙍 𝙄𝙎𝙆𝙄 𝙈𝙆𝘽", "𝙃𝙑𝘼𝘽𝘼𝘼𝙕 𝘽𝘼𝙉𝙀𝙂𝘼 𝙏𝙈𝙍",
    "𝙅𝙇𝘿𝙄 𝙅𝙇𝘿𝙄 𝘾𝙃𝙐𝘿 𝐀𝐋𝐏𝐇𝐀 𝘼𝘽𝘽𝙐 𝘽𝙐𝙎𝙎𝙔 𝙃𝘼𝙄", "𝘾𝙑𝙍 𝙆𝙍 𝙈𝘼𝙅𝘽𝙐𝙍𝙄𝙔𝘼 𝙉𝘼 𝙎𝙐𝙉𝘼",
    "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝘼 𝙋𝘼𝙏𝙄 𝐀𝐋𝐏𝐇𝐀 𝙃𝘼𝙄", "𝘽𝙃𝘼𝘼𝙂 𝙈𝘼𝙏 𝙋𝙄𝙇𝙇𝙀 𝙊𝙔𝙀",
    "𝘼𝘽𝙀 𝙇𝙊𝘿𝙐 𝙏𝙀𝙍𝙄 𝙂𝘼𝙉𝘿 𝙈𝙀 𝘿𝘼𝙉𝘿??", "𝐀𝐋𝐏𝐇𝐀 𝙊𝙉 𝙏𝙊搬 𝘽𝘼𝘽𝙔",
    "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝙄 𝘾𝙃𝙐𝙏 𝙈𝙀 𝘽𝙊𝙏 𝙆𝘼 𝙇𝙐𝙉𝘿", "𝘽𝙃𝘼𝂂 𝘽𝙃𝙊𝙎𝘿𝙄𝙆𝙀 𝘽𝙃𝘼𝂂",
    "𝘼𝙋𝙉𝙄 𝘼𝙈𝙈𝙄 𝙆𝙊 𝘽𝙃𝙀𝙅 𝙋𝘼𝙉𝙄 𝙉𝙄𝙆𝘼𝙇𝙉𝘼 𝙃", "𝙏𝙀𝙍𝘼 𝙆𝙃𝘼𝙉𝘿𝘼𝙉 𝙆𝙃𝘼𝙏𝘼𝙈",
    "𝐀𝐋𝐏𝐇𝐀 𝙆𝙄 𝘿𝙀𝙃𝙎𝙃𝘼𝙏", "𝘽𝘼𝘼𝙋 𝙎𝙀 𝘽𝘼𝙆𝘾𝙃𝙊𝘿𝙄 𝙉𝙃𝙄",
    "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝙊 𝘾𝙃𝙊𝘿 𝘿𝙐𝙉𝙂𝘼", "𝙍𝘼𝙉𝘿𝙄 𝙆𝙀 𝘽𝘼𝘾𝘾𝙃𝙀",
    "𝘼𝐐𝘼𝙏 𝙈𝙀 𝙍𝙀𝙃 d   𝙊𝘿𝙀", "𝙏𝙀𝙍𝘼 𝘽𝘼𝘼𝙋 𝙃𝙐 𝙈𝘼𝙄",
    "𝘾𝙃𝘼𝙇 𝙉𝙄𝙆𝘼𝙇 𝘽𝙃𝙊𝙎𝘿𝙄𝙆𝙀", "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝘼 𝘽𝙃𝙊𝙎𝘿𝘼",
    "𝐀𝐋𝐏𝐇𝐀 𝙄𝙎 𝙂𝙊𝘿", 
    "𝙏𝙀𝙍𝙄 𝙂𝘼𝘼نڈ 𝙁𝘼𝘼𝘿 𝘿𝙐𝙉𝙂𝘼", "𝙈𝘼𝘼 𝘾𝙃𝙐𝘿𝘼 𝘼𝙋𝙉𝙄",
    "    𝐊ʏᴜ 𝐑ᴇ 𝐑ᴀɴᴅɪ 𝐌𝐀 ᴋᴇ 𝐋ᴀᴅᴄᴏ 𝐀𝐋𝐏𝐇𝐀 ᴀʙʙᴜ 𝐊ᴏ 𝐃ʙᴀ. ɴʜɪ 𝐏ᴀʀᴇ ᴄʏᴀ??🤬"
]

NCEMO_EMOJIS = ["💔", "😖", "🦋", "🤍", "🔥", "⁉️", "😞", "👾", "🤤", "😋", "😛", "👌", "☺️", "😝", "😕", "🙂", "🤛", "🤜", "🤚", "👋", "🫶", "🙌", "👐", "✍️", "🤟", "🤲", "🙏", "💅", "🩷", "🧡", "??", "💚", "❤️", "🩹", "❣️", "💕", "💞", "💟", "💝", "💘", "💖", "💓", "💗", "💌", "💢", "💥", "💤", "💦", "💨", "❤️‍🔥", "☮️", "🗿", "👑", "🩵", "🔱", "🌷", "❤️‍🩹", "👞", "🤮", "🤣", "😭", "🥺", "😁", "👿", "🚀", "🥹", "😬", "🙄", "😎", "👽", "👾", "😈", "👹", "🤡", "🙀", "🐒", "🦁", "🐅", "🦓", "🐮", "🐉", "REX", "🦕", "🐲", "🦎", "🐴"]

# ══════════════════════════════════════════════════════════════════
#  ANINC LINES — Yahan aninc ke liye apna text add karo ↓↓↓
#  Format: "text line",
# ══════════════════════════════════════════════════════════════════
ANINC_LINES = [
    # ── ADD YOUR ANINC TEXT BELOW THIS LINE ──
    "Tᴇʀɪ ᴍꫝ 🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳 Wʜꫝʟᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬 Dᴏʟᴘʜɪɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄 Uɴɪᴄᴏʀɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎 Lɪᴢꫝʀᴅ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉 Dʀꫝɢᴏɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼 Pꫝɴᴅꫝ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒 Mᴏɴᴋᴇʏ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍 Sɴꫝᴋᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙 Oᴄᴛᴏᴘꪊs ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩 Fʟꫝᴍɪɴɢᴏ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇 ʙꫝᴛ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔 Pᴏʀᴄꪊᴘɪɴᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜 Pꫝʀʀᴏᴛ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼Jᴇʟʟʏғɪsʜ ᴄʜᴏᴅᴇɢꫝ 👀",
     " Tᴇʀɪ ᴍꫝ 🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳 Wʜꫝʟᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬 Dᴏʟᴘʜɪɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄 Uɴɪᴄᴏʀɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎 Lɪᴢꫝʀᴅ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉 Dʀꫝɢᴏɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼??🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼 Pꫝɴᴅꫝ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒 Mᴏɴᴋᴇʏ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍 Sɴꫝᴋᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🐙🐙🐙🐙🐙🐙🐙🐙??🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙 Oᴄᴛᴏᴘꪊs ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩 Fʟꫝᴍɪɴɢᴏ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇 ʙꫝᴛ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔 Pᴏʀᴄꪊᴘɪɴᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜 Pꫝʀʀᴏᴛ ᴄʜᴏᴅᴇɢꫝ 👀",
    " Tᴇʀɪ ᴍꫝ 🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼Jᴇʟʟʏғɪsʜ ᴄʜᴏᴅᴇɢꫝ 👀",
    # ── END OF ANINC TEXT ──
]

# ══════════════════════════════════════════════════════════════════
#  CRASHNC LINES — Yahan crashnc ke liye apna text add karo ↓↓↓
#  Format: "text line",
# ══════════════════════════════════════════════════════════════════
CRASHNC_LINES = [
    # ── ADD YOUR CRASHNC TEXT BELOW THIS LINE ──

    "𒐫" * 2000,
    "꧅" * 2000,
   " 𒐫" * 500,
    "𒐫" * 900,
    "𝕳" * 1500 + "𝖊" * 1500,
    # ── END OF CRASHNC TEXT ──
]

# NC1-NC10 TEXTS, NC_TEXTS_MAP, NC_EMOJIS, _to_mono — from tobi_god
NC1_TEXTS = [
"ⲥⲩⲇ ⲅⲉ ⲅⲇⲛ𝖽ⲩқⲉ--𝄞🩷𝄢",
"ⲥυ𝖽 ϻⲇτ қⲇϻⲹⲟⲅ---𝄞🤍𝄢",
"ⲏⲇқⳑⲇ ⲅⲇⲛ𝖽ⳕ----𝄞🩶𝄢",
"қυτⳕⲇ ⲛⲟⲅϻⳕⲉ-𝄞🖤𝄢",
"ϻⲇ𝖽ⲇⲅⲥⲏⲟ𝖽--𝄞🤎𝄢",
"τϻқⲥ---𝄞💜𝄢",
"τⲃқⲥ----𝄞💙𝄢",
"τϻқⳑ-𝄞🩵𝄢",
"τⲉⲅⳕ ϻⲇқⳕ ⲥⲏυτ--𝄞💚𝄢",
"τⲉⲅⲉ ⲃⲇⲇⳏ ⲥⲏⲇϻⲇⲅ---𝄞💛𝄢",
"τⲇττⳕ қⲏⲇ----𝄞🧡𝄢",
"ϻⲇⲅ ⳋⲩⲇ------𝄞❤️𝄢"
]

NC2_TEXTS = [
"🏳️‍🌈<(205)","🏳️‍⚧️<(491)","🏴‍☠️<(229)","🇦🇨<(670)","🇦🇩<(80)","🇦🇪<(71)","🇦🇫<(100)","🇦🇬<(5)","🇦🇮<(980)","🇦🇱<(150)","🇦🇲<(69)","🇦🇴<(34)","🇦🇶<(102)","🇦🇷<(54)","🇦🇸<(5)","🇦🇹<(760)","🇦🇺<(42)","🇦🇼<(81)","🇦🇽<(91)","🇦🇿<(76)","🇧🇦<(59)","🇧🇧<(18)","🇧🇩<(37)","🇧🇪<(74)","🇧🇫<(27)","🇧🇬<(60)","🇧🇭<(43)","🇧🇮<(57)","🇧🇯<(77)","🇧🇲<(82)","🇧🇳<(51)","🇧🇴<(90)","🇧🇶<(74)","🇧🇷<(187)","🇧🇸<(987)","🇧🇹<(235)","🇧🇻<(676)","🇧🇾<(555)","🇧🇿<(782)","🇨🇦<(247)","🇨🇨<(999)","🇨🇩<(709)","🇨🇫<(239)","🇨🇬<(306)","🇨🇮<(420)","🇦🇿<(666)"
]

NC3_TEXTS = [
"𓂃𝙆𝘼𝙈𝙕𝙊𝙍𓂃 𓈒𓏸😂",
"𓂃𝙆𝙐𝙏𝙄𝙔𝘼𓂃 𓈒𓏸😂",
"𓂃𝙇𝘼𝙉𝘿 𝙇𝙀𓂃 𓈒𓏸😂",
"𓂃𝙍𝙉𝘿𓂃 𓈒𓏸😂",
"𓂃𝘾𝙃𝘼𝙋𝙍𝙄𓂃 𓈒𓏸😂",
"𓂃𝘽𝙎𝘿𝙆𓂃 𓈒𓏸😂",
"𓂃𝙏𝙈𝙆𝘾𓂃 𓈒𓏸😂",
"𓂃𝘽𝘼𝙐𝙉𝘼𓂃 𓈒𓏸😂",
"𓂃𝙆𝙃𝘼𝙉𝙅𝘼𝙍𓂃 𓈒𓏸😂",
"𓂃𝙃𝙄𝙅𝘿𝙀𓂃 𓈒𓏸😂",
"𓂃𝙈𝙐𝙇𝙇𝘼𓂃 𓈒𓏸😂",
"𓂃𝙍𝘼𝙉Inj 𝙔𝙎𝙊𝙉𓂃 𓈒𓏸😂",
"𓂃𝘾𝙃𝙐𝘿𓂃 𓈒𓏸😂",
"𓂃𝙃𝘼𝙆𝙇𝙀𓂃 𓈒𓏸😂",
"𓂃𝙂𝙃𝙄𝙉𝙊𝙉𝙄 𝙅𝘼𝘼𝙏𓂃 𓈒𓏸😂",
"𓂃𝙍𝙉𝘿𝙊𝙎𝙉𓂃 𓈒𓏸😂",
"𓂃𝙋𝙉𝘼𝙏𝙔 𝘾𝙃𝙊𝙍𓂃 𓈒𓏕    ",
"𓂃𝙏𝙈𝙆𝘽𓂃 𓈒𓏸😂",
"𓂃𝙏𝙈𝙆𝙇𓂃 𓈒𓏸😂",
]

NC4_TEXTS = [
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😀ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😄ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😆ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😂ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😭ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😉ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😗ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😘ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😍ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🤩ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🙂ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🥲ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🥹ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🥺ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😝ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😜ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🤪ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😬ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😑ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😐ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🫢ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🤭ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🥱ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🤗ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😱ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🤨ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🧐ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🤢ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🥶ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🥵ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴🤮ྀ࿐",
"ᎷᎯᎠᎯᏒᏨᎻᎾᎠ⁀➴😖ྀ࿐",
]

NC5_TEXTS = [
"¿𑁍ࠬܓ🩷","¿𑁍ࠬܓ🤍","¿𑁍ࠬܓ🩶","¿𑁍ࠬܓ🖤","¿𑁍ࠬܓ🤎","¿𑁍ࠬܓ💜","¿𑁍ࠬܓ💙","¿𑁍ࠬܓ💚","¿𑁍ࠬܓ💛","¿𑁍ࠬܓ🧡","¿𑁍ࠬܓ❤️","¿𑁍ࠬܓ🩷","¿𑁍ࠬܓ🤍","¿𑁍ࠬܓ🩶","¿𑁍ࠬܓ🖤","¿𑁍ࠬܓ🤎","¿𑁍ࠬܓ💜","¿𑁍ࠬܓ💙","¿𑁍ࠬܓ💚","¿𑁍ࠬܓ💛","¿𑁍ࠬܓ🧡","¿𑁍ࠬܓ❤️","¿𑁍ࠬܓ🩷","¿𑁍ࠬܓ🤍","¿𑁍ࠬܓ🩶","¿𑁍ࠬܓ🖤","¿𑁍ࠬܓ🤎","¿𑁍ࠬܓ💜","¿𑁍ࠬܓ💙","¿𑁍ࠬܓ💚","¿𑁍ࠬܓ💛","¿𑁍ࠬܓ🧡","¿𑁍ࠬܓ❤️"
]






CRASHNC_TEXTS = [
"𒐫" * 128,
"꧅" * 128,
]
# ── GLITCH NC 1 ──
GLITCH_NC_TEXTS = [
    "{target}𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ", 
    "{target}𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "{target}𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",

]

# ── GLITCH NC 2 ──
GLITCH_NC2_TEXTS = [
    "{target}💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ𒀱ꪳ💖𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "{target}❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ𒀱ꪳ❤️𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ𒀱ꪳ🧡𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ𒀱ꪳ💛𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ𒀱ꪳ💚𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ𒀱ꪳ💙𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ𒀱ꪳ💜𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ𒀱ꪳ🖤𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ𒀱ꪳ🤍𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ𒀱ꪳ🤎𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ𒀱ꪳ❤️‍🔥𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ𒀱ꪳ❤️‍🩹𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ𒀱ꪳ💓𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
    "{target}💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ𒀱ꪳ💟𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ", 
]

# ── LONG NC — one entry per heart emoji, runs in rush mode (random) ──
LONG_NC_TEXTS = [
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼ 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃  𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ོ☼𓂃 🌖❤️𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼ 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃  𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ོ☼𓂃 🌖🧡𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼ 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃  𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ོ☼𓂃 🌖💛𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼ 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃  𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ོ☼𓂃 🌖💚𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼ 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃  𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ོ☼𓂃 🌖💙𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼ 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃  𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ོ☼𓂃 🌖💜𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼ 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃  𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ོ☼𓂃 🌖🖤𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼ 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃  𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ོ☼𓂃 🌖🤍𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼ 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃  𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ོ☼𓂃 🌖🤎𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼ 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃  𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ོ☼𓂃 🌖🩷𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼ 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃  𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ོ☼𓂃 🌖🩶𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼ 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃  𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ོ☼𓂃 🌖💖𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼ 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃  𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ོ☼𓂃 🌖💗𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼ 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃  𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ོ☼𓂃 🌖💓𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼ 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃  𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ོ☼𓂃 🌖💞𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼ 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃  𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ོ☼𓂃 🌖💕𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼ 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃  𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ོ☼𓂃 🌖💟𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼ 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃  𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ོ☼𓂃 🌖❣️𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼ 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃  𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ོ☼𓂃 🌖💔𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼ 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃  𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ོ☼𓂃 🌖💝𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼ 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃  𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ོ☼𓂃 🌖💘𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼ 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃  𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ོ☼𓂃 🌖❤️‍🔥𓂃 ᑕᕼᗩᗰᗩᖇ",
    "{target}‧₊˚❀༉‧₊˚.   𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼ 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃  𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ོ☼𓂃 🌖❤️‍🩹𓂃 ᑕᕼᗩᗰᗩᖇ",
]

# ── CRASH NC 1 — uses CRASHNC_LINES content, runs in rush mode (random) ──
CRASH_NC_TEXTS = [
    "{target}" + line if "{target}" not in line else line
    for line in CRASHNC_LINES
]
# Rebuild as proper formatted list (CRASHNC_LINES may have long crash strings)
CRASH_NC_TEXTS = []
for _cl in CRASHNC_LINES:
    _entry = ("{target}" + _cl) if "{target}" not in _cl else _cl
    CRASH_NC_TEXTS.append(_entry[:255])
del _cl, _entry

# ── CRASH NC 2 — emoji pool rotates each rename cycle ──
_CRASH_NC2_POOL = ["🌌","✨","💎","🦄","🔮","🕊️","⭐","🌟","💫","🌈","🔥","⚡","🌙","🌠","💥","🌊","🎆","🎇","✴️","🪄"]
CRASH_NC2_TEXTS = []
for _i in range(len(_CRASH_NC2_POOL)):
    _rot = _CRASH_NC2_POOL[_i:] + _CRASH_NC2_POOL[:_i]
    _pat = "𒈙" + "𒈙".join(_rot[:6])
    CRASH_NC2_TEXTS.append(("{target}" + (_pat + "𒈙") * 6)[:255])
del _i, _rot, _pat



NC_TEXTS_MAP: Dict[int, list] = {
    1: NC1_TEXTS,
    2: NC2_TEXTS,
    3: NC3_TEXTS,
    4: NC4_TEXTS,
    5: NC5_TEXTS,
}

NC_EMOJIS = [
    "🦋⃟🌑", "🦋⃟🌒", "🦋⃟🌔", "🦋⃟🌕",
    "🦋⃟🌖", "🦋⃟🌗", "🦋⃟🌘", "🦋⃟🪐",
    "🦋⃟🌍", "🦋⃟🌎", "🦋⃟🌙", "🦋⃟☄️",
    "🦋⃟🌑", "🦋⃟🌒", "🦋⃟🌔", "🦋⃟🌕",
    "🦋⃟🌖", "🦋⃟🌗", "🦋⃟🌘", "🦋⃟🪐",
    "🦋⃟🌍", "🦋⃟🌎", "🦋⃟🌙", "🦋⃟☄️",
    "🦋⃟🫧",
]

def _to_mono(s: str) -> str:
    """Convert ASCII letters/digits to Unicode Mathematical Monospace."""
    out = []
    for c in s:
        if 'A' <= c <= 'Z':
            out.append(chr(0x1D670 + ord(c) - 65))
        elif 'a' <= c <= 'z':
            out.append(chr(0x1D68A + ord(c) - 97))
        elif '0' <= c <= '9':
            out.append(chr(0x1D7F6 + ord(c) - 48))
        else:
            out.append(c)
    return ''.join(out)


#                               LOGGING SYSTEM
# ==============================================================================

class ColorLogger:
    @staticmethod
    def info(msg):
        t = datetime.now().strftime("%H:%M:%S")
        print(f"\033[96m[{t}] INFO:\033[0m {msg}")

    @staticmethod
    def warn(msg):
        t = datetime.now().strftime("%H:%M:%S")
        print(f"\033[93m[{t}] WARN:\033[0m {msg}")

    @staticmethod
    def error(msg):
        t = datetime.now().strftime("%H:%M:%S")
        print(f"\033[91m[{t}] ERROR:\033[0m {msg}")

# ==============================================================================
#                                STATE MANAGEMENT
# ==============================================================================

class StateManager:
    def __init__(self):
        self.sudo_users = {OWNER_ID}
        self.load_sudo()
        self.bots = []
        self.apps = []
        
        self.active_chats = {}     
        self.swipe_data = {}       
        self.react_chats = {}
        self.global_react = False
        self.react_emoji = {}  
        self.reaction_pool = DEFAULT_REACTION_POOL.copy()  
        self.global_react_emoji = self.reaction_pool[0]  
        self.target_users = set()
        self.spam_users = set()
        self.media_cache = {}      
        self.start_time = time.time()
        self.commands_processed = 0

        self.burst_limit = DEFAULT_BURST_LIMIT 
        self.burst_delay = DEFAULT_BURST_DELAY
        self.switch_delay = DEFAULT_SWITCH_DELAY
        self.spam_delay = DEFAULT_SPAM_INTERVAL
        self.media_delay = DEFAULT_MEDIA_DELAY
        self.vn_delay = DEFAULT_VN_DELAY
        self.pic_delay = DEFAULT_PIC_DELAY
        self.rush_nc_delay = DEFAULT_RUSH_NC_SPEED
        
        self.injection_mode = {}  
        self.injection_delay = 3.0

        self.global_pic_chats = set()
        self.global_pic_data = None
        self.custom_spam_text = {}  # chat_id -> list of custom lines
        self.gameover_pic_data = None  # bytes of saved game-over pic
        self.slide_target_info = {}   # chat_id -> {"user_id": int, "msg_id": int, "username": str}

        os.makedirs("pics", exist_ok=True)
        os.makedirs("tts", exist_ok=True)

    def load_sudo(self):
        if os.path.exists(SUDO_FILE):
            try:
                with open(SUDO_FILE, "r") as f:
                    data = json.load(f)
                    self.sudo_users = set(int(x) for x in data)
                ColorLogger.info(f"Loaded {len(self.sudo_users)} sudo users.")
            except Exception as e:
                ColorLogger.error(f"Sudo file error: {e}")
                self.sudo_users = {OWNER_ID}

    def save_sudo(self):
        try:
            with open(SUDO_FILE, "w") as f:
                json.dump(list(self.sudo_users), f)
        except Exception as e:
            ColorLogger.error(f"Failed to save sudo: {e}")

    def is_active(self, chat_id, mode):
        return self.active_chats.get(chat_id, {}).get(mode, False)

    def set_active(self, chat_id, mode, status):
        if chat_id not in self.active_chats: self.active_chats[chat_id] = {}
        self.active_chats[chat_id][mode] = status
        if status:
            ColorLogger.info(f"Loop '{mode}' STARTED for {chat_id}")
        else:
            ColorLogger.info(f"Loop '{mode}' STOPPED for {chat_id}")

state = StateManager()

# --- NC TASK TRACKING ---
nc_tasks: Dict[int, dict] = {i: {} for i in range(1, 6)}
# Separate task tracking for new NC commands
new_nc_tasks: Dict[str, dict] = {k: {} for k in ["glitchnc", "glitchnc2", "crashnc", "crashnc2", "longnc"]}
_boost_state: dict = {}
_last_set_title: dict = {}

# ==============================================================================
#                                ATTACK ENGINES
# ==============================================================================

class BurstEngine:
    @staticmethod
    def generate_payload(mode, base_text):
        if "aninc" in mode:
            pool = ANINC_LINES if ANINC_LINES else NC_LINES
            return f"{base_text} {random.choice(pool)}"
        if "crashnc" in mode:
            pool = CRASHNC_LINES if CRASHNC_LINES else NC_LINES
            return f"{base_text} {random.choice(pool)}"
        if "ncemorush" in mode or "ncemo" in mode:
            return f"{base_text} {random.choice(NCEMO_EMOJIS)}"
        if "nctrush" in mode or "nct" in mode:
            t = datetime.now(pytz.timezone('Asia/Kolkata')).strftime("%I:%M:%S")
            return f"{base_text} {random.choice(NCEMO_EMOJIS)} {t}"
        # ncfrush, ncfight, ncf, ncloop, and all other modes → NC_LINES at max speed
        return f"{base_text} {random.choice(NC_LINES)}"

    @staticmethod
    async def run_swarm(chat_id, mode, base_text):
        if state.injection_mode.get(chat_id, False):
            ColorLogger.info(f"💉 INJECTION MODE: Waiting {state.injection_delay}s before starting renames...")
            await asyncio.sleep(state.injection_delay)
        
        ColorLogger.info(f"Swarm initialized for {chat_id} (Overlapping Burst: {state.burst_limit})")
        total_bots = len(state.bots)
        
        async def bot_burst_routine(index):
            if not state.is_active(chat_id, mode): return
            bot = state.bots[index % total_bots]
            limit = state.burst_limit
            trigger_point = limit - 1 if limit > 1 else 0

            for i in range(limit):
                if not state.is_active(chat_id, mode): break
                if state.injection_mode.get(chat_id, False):
                    await asyncio.sleep(0)
                
                if i == trigger_point and limit > 1:
                    asyncio.create_task(bot_burst_routine(index + 1))
                
                try:
                    text = BurstEngine.generate_payload(mode, base_text)
                    await bot.set_chat_title(chat_id, text)
                    await asyncio.sleep(state.burst_delay)
                except RetryAfter as e:
                    await asyncio.sleep(e.retry_after)
                    if i < limit - 1: asyncio.create_task(bot_burst_routine(index + 1))
                    break
                except BadRequest as e:
                    if "admin" in str(e).lower():
                        state.set_active(chat_id, mode, False)
                        return
                    continue 
                except Exception:
                    continue
            
            if limit <= 1 and state.is_active(chat_id, mode):
                asyncio.create_task(bot_burst_routine(index + 1))

        if state.bots:
            asyncio.create_task(bot_burst_routine(0))
            
        while state.is_active(chat_id, mode):
            await asyncio.sleep(0.05)

    @staticmethod
    async def run_rush_worker(bot, chat_id, mode, base_text):
        _err = 0
        while state.is_active(chat_id, mode):
            try:
                if state.injection_mode.get(chat_id, False):
                    await asyncio.sleep(0)

                text = BurstEngine.generate_payload(mode, base_text)
                await bot.set_chat_title(chat_id, text)
                _err = 0
                await asyncio.sleep(0)          # zero delay on success
            except RetryAfter as e:
                await asyncio.sleep(min(e.retry_after, 1.5))   # cap flood wait
            except (Forbidden, BadRequest):
                _err += 1
                await asyncio.sleep(0.02 * min(_err, 5))       # near-instant retry
            except Exception:
                _err += 1
                await asyncio.sleep(0.01 * min(_err, 10))      # tiny pause only

    @staticmethod
    async def launch(chat_id, mode, base_text):
        if not state.bots: return
        if state.injection_mode.get(chat_id, False):
            ColorLogger.info(f"💉 INJECTION MODE: Waiting {state.injection_delay}s before rush...")
            await asyncio.sleep(state.injection_delay)

        # All modes use parallel rush workers for maximum speed
        ColorLogger.info(f"🚀 LAUNCHING PARALLEL RUSH MODE for {chat_id} | mode={mode}")
        for bot in state.bots:
            asyncio.create_task(BurstEngine.run_rush_worker(bot, chat_id, mode, base_text))

class MediaWarfareEngine:
    @staticmethod
    async def pic_worker(bot, chat_id):
        if chat_id not in state.media_cache: return
        while state.is_active(chat_id, "pic"):
            try:
                await bot.set_chat_photo(chat_id, photo=state.media_cache[chat_id])
                await asyncio.sleep(state.media_delay) 
            except RetryAfter as e:
                await asyncio.sleep(e.retry_after)
            except Exception:
                await asyncio.sleep(2)

    @staticmethod
    async def launch_pic_rush(chat_id):
        if chat_id not in state.media_cache: return
        for bot in state.bots:
            asyncio.create_task(MediaWarfareEngine.pic_worker(bot, chat_id))

    @staticmethod
    async def voice_loop(chat_id, text):
        if not HAS_GTTS: return
        try:
            tts = gTTS(text=text, lang='hi')
            bio = io.BytesIO()
            tts.write_to_fp(bio)
            bio.seek(0)
            audio_data = bio.read()
        except Exception as e:
            ColorLogger.error(f"GTTS Generation Failed: {e}")
            return
        idx = 0
        while state.is_active(chat_id, "voice"):
            bot = state.bots[idx % len(state.bots)]
            try:
                f = io.BytesIO(audio_data)
                f.name = "voice.ogg"
                await bot.send_voice(chat_id, voice=f)
                await asyncio.sleep(2.5)
                idx += 1
            except Exception:
                idx += 1
                await asyncio.sleep(1)

    @staticmethod
    async def run_vn_spam(chat_id, file_path):
        if not os.path.exists(file_path): return
        try:
            with open(file_path, "rb") as f:
                data = f.read()
        except Exception: return
        idx = 0
        while state.is_active(chat_id, "vn_spam"):
            bot = state.bots[idx % len(state.bots)]
            idx += 1
            try:
                await bot.send_voice(chat_id, voice=data)
                await asyncio.sleep(state.vn_delay)
            except Exception:
                await asyncio.sleep(1)

    @staticmethod
    async def run_pic_spam(chat_id, file_path):
        if not os.path.exists(file_path): return
        try:
            with open(file_path, "rb") as f:
                data = f.read()
        except Exception: return
        idx = 0
        while state.is_active(chat_id, "pic_spam"):
            bot = state.bots[idx % len(state.bots)]
            idx += 1
            try:
                await bot.send_photo(chat_id, photo=data)
                await asyncio.sleep(state.pic_delay)
            except Exception:
                await asyncio.sleep(1)

class SpamEngine:
    @staticmethod
    async def run(chat_id, text):
        idx = 0
        while state.is_active(chat_id, "spamloop"):
            bot = state.bots[idx % len(state.bots)]
            try:
                await bot.send_message(chat_id, text)
                await asyncio.sleep(0)  # Maximum speed
                idx += 1
            except Exception:
                idx += 1
                await asyncio.sleep(0.05)  # bounded backoff

    @staticmethod
    async def run_target(chat_id, target_name):
        idx = 0
        while state.is_active(chat_id, "targetspam"):
            bot = state.bots[idx % len(state.bots)]
            try:
                custom = state.custom_spam_text.get(chat_id)
                pool = custom if custom else (SPAM_LINES if SPAM_LINES else NC_LINES)
                raw_line = random.choice(pool)
                line = raw_line.replace("{target}", f"@{target_name}")
                if "{target}" not in raw_line:
                    text = f"@{target_name} {line}\n" * 10
                else:
                    text = line
                await bot.send_message(chat_id, text)
                await asyncio.sleep(0)  # Maximum speed
                idx += 1
            except Exception:
                idx += 1
                await asyncio.sleep(0.05)  # bounded backoff


class SlideEngine:
    @staticmethod
    async def run(chat_id, target_name):
        idx = 0
        while state.is_active(chat_id, "slide"):
            bot = state.bots[idx % len(state.bots)]
            try:
                pool = SLIDE_LINES if SLIDE_LINES else (SLIDE_LINES + RAID_TEXTS)
                raw_line = random.choice(pool)
                # Use display name (not @mention) for target
                info = state.slide_target_info.get(chat_id)
                display_name = info.get("display_name", target_name) if info else target_name
                line = raw_line.replace("{target}", display_name)
                if "{target}" not in raw_line:
                    line = f"{display_name} {line}"
                # Reply to target's latest message if tracked
                reply_id = info["msg_id"] if info else None
                if reply_id:
                    try:
                        await bot.send_message(chat_id, line, reply_to_message_id=reply_id)
                    except Exception:
                        await bot.send_message(chat_id, line)
                else:
                    await bot.send_message(chat_id, line)
                await asyncio.sleep(0)  # Maximum speed
                idx += 1
            except RetryAfter as e:
                await asyncio.sleep(e.retry_after)
            except Exception:
                idx += 1
                await asyncio.sleep(0.05)  # bounded backoff


class GlobalPicEngine:
    @staticmethod
    async def run_global(pic_data: bytes):
        while state.is_active("GLOBAL", "globalpic"):
            tasks = []
            for chat_id in list(state.global_pic_chats):
                for bot in state.bots:
                    tasks.append(GlobalPicEngine._send_one(bot, chat_id, pic_data))
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            await asyncio.sleep(state.pic_delay)

    @staticmethod
    async def _send_one(bot, chat_id, pic_data: bytes):
        try:
            await bot.send_photo(chat_id, photo=pic_data)
        except RetryAfter as e:
            await asyncio.sleep(e.retry_after)
        except Exception:
            pass

# ==============================================================================
#                                COMMAND HANDLERS
# ==============================================================================

def only_sudo(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.effective_user: return
        if update.effective_user.id not in state.sudo_users: 
            ColorLogger.warn(f"Unauthorized command attempt by {update.effective_user.id}")
            return
        return await func(update, context)
    return wrapper

def only_owner(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.effective_user: return
        if update.effective_user.id != OWNER_ID: 
            ColorLogger.warn(f"Owner-only command attempt by {update.effective_user.id}")
            return
        return await func(update, context)
    return wrapper

async def auto_manage_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.chat_member: return
    new_status = update.chat_member.new_chat_member.status
    if new_status == ChatMember.ADMINISTRATOR:
        chat = update.chat_member.chat
        current_bot_id = context.bot.id
        ColorLogger.info(f"⚡ Admin Rights Detected in {chat.title} by {context.bot.username}")
        for bot in state.bots:
            if bot.id == current_bot_id: continue
            try:
                try:
                    await context.bot.unban_chat_member(chat.id, bot.id)
                except: pass 
                await context.bot.promote_chat_member(
                    chat_id=chat.id,
                    user_id=bot.id,
                    is_anonymous=FULL_RIGHTS.is_anonymous,
                    can_manage_chat=FULL_RIGHTS.can_manage_chat,
                    can_delete_messages=FULL_RIGHTS.can_delete_messages,
                    can_manage_video_chats=FULL_RIGHTS.can_manage_video_chats,
                    can_restrict_members=FULL_RIGHTS.can_restrict_members,
                    can_promote_members=FULL_RIGHTS.can_promote_members,
                    can_change_info=FULL_RIGHTS.can_change_info,
                    can_invite_users=FULL_RIGHTS.can_invite_users,
                    can_pin_messages=FULL_RIGHTS.can_pin_messages,
                    can_manage_topics=FULL_RIGHTS.can_manage_topics
                )
                await asyncio.sleep(0.1)
            except Exception:
                continue

# --- COMMANDS ---

@only_sudo
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return

    # ── Phase 1: ALPHA Booting UI ──
    h_msg = await update.message.reply_text("🔄 **ALPHA Booting UI...**", parse_mode="Markdown")
    for frame in ["▰▱▱▱▱▱▱ 15%", "▰▰▰▱▱▱▱ 45%", "▰▰▰▰▰▱▱ 80%", "▰▰▰▰▰▰▰ 100%"]:
        await asyncio.sleep(0.2)
        try: await h_msg.edit_text(frame)
        except: pass

    # ── Phase 2: menu reveal ──
    txt = (
        "╭──────────────────╮\n"
        "│ ⚡ ALPHA GOD SYSTEM ⚡\n"
        "│        Premium Commands \n"
        "╰──────────────────╯\n"
        "\n"
        "❖ SYSTEM\n"
        "│\n"
        "├ • -ping         ➜ Latency \n"
        "└ • -sts          ➜ Status Panel\n"
        "\n"
        "──────────────────────────────────────\n"
        "\n"
        "❖ NC ARSENAL\n"
        "│\n"
        "├ • -nc1 ... -nc5    ➜ NC Styles\n"
        "├ • -glitchnc         ➜ Glitch NC I\n"
        "├ • -glitchnc2       ➜ Glitch NC II\n"
        "├ • -crashnc         ➜ Crash NC I \n"
        "├ • -crashnc2       ➜ Crash NC II \n"
        "├ • -longnc           ➜ Long NC\n"
        "└ • -aninc             ➜ Ani NC\n"
        "\n"
        "──────────────────────────────────────\n"
        "\n"
        "❖ RUSH WAR\n"
        "│\n"
        "├ • -ncfrush      ➜ Fast Rush\n"
        "├ • -nctrush      ➜ Time Rush\n"
        "├ • -ncemorush    ➜ Emoji Rush\n"
        "└ • -stopnc       ➜ Kill All NC\n"
        "\n"
        "──────────────────────────────────────\n"
        "\n"
        "❖ RAIDS\n"
        "│\n"
        "├ • -ncloop     ➜ Standard Nc\n"
        "├ • -ncemo     ➜ Emoji Raid\n"
        "├ • -ncf           ➜ Fast Fight\n"
        "└ • -burst        ➜ Burst Limit\n"
        "\n"
        "──────────────────────────────────────\n"
        "\n"
        "❖ STEALTH\n"
        "│\n"
        "├ • -purge        ➜ Silent Delete\n"
        "└ • -unpurge      ➜ Disable\n"
        "\n"
        "──────────────────────────────────────\n"
        "\n"
        "❖ MEDIA\n"
        "│\n"
        "├ • -pic         ➜ Picture Loop\n"
        "├ • -stoppic        ➜ Stop Picture\n"
        "├ • -voice            ➜ Voice Loop\n"
        "├ • -stopvoice    ➜ Stop Voice\n"
        "├ • -vn                 ➜ VN Loop\n"
        "├ • -stopvn       ➜ Stop VN\n"
        "├ • -picraid      ➜ Picture Raid\n"
        "└ • -stoppicraid  ➜ Stop Raid\n"
        "\n"
        "──────────────────────────────────────\n"
        "\n"
        "❖ TEXT OPS\n"
        "│\n"
        "├ • -spam\n"
        "├ • -setspam\n"
        "├ • -clearspam\n"
        "├ • -slide\n"
        "├ • -stopsm\n"
        "├ • -spamloop\n"
        "├ • -stopspam\n"
        "├ • -swp\n"
        "├ • -stp\n"
        "└ • -stopall      ➜ NUKE ALL\n"
        "\n"
        "──────────────────────────────────────\n"
        "\n"
        "❖ GLOBAL\n"
        "│\n"
        "├ • -setgameover\n"
        "├ • -gameover\n"
        "├ • -gpic\n"
        "├ • -stopgpic\n"
        "└ • -addchat\n"
        "\n"
        "──────────────────────────────────────\n"
        "\n"
        "❖ CONFIG / ADMIN\n"
        "│\n"
        "├ • -setdelay\n"
        "├ • -setpool\n"
        "├ • -react\n"
        "├ • -globalreact\n"
        "├ • -upall\n"
        "├ • -downall\n"
        "├ • -promoteall\n"
        "├ • -addsudo\n"
        "├ • -delsudo\n"
        "├ • -addall\n"
        "└ • -ijt on/off\n"
        "\n"
        "╭──────────────────╮\n"
        "│ OWNER : Alpha Bhagwan\n"
        "│ POWER * SPEED * CONTROL\n"
        "╰──────────────────╯"
    )
    try:
        await h_msg.edit_text(txt)
    except Exception:
        await update.message.reply_text(txt)

@only_sudo
async def injection_toggle_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    args = context.args
    
    if not args:
        is_on = state.injection_mode.get(chat_id, False)
        status = "ON" if is_on else "OFF"
        if context.bot.id == state.bots[0].id:
            await update.message.reply_text(f"💉 IJT: {status}")
        return
    
    toggle = args[0].lower()
    
    if toggle == "on":
        state.injection_mode[chat_id] = True
        if context.bot.id == state.bots[0].id:
            await update.message.reply_text("✅ Injection ON")
    elif toggle == "off":
        state.injection_mode[chat_id] = False
        if context.bot.id == state.bots[0].id:
            await update.message.reply_text("🛑 Injection OFF")
    else:
        if context.bot.id == state.bots[0].id:
            await update.message.reply_text("❌ -ijt on/off")

@only_sudo
async def set_delay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    args = context.args
    if not args or len(args) < 2:
        await update.message.reply_text("Usage: `-setdelay <type> <seconds>`")
        return
    dtype = args[0].lower()
    try:
        val = float(args[1])
        if val < 0: val = 0
    except ValueError:
        await update.message.reply_text("❌ Value must be a number.")
        return

    if dtype == "burst": state.burst_delay = val
    elif dtype == "switch": state.switch_delay = val
    elif dtype == "spam": state.spam_delay = val
    elif dtype == "media": state.media_delay = val
    elif dtype == "vn": state.vn_delay = val
    elif dtype == "pic": state.pic_delay = val
    elif dtype == "rushnc": state.rush_nc_delay = val
    
    await update.message.reply_text(f"✅ {dtype.upper()} Delay set to: {val}s")

@only_sudo
async def set_burst_limit_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    args = context.args
    if not args:
        await update.message.reply_text("Usage: `-burst <number>`")
        return
    try:
        val = int(args[0])
        if val < 1: val = 1
        state.burst_limit = val
        await update.message.reply_text(f"🔥 **Burst Limit set to: {val}**\n(Next bot triggers at {val-1})")
    except ValueError:
        await update.message.reply_text("❌ Value must be an integer.")

@only_sudo
async def global_react_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        state.global_react = not state.global_react
        status = "ON" if state.global_react else "OFF"
        if context.bot.id == state.bots[0].id:
            await update.message.reply_text(f"🌎 **Global Reaction is now {status}** (Emoji: {state.global_react_emoji})")
    else:
        emoji = context.args[0]
        state.global_react_emoji = emoji
        state.global_react = True
        if context.bot.id == state.bots[0].id:
            await update.message.reply_text(f"🌎 **Global Reaction Enabled with emoji: {emoji}**")

@only_sudo
async def vn_spam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message.reply_to_message
    if not msg or not msg.voice:
        if context.bot.id == state.bots[0].id: await update.message.reply_text("⚠️ Reply to a voice note.")
        return
    chat_id = update.message.chat_id
    file_id = msg.voice.file_id
    file_path = os.path.join("tts", f"vn_{chat_id}.ogg")
    if context.bot.id == state.bots[0].id:
        try:
            v_file = await context.bot.get_file(file_id)
            await v_file.download_to_drive(file_path)
            state.set_active(chat_id, "vn_spam", True)
            asyncio.create_task(MediaWarfareEngine.run_vn_spam(chat_id, file_path))
            await update.message.reply_text(f"🔊 **Saved & Spanning VN ({state.vn_delay}s)**")
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {e}")

@only_sudo
async def stop_vn_spam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.set_active(update.message.chat_id, "vn_spam", False)
    if context.bot.id == state.bots[0].id: await update.message.reply_text("🛑 **VN Spam Stopped**")

@only_sudo
async def pic_spam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message.reply_to_message
    if not msg or not msg.photo:
        if context.bot.id == state.bots[0].id: await update.message.reply_text("⚠️ Reply to a photo.")
        return
    chat_id = update.message.chat_id
    file_id = msg.photo[-1].file_id
    file_path = os.path.join("pics", f"pic_{chat_id}.jpg")
    if context.bot.id == state.bots[0].id:
        try:
            p_file = await context.bot.get_file(file_id)
            await p_file.download_to_drive(file_path)
            state.set_active(chat_id, "pic_spam", True)
            asyncio.create_task(MediaWarfareEngine.run_pic_spam(chat_id, file_path))
            await update.message.reply_text(f"🖼️ **Saved & Spanning Pic ({state.pic_delay}s)**")
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {e}")

@only_sudo
async def stop_pic_spam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.set_active(update.message.chat_id, "pic_spam", False)
    if context.bot.id == state.bots[0].id: await update.message.reply_text("🛑 **Pic Spam Stopped**")

@only_sudo
async def nc_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Only lead bot processes this command — prevents every bot resetting state
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id
    txt = update.message.text or update.message.caption or ""
    for prefix in CMD_PREFIXES:
        if txt.startswith(prefix):
            txt = txt[len(prefix):]
            break

    cmd = txt.split()[0].lower()
    args = context.args
    base = " ".join(args) if args else "PRVR"

    mode = "ncfight"
    if "ncfrush" in cmd: mode = "ncfrush"
    elif "nctrush" in cmd: mode = "nctrush"
    elif "ncemorush" in cmd: mode = "ncemorush"
    elif "ncemo" in cmd: mode = "ncemo"
    elif "nct" in cmd: mode = "nct"
    elif "ncloop" in cmd: mode = "ncloop"
    elif "aninc" in cmd: mode = "aninc"
    elif "crashnc" in cmd: mode = "crashnc"

    state.set_active(chat_id, mode, False)
    await asyncio.sleep(0)
    state.set_active(chat_id, mode, True)

    await BurstEngine.launch(chat_id, mode, base)
    await update.message.reply_text("✅ Started")

@only_sudo
async def nc_stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id

    # ── Stop state-based rush / fight modes (every bot updates its own state) ──
    if chat_id in state.active_chats:
        for k in ["ncfight", "ncemo", "nct", "ncloop", "ncfrush", "nctrush", "ncemorush",
                  "aninc", "slide", "targetspam", "spamloop"]:
            state.active_chats[chat_id][k] = False

    # ── Cancel task-based NC loops (nc1–nc5, glitch/crash/longnc) — lead bot only ──
    if context.bot.id == state.bots[0].id:
        for nc_num in range(1, 6):
            if chat_id in nc_tasks[nc_num]:
                for task in nc_tasks[nc_num][chat_id].values():
                    task.cancel()
                nc_tasks[nc_num][chat_id] = {}
        for nk in ["glitchnc", "glitchnc2", "crashnc", "crashnc2", "longnc"]:
            if chat_id in new_nc_tasks[nk]:
                for task in new_nc_tasks[nk][chat_id].values():
                    task.cancel()
                new_nc_tasks[nk][chat_id] = {}
        _boost_state.pop(chat_id, None)
        _last_set_title.pop(chat_id, None)
        await update.message.reply_text("🛑 All NC Stopped")

# ═══════════════════════════════════════════════
#  NC1-NC10 HELPER FUNCTIONS
# ═══════════════════════════════════════════════

def stylize_name(name: str) -> str:
    """Convert a plain name to Unicode monospace style."""
    return _to_mono(name)

async def nc_bot_loop(bot, chat_id: int, base: str, texts: list, idx: int):
    """Single-bot loop: cycles NC texts at maximum speed with minimal backoff."""
    _consec_err = 0
    try:
        while True:
            try:
                text = texts[idx % len(texts)]
                title = (text.replace("{target}", base) if "{target}" in text else f"{base} {text}")[:255]
                await bot.set_chat_title(chat_id, title)
                _last_set_title[chat_id] = title
                _consec_err = 0
                await asyncio.sleep(0)          # yield — no delay on success
            except RetryAfter as e:
                # Respect Telegram flood wait but cap at 2s to avoid long freezes
                await asyncio.sleep(min(e.retry_after, 2.0))
            except (Forbidden, BadRequest):
                # Permission hiccup — retry almost immediately
                _consec_err += 1
                await asyncio.sleep(0.02 * min(_consec_err, 5))
            except Exception:
                # Unknown error — tiny pause to prevent tight spin on hard fails
                _consec_err += 1
                await asyncio.sleep(0.01 * min(_consec_err, 10))
            idx += 1
    except asyncio.CancelledError:
        pass

async def nc_bot_rush_loop(bot, chat_id: int, base: str, texts: list):
    """Rush mode loop: picks random text (no sequence) at state.rush_nc_delay speed."""
    _consec_err = 0
    try:
        while True:
            try:
                text = random.choice(texts)
                title = (text.replace("{target}", base) if "{target}" in text else f"{base} {text}")[:255]
                await bot.set_chat_title(chat_id, title)
                _last_set_title[chat_id] = title
                _consec_err = 0
                await asyncio.sleep(state.rush_nc_delay)
            except RetryAfter as e:
                await asyncio.sleep(min(e.retry_after, 2.0))
            except (Forbidden, BadRequest):
                _consec_err += 1
                await asyncio.sleep(0.02 * min(_consec_err, 5))
            except Exception:
                _consec_err += 1
                await asyncio.sleep(0.01 * min(_consec_err, 10))
    except asyncio.CancelledError:
        pass

# ═══════════════════════════════════════════════
#              NC COMMANDS (/nc1 — /nc10)
# ═══════════════════════════════════════════════
def _make_nc_cmd(nc_num: int):
    @only_sudo
    async def nc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
        # Only the lead bot processes the command and sends response
        if context.bot.id != state.bots[0].id: return
        if not context.args:
            return await update.message.reply_text(f"🌙 Usage» NC{nc_num} ‹name› 🌹")
        base = stylize_name(" ".join(context.args))
        chat_id = update.message.chat_id
        texts = NC_TEXTS_MAP[nc_num]

        # Cancel any existing NC tasks for this nc_num in this chat first
        if chat_id in nc_tasks[nc_num]:
            for task in nc_tasks[nc_num][chat_id].values():
                task.cancel()
        nc_tasks[nc_num][chat_id] = {}

        # Launch ALL bots in parallel (same as Rush mode) with staggered start index
        for i, bot in enumerate(state.bots):
            key = getattr(bot, "token", str(id(bot)))
            task = asyncio.create_task(
                nc_bot_loop(bot, chat_id, base, texts, i)
            )
            nc_tasks[nc_num][chat_id][key] = task

        await update.message.reply_text(f"🌹 NC{nc_num} Started 👑")
    nc_cmd.__name__ = f"nc{nc_num}_cmd"
    return nc_cmd


nc1_cmd  = _make_nc_cmd(1)
nc2_cmd  = _make_nc_cmd(2)
nc3_cmd  = _make_nc_cmd(3)
nc4_cmd  = _make_nc_cmd(4)
nc5_cmd  = _make_nc_cmd(5)


def _make_new_nc_cmd(cmd_key: str, texts_list: list, label: str):
    @only_sudo
    async def cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if context.bot.id != state.bots[0].id: return
        if not context.args:
            return await update.message.reply_text(f"Usage: -{cmd_key} <name>")
        base = stylize_name(" ".join(context.args))
        chat_id = update.message.chat_id

        # Cancel existing tasks for this cmd in this chat
        if chat_id in new_nc_tasks[cmd_key]:
            for task in new_nc_tasks[cmd_key][chat_id].values():
                task.cancel()
        new_nc_tasks[cmd_key][chat_id] = {}

        # Launch all bots in RUSH MODE — random selection, no sequence
        for bot in state.bots:
            key = getattr(bot, "token", str(id(bot)))
            task = asyncio.create_task(
                nc_bot_rush_loop(bot, chat_id, base, texts_list)
            )
            new_nc_tasks[cmd_key][chat_id][key] = task

        await update.message.reply_text(f"⚡ {label} Started (Rush Mode | Speed: {state.rush_nc_delay}s)")
    cmd.__name__ = f"{cmd_key}_cmd"
    return cmd


glitchnc_cmd  = _make_new_nc_cmd("glitchnc",  GLITCH_NC_TEXTS,  "GlitchNC")
glitchnc2_cmd = _make_new_nc_cmd("glitchnc2", GLITCH_NC2_TEXTS, "GlitchNC2")
crashnc_cmd   = _make_new_nc_cmd("crashnc",   CRASH_NC_TEXTS,   "CrashNC")
crashnc2_cmd  = _make_new_nc_cmd("crashnc2",  CRASH_NC2_TEXTS,  "CrashNC2")
longnc_cmd    = _make_new_nc_cmd("longnc",    LONG_NC_TEXTS,    "LongNC")


@only_sudo
async def stopnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Only lead bot cancels tasks and sends response
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id
    stopped = False
    for nc_num in range(1, 6):
        if chat_id in nc_tasks[nc_num]:
            for task in nc_tasks[nc_num][chat_id].values():
                task.cancel()
            nc_tasks[nc_num][chat_id] = {}
            stopped = True
    for nk in ["glitchnc", "glitchnc2", "crashnc", "crashnc2", "longnc"]:
        if chat_id in new_nc_tasks[nk]:
            for task in new_nc_tasks[nk][chat_id].values():
                task.cancel()
            new_nc_tasks[nk][chat_id] = {}
            stopped = True
    if stopped:
        _boost_state.pop(chat_id, None)
        _last_set_title.pop(chat_id, None)
        await update.message.reply_text("⚡ All NC Loops Stopped")
    else:
        await update.message.reply_text("🤍 No NC Loop Active")


@only_sudo
async def pic_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message.reply_to_message
    if not msg or not msg.photo:
        if context.bot.id == state.bots[0].id: await update.message.reply_text("⚠️ Reply to photo")
        return

    if context.bot.id == state.bots[0].id:
        f = await msg.photo[-1].get_file()
        b = io.BytesIO()
        await f.download_to_memory(b)
        b.seek(0)
        state.media_cache[update.message.chat_id] = b.read()
        
        state.set_active(update.message.chat_id, "pic", True)
        await MediaWarfareEngine.launch_pic_rush(update.message.chat_id)
        await update.message.reply_text(f"🖼️ **PARALLEL PFP RUSH Started ({state.media_delay}s)**")

@only_sudo
async def stop_pic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.set_active(update.message.chat_id, "pic", False)
    if context.bot.id == state.bots[0].id: await update.message.reply_text("🛑 **PFP Rush Stopped**")

@only_sudo
async def voice_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not HAS_GTTS:
        if context.bot.id == state.bots[0].id: await update.message.reply_text("❌ gTTS Missing")
        return
    if not context.args: return
    
    state.set_active(update.message.chat_id, "voice", True)
    if context.bot.id == state.bots[0].id:
        asyncio.create_task(MediaWarfareEngine.voice_loop(update.message.chat_id, " ".join(context.args)))
        await update.message.reply_text("🎤 **Voice Started**")

@only_sudo
async def stop_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.set_active(update.message.chat_id, "voice", False)
    if context.bot.id == state.bots[0].id: await update.message.reply_text("🛑 **Voice Stopped**")

@only_sudo
async def spamloop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if not args: return
    
    try:
        lines = int(args[-1])
        txt_parts = args[:-1]
        if not txt_parts:
            txt_parts = [str(lines)]
            lines = 10 
        else:
            if lines < 1: lines = 1
    except ValueError:
        lines = 10
        txt_parts = args

    text = " ".join(txt_parts)
    payload = (text + "\n") * lines
    
    state.set_active(update.message.chat_id, "spamloop", True)
    if context.bot.id == state.bots[0].id:
        asyncio.create_task(SpamEngine.run(update.message.chat_id, payload))
        await update.message.reply_text(f"🌀 **Spam Loop ({lines} lines) Started**")

@only_sudo
async def stop_spamloop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    state.set_active(chat_id, "spamloop", False)
    state.set_active(chat_id, "targetspam", False)
    if context.bot.id == state.bots[0].id: await update.message.reply_text("🛑 **Spam Stopped**")

@only_sudo
async def setspam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id

    if not context.args:
        current = state.custom_spam_text.get(chat_id)
        if current:
            preview = "\n".join(f"  {i+1}. {l}" for i, l in enumerate(current[:5]))
            more = f"\n  ...+{len(current)-5} more" if len(current) > 5 else ""
            await update.message.reply_text(
                f"📋 **Current spam texts ({len(current)} lines):**\n{preview}{more}\n\n"
                f"Use `-setspam your text` to set new text\n"
                f"Use `-clearspam` to remove custom text"
            )
        else:
            await update.message.reply_text(
                "📋 **No custom spam text set.**\n"
                "Using `SPAM_LINES` from file (or `NC_LINES` if empty).\n\n"
                "Usage: `-setspam line1 | line2 | line3`\n"
                "Each `|` creates a new separate spam line."
            )
        return

    raw = " ".join(context.args)
    lines = [l.strip() for l in raw.split("|") if l.strip()]
    if not lines:
        await update.message.reply_text("❌ No valid text found.")
        return

    state.custom_spam_text[chat_id] = lines
    preview = "\n".join(f"  {i+1}. {l}" for i, l in enumerate(lines))
    await update.message.reply_text(
        f"✅ **Spam text updated! ({len(lines)} line{'s' if len(lines)>1 else ''})**\n\n"
        f"{preview}\n\n"
        f"💡 Tip: Use `|` to separate multiple lines.\n"
        f"Now run `-spam {{target}}` to use it."
    )

@only_sudo
async def clearspam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id
    if chat_id in state.custom_spam_text:
        del state.custom_spam_text[chat_id]
        await update.message.reply_text("🗑 **Custom spam text cleared.**\nFalling back to `SPAM_LINES` / `NC_LINES`.")
    else:
        await update.message.reply_text("ℹ️ No custom spam text was set for this chat.")

@only_sudo
async def target_spam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    if not context.args:
        await update.message.reply_text("❌ Usage: `-spam {target}`\nExample: `-spam username`")
        return
    target_name = context.args[0].lstrip("@")
    chat_id = update.message.chat_id
    state.set_active(chat_id, "targetspam", False)
    await asyncio.sleep(0.2)
    state.set_active(chat_id, "targetspam", True)
    state.global_pic_chats.add(chat_id)
    asyncio.create_task(SpamEngine.run_target(chat_id, target_name))
    await update.message.reply_text(f"🌀 **SPAM STARTED** → @{target_name}\n⚡ Auto-text repeating...")

@only_sudo
async def slide_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id
    target_name = None

    # Priority 1: reply to a message → target that user
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        target_name = update.message.reply_to_message.from_user.username
        if not target_name:
            target_name = str(update.message.reply_to_message.from_user.id)

    # Priority 2: username passed as argument
    elif context.args:
        target_name = context.args[0].lstrip("@")

    if not target_name:
        await update.message.reply_text(
            "❌ Usage:\n"
            "• Reply to a message → `-slide`\n"
            "• Or type username → `-slide username`"
        )
        return

    state.set_active(chat_id, "slide", False)
    await asyncio.sleep(0.2)
    state.set_active(chat_id, "slide", True)
    state.global_pic_chats.add(chat_id)
    # Store target info for reply-to sliding
    target_user_id = None
    initial_msg_id = None
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        target_user_id = update.message.reply_to_message.from_user.id
        initial_msg_id = update.message.reply_to_message.message_id
    # Determine display name: use first_name if available, else username
    display_name = target_name
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        fu = update.message.reply_to_message.from_user
        display_name = fu.first_name or fu.username or target_name
    state.slide_target_info[chat_id] = {
        "user_id": target_user_id,
        "msg_id": initial_msg_id,
        "username": target_name,
        "display_name": display_name
    }
    asyncio.create_task(SlideEngine.run(chat_id, target_name))
    await update.message.reply_text(f"🎯 **SLIDE STARTED** → @{target_name}\n💥 Har message pe reply slide active...")
@only_sudo
async def stop_slide_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    state.set_active(chat_id, "slide", False)
    state.set_active(chat_id, "targetspam", False)
    state.slide_target_info.pop(chat_id, None)
    if context.bot.id == state.bots[0].id:
        await update.message.reply_text("🛑 **Slide / Spam Stopped**")

@only_sudo
async def setgameover_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    msg = update.message.reply_to_message
    if not msg or not msg.photo:
        await update.message.reply_text("⚠️ Reply to a photo to set it as game over pic.\nUsage: reply to photo → `-setgameover`")
        return
    try:
        f = await msg.photo[-1].get_file()
        b = io.BytesIO()
        await f.download_to_memory(b)
        b.seek(0)
        state.gameover_pic_data = b.read()
        await update.message.reply_text("✅ **Game Over pic saved!**\nUse `-gameover` to send it.")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

@only_sudo
async def gameover_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id
    if not state.gameover_pic_data:
        await update.message.reply_text("⚠️ No game over pic set. Reply to a photo and use `-setgameover` first.")
        return
    try:
        ist = pytz.timezone('Asia/Kolkata')
        now = datetime.now(ist)
        date_str = now.strftime("%d %B %Y")
        time_str = now.strftime("%I:%M:%S %p")
        caption = (
        f"📅  Dᴀᴛᴇ  :  {date_str}\n"
        f"⏰  Tɪᴍᴇ  :  {time_str}\n\n"
        f"╭──────────────────╮\n"
        f"     🎮 ɢᴀᴍᴇ ᴏᴠᴇʀ ʙʏ\n\n"
        f"   ✦ ~𝐀ʟᴘʜᴀ ʙʜᴀɢᴡᴀɴ🚩 ✦\n"
        f"╰──────────────────╯"
        )
        await context.bot.send_photo(chat_id, photo=state.gameover_pic_data, caption=caption)
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

@only_sudo
async def stopall_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    all_modes = [
        "ncfight", "ncemo", "nct", "ncloop", "ncfrush", "nctrush", "ncemorush",
        "aninc", "crashnc", "slide", "targetspam", "spamloop", "pic", "vn_spam", "pic_spam", "voice", "purge"
    ]
    if chat_id not in state.active_chats:
        state.active_chats[chat_id] = {}
    for mode in all_modes:
        state.active_chats[chat_id][mode] = False
    if context.bot.id == state.bots[0].id:
        await update.message.reply_text("🛑 **ALL STOPPED** — Spam, Slide, NC, Pic, VN, Voice all killed.")

@only_sudo
async def gpic_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    msg = update.message.reply_to_message
    if not msg or not msg.photo:
        if state.global_pic_data:
            if not state.is_active("GLOBAL", "globalpic"):
                state.set_active("GLOBAL", "globalpic", True)
                asyncio.create_task(GlobalPicEngine.run_global(state.global_pic_data))
                await update.message.reply_text(f"🖼️ **GLOBAL PIC ACTIVE** → {len(state.global_pic_chats)} chats")
            else:
                await update.message.reply_text("⚠️ Already running. Use `-stopgpic` to stop.")
        else:
            await update.message.reply_text("⚠️ Reply to a photo to set the global pic first.")
        return
    try:
        f = await msg.photo[-1].get_file()
        b = io.BytesIO()
        await f.download_to_memory(b)
        b.seek(0)
        state.global_pic_data = b.read()
        if not state.global_pic_chats:
            state.global_pic_chats = set(
                cid for cid, modes in state.active_chats.items()
                if any(modes.values())
            )
        state.set_active("GLOBAL", "globalpic", True)
        asyncio.create_task(GlobalPicEngine.run_global(state.global_pic_data))
        await update.message.reply_text(
            f"🖼️ **GLOBAL PIC SAVED & FIRED**\n"
            f"💥 Sliding across {len(state.global_pic_chats)} chats\n"
            f"🛑 Use `-stopgpic` to stop"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

@only_sudo
async def stop_gpic_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.set_active("GLOBAL", "globalpic", False)
    if context.bot.id == state.bots[0].id:
        await update.message.reply_text("🛑 **Global Pic Stopped**")

@only_sudo
async def addchat_gpic_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id
    state.global_pic_chats.add(chat_id)
    await update.message.reply_text(f"✅ Chat `{chat_id}` added to global pic targets.\nTotal: {len(state.global_pic_chats)}")

@only_sudo
async def react_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if not context.args:
        state.react_chats[chat_id] = True
        emoji = state.react_emoji.get(chat_id, random.choice(state.reaction_pool))
        if context.bot.id == state.bots[0].id: 
            await update.message.reply_text(f"🤣 **Reaction Active** (Emoji: {emoji})")
    else:
        emoji = context.args[0]
        state.react_emoji[chat_id] = emoji
        state.react_chats[chat_id] = True
        if context.bot.id == state.bots[0].id: 
            await update.message.reply_text(f"🤣 **Reaction Active with emoji: {emoji}**")

@only_sudo
async def stop_react(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.react_chats[update.message.chat_id] = False
    if context.bot.id == state.bots[0].id: await update.message.reply_text("😐 **Reaction OFF**")

@only_sudo
async def setpool_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        pool_str = " ".join(state.reaction_pool)
        if context.bot.id == state.bots[0].id:
            await update.message.reply_text(f"🤣 **Current Pool:** {pool_str}\nUsage: `-setpool 🤣 😂 🔥`", parse_mode="Markdown")
        return
    
    state.reaction_pool = context.args.copy()
    state.global_react_emoji = state.reaction_pool[0]
    pool_str = " ".join(state.reaction_pool)
    if context.bot.id == state.bots[0].id:
        await update.message.reply_text(f"✅ **Pool Set:** {pool_str}")

@only_sudo
async def swipe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.args:
        prefix = " ".join(context.args)
        state.swipe_data[update.message.chat_id] = prefix
        msg = f"⚡ **Swipe Active with Prefix:** {prefix}"
    else:
        state.swipe_data[update.message.chat_id] = "ONLY_RAID_TEXT"
        msg = f"⚡ **Swipe Active (Using Raid Texts Only)**"

    if context.bot.id == state.bots[0].id: await update.message.reply_text(msg)

@only_sudo
async def stop_swipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.chat_id in state.swipe_data: del state.swipe_data[update.message.chat_id]
    state.target_users.clear()
    state.spam_users.clear()
    if context.bot.id == state.bots[0].id: await update.message.reply_text("🛑 **Swipe/Targets Cleared**")

@only_sudo
async def target_slide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        state.target_users.add(update.message.reply_to_message.from_user.id)
        if context.bot.id == state.bots[0].id: await update.message.reply_text("🎯 **Locked**")

@only_sudo
async def spam_slide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        state.spam_users.add(update.message.reply_to_message.from_user.id)
        if context.bot.id == state.bots[0].id: await update.message.reply_text("💥 **Spam Locked**")

@only_sudo
async def addall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    try:
        chat_id = update.message.chat_id
        # Export a fresh invite link that any bot can use to join
        link = await context.bot.export_chat_invite_link(chat_id)
        await update.message.reply_text("🔄 **Joining All Bots...**")

        joined = 0
        for app in state.apps:
            if app.bot.id == context.bot.id:
                continue
            try:
                # Each bot joins via its own token using the invite link
                try:
                    await app.bot.join_chat(link)
                except Exception:
                    pass
                joined += 1
                await asyncio.sleep(0.05)
                # Promote the newly joined bot to admin
                try:
                    await context.bot.promote_chat_member(
                        chat_id=chat_id,
                        user_id=app.bot.id,
                        is_anonymous=FULL_RIGHTS.is_anonymous,
                        can_manage_chat=FULL_RIGHTS.can_manage_chat,
                        can_delete_messages=FULL_RIGHTS.can_delete_messages,
                        can_manage_video_chats=FULL_RIGHTS.can_manage_video_chats,
                        can_restrict_members=FULL_RIGHTS.can_restrict_members,
                        can_promote_members=FULL_RIGHTS.can_promote_members,
                        can_change_info=FULL_RIGHTS.can_change_info,
                        can_invite_users=FULL_RIGHTS.can_invite_users,
                        can_pin_messages=FULL_RIGHTS.can_pin_messages,
                        can_manage_topics=FULL_RIGHTS.can_manage_topics
                    )
                except Exception:
                    pass
                await asyncio.sleep(0.05)
            except Exception:
                pass

        await update.message.reply_text(f"✅ **Done! Bots Joined & Promoted: {joined}**")
    except Exception as e:
        await update.message.reply_text(f"❌ {e}")

@only_sudo
async def upall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id
    await update.message.reply_text("⚡ **Promoting All Bots (Full Rights)...**")
    
    count = 0
    for bot in state.bots:
        if bot.id == context.bot.id: continue
        try:
            await context.bot.promote_chat_member(
                chat_id=chat_id,
                user_id=bot.id,
                is_anonymous=FULL_RIGHTS.is_anonymous,
                can_manage_chat=FULL_RIGHTS.can_manage_chat,
                can_delete_messages=FULL_RIGHTS.can_delete_messages,
                can_manage_video_chats=FULL_RIGHTS.can_manage_video_chats,
                can_restrict_members=FULL_RIGHTS.can_restrict_members,
                can_promote_members=FULL_RIGHTS.can_promote_members,
                can_change_info=FULL_RIGHTS.can_change_info,
                can_invite_users=FULL_RIGHTS.can_invite_users,
                can_pin_messages=FULL_RIGHTS.can_pin_messages,
                can_manage_topics=FULL_RIGHTS.can_manage_topics
            )
            count += 1
        except Exception: 
            pass
            
    await update.message.reply_text(f"✅ Promoted {count} bots")

@only_sudo
async def downall_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id
    await update.message.reply_text("⚠️ **Demoting All Bots...**")
    
    count = 0
    for bot in state.bots:
        if bot.id == context.bot.id: continue
        try:
            await context.bot.promote_chat_member(
                chat_id=chat_id,
                user_id=bot.id,
                is_anonymous=False,
                can_manage_chat=False,
                can_delete_messages=False,
                can_manage_video_chats=False,
                can_restrict_members=False,
                can_promote_members=False,
                can_change_info=False,
                can_invite_users=False,
                can_pin_messages=False,
                can_manage_topics=False
            )
            count += 1
        except Exception: 
            pass
            
    await update.message.reply_text(f"✅ Demoted {count} bots")

@only_sudo
async def promoteall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    chat_id = update.message.chat_id
    await update.message.reply_text("👑 Promoting all...")
    
    count = 0
    try:
        admins = await context.bot.get_chat_administrators(chat_id)
        admin_ids = {a.user.id for a in admins}
        
        for bot in state.bots:
            if bot.id == context.bot.id: continue
            if bot.id in admin_ids: continue 
            try:
                await context.bot.promote_chat_member(
                    chat_id=chat_id,
                    user_id=bot.id,
                    is_anonymous=False,
                    can_manage_chat=True,
                    can_delete_messages=True,
                    can_manage_video_chats=True,
                    can_restrict_members=False,
                    can_promote_members=True,
                    can_change_info=True,
                    can_invite_users=True,
                    can_pin_messages=True,
                    can_manage_topics=True
                )
                count += 1
                await asyncio.sleep(0.05)
            except: pass
        
        await update.message.reply_text(f"✅ Promoted {count} members")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

@only_sudo
async def ping_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    start = time.time()
    msg = await update.message.reply_text("🏓 Pinging...")
    end = time.time()
    ping_ms = round((end - start) * 1000, 2)
    uptime_sec = int(time.time() - state.start_time)
    hrs = uptime_sec // 3600
    mins = (uptime_sec % 3600) // 60
    secs = uptime_sec % 60
    await msg.edit_text(
        f"🏓 **PONG!**\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"⚡ **Latency:** `{ping_ms}ms`\n"
        f"🤖 **Bots Active:** `{len(state.bots)}`\n"
        f"⏳ **Uptime:** `{hrs}h {mins}m {secs}s`\n"
        f"👑 **Owner:** `{OWNER_ID}`\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🌐 **System:** ALPHA EXTREME 🔥"
    )

@only_sudo
async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.bot.id != state.bots[0].id: return
    uptime = time.time() - state.start_time
    is_purge = state.is_active(update.message.chat_id, "purge")
    msg = f"""
📊 **SYSTEM STATUS (EXTREME MODE)**
🤖 Bots: {len(state.bots)}
⚙️ Active Chats: {len(state.active_chats)}
⏳ Uptime: {int(uptime)}s
🌎 Global React: {"ON" if state.global_react else "OFF"}
🗑️ Purge Active: {"ON" if is_purge else "OFF"}

**🚀 Configuration:**
• Burst Limit: {state.burst_limit} msgs (Overlap Enabled)
• Burst Delay: {state.burst_delay}s
• Switch Delay: {state.switch_delay}s
• Spam Delay: {state.spam_delay}s
    """
    await update.message.reply_text(msg)

# --- MESSAGE ROUTER ---

async def router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message: return
    
    msg = update.message
    txt = msg.text or msg.caption or ""
    cid = msg.chat_id
    uid = msg.from_user.id if msg.from_user else 0
    
    is_cmd = False
    clean_cmd = ""
    if txt:
        for prefix in CMD_PREFIXES:
            if txt.startswith(prefix):
                is_cmd = True
                clean_cmd = txt[len(prefix):].split()[0].lower()
                break

    # --- PURGE COMMANDS TRIGGER ---
    if is_cmd:
        if clean_cmd == "purge":
            if uid in state.sudo_users:
                try: await msg.delete() 
                except: pass
                state.set_active(cid, "purge", True)
                await msg.reply_text("🗑 **Purge Active**")
                return

        if clean_cmd == "unpurge":
            if uid in state.sudo_users:
                try: await msg.delete() 
                except: pass
                state.set_active(cid, "purge", False)
                await msg.reply_text("👁 **Purge Disabled**")
                return

    # --- ACTIVE PURGE BLOCK ---
    if state.is_active(cid, "purge"):
        bot_ids = [b.id for b in state.bots]
        is_friendly = (uid in state.sudo_users) or (uid in bot_ids)
        if not is_friendly:
            try:
                if msg.new_chat_title:
                    await msg.delete()
                    return 
                await msg.delete()
                return 
            except Exception:
                pass
    
    state.commands_processed += 1

    # Update slide target's latest message_id so slide replies to their newest msg
    if uid and uid != 0:
        for cid_key, info in state.slide_target_info.items():
            if cid_key == cid and info.get("user_id") == uid and state.is_active(cid, "slide"):
                info["msg_id"] = msg.message_id
                break

    if uid in state.sudo_users:
        should_react = False
        reaction_emoji = None
        
        if state.global_react:
            should_react = True
            reaction_emoji = state.global_react_emoji
        elif state.react_chats.get(cid):
            should_react = True
            reaction_emoji = state.react_emoji.get(cid, random.choice(state.reaction_pool))
        
        if should_react:
            for bot in state.bots:
                try:
                    await bot.set_message_reaction(
                        chat_id=cid,
                        message_id=msg.message_id,
                        reaction=[ReactionTypeEmoji(reaction_emoji)]
                    )
                except Exception:
                    pass

    if txt:
        reply_needed = False
        prefix = ""
        
        if cid in state.swipe_data:
            reply_needed = True
            stored_val = state.swipe_data[cid]
            if stored_val == "ONLY_RAID_TEXT":
                prefix = ""
            else:
                prefix = stored_val + " "
        
        elif uid in state.target_users or uid in state.spam_users:
            reply_needed = True
            
        if reply_needed and context.bot.id == state.bots[random.randint(0, len(state.bots)-1)].id:
            try: 
                raid_line = random.choice(RAID_TEXTS)
                await update.message.reply_text(f"{prefix}{raid_line}")
            except: pass

    if is_cmd:
        ColorLogger.info(f"Command Received: {clean_cmd} from {uid}") 
        
        parts = txt.split()
        context.args = parts[1:]
        
        c = clean_cmd
        
        if c in ["start", "help", "cmds"]: await help_cmd(update, context)
        elif c in ["ping", "pong"]: await ping_cmd(update, context)
        elif c == "ijt": await injection_toggle_cmd(update, context)
        elif c in ["ncf", "ncemo", "nct", "ncloop", "ncfrush", "nctrush", "ncemorush", "aninc"]: await nc_start(update, context)
        elif c == "stopnc": await nc_stop(update, context)
        elif c == "nc1": await nc1_cmd(update, context)
        elif c == "nc2": await nc2_cmd(update, context)
        elif c == "nc3": await nc3_cmd(update, context)
        elif c == "nc4": await nc4_cmd(update, context)
        elif c == "nc5": await nc5_cmd(update, context)
        elif c == "glitchnc": await glitchnc_cmd(update, context)
        elif c == "glitchnc2": await glitchnc2_cmd(update, context)
        elif c == "crashnc": await crashnc_cmd(update, context)
        elif c == "crashnc2": await crashnc2_cmd(update, context)
        elif c == "longnc": await longnc_cmd(update, context)
        elif c == "stopnc2": await nc_stop(update, context)
        elif c == "pic": await pic_cmd(update, context)
        elif c == "stoppic": await stop_pic(update, context)
        elif c == "voice": await voice_cmd(update, context)
        elif c == "stopvoice": await stop_voice(update, context)
        elif c == "vn": await vn_spam_cmd(update, context)
        elif c == "stopvn": await stop_vn_spam(update, context)
        elif c == "picraid": await pic_spam_cmd(update, context)
        elif c == "stoppicraid": await stop_pic_spam(update, context)
        elif c == "spamloop": await spamloop(update, context)
        elif c == "stopspam": await stop_spamloop(update, context)
        elif c == "react": await react_cmd(update, context)
        elif c == "globalreact": await global_react_cmd(update, context)
        elif c == "stopreact": await stop_react(update, context)
        elif c == "setpool": await setpool_cmd(update, context)
        elif c == "swp": await swipe_cmd(update, context)
        elif c in ["stp", "stopswipe"]: await stop_swipe(update, context)
        elif c == "slide": await slide_cmd(update, context)
        elif c == "stopsm": await stop_slide_cmd(update, context)
        elif c == "spam": await target_spam_cmd(update, context)
        elif c == "setspam": await setspam_cmd(update, context)
        elif c == "clearspam": await clearspam_cmd(update, context)
        elif c == "gpic": await gpic_cmd(update, context)
        elif c == "stopgpic": await stop_gpic_cmd(update, context)
        elif c == "addchat": await addchat_gpic_cmd(update, context)
        elif c == "addall": await addall(update, context)
        elif c == "upall": await upall(update, context)
        elif c == "downall": await downall_cmd(update, context)
        elif c == "promoteall": await promoteall(update, context)
        elif c == "setgameover": await setgameover_cmd(update, context)
        elif c == "gameover": await gameover_cmd(update, context)
        elif c == "stopall": await stopall_cmd(update, context)
        elif c == "sts": await status_cmd(update, context)
        elif c == "setdelay": await set_delay_cmd(update, context)
        elif c == "burst": await set_burst_limit_cmd(update, context)
        elif c == "addsudo" and update.message.reply_to_message:
            if uid != OWNER_ID:
                return
            if context.bot.id == state.bots[0].id:
                target_uid = update.message.reply_to_message.from_user.id
                if target_uid == OWNER_ID:
                    await update.message.reply_text("❌ Owner already has full access.")
                    return
                state.sudo_users.add(target_uid)
                state.save_sudo()
                await update.message.reply_text("✅ Sudo Added")
        elif c == "delsudo" and update.message.reply_to_message:
            if uid != OWNER_ID:
                return
            if context.bot.id == state.bots[0].id:
                u = update.message.reply_to_message.from_user.id
                if u == OWNER_ID:
                    await update.message.reply_text("❌ Cannot remove owner from sudo.")
                    return
                if u in state.sudo_users:
                    state.sudo_users.remove(u)
                    state.save_sudo()
                await update.message.reply_text("🗑 Sudo Removed")

# ==============================================================================
#                                INITIALIZATION
# ==============================================================================

def build_app(token):
    request = HTTPXRequest(
        connection_pool_size=512,        # more concurrent connections
        connect_timeout=4.0,             # fail fast on dead connections
        read_timeout=6.0,                # don't wait long for slow responses
        write_timeout=4.0,
        pool_timeout=1.0,                # grab from pool quickly or skip
        http_version="1.1",              # force HTTP/1.1 — stable & pipelined
    )
    app = (
        Application.builder()
        .token(token)
        .request(request)
        .build()
    )
    app.add_handler(ChatMemberHandler(auto_manage_handler, ChatMemberHandler.MY_CHAT_MEMBER))
    app.add_handler(MessageHandler(filters.ALL, router))
    return app

async def main():
    await TerminalUI.boot_logo()
    
    for t in TOKENS:
        if t.strip():
            try:
                app = build_app(t)
                state.apps.append(app)
                state.bots.append(app.bot)
            except Exception as e:
                ColorLogger.error(f"Token Error: {e}")
    
    if not state.bots:
        ColorLogger.error("❌ No bots found. Exiting.")
        return
        
    for app in state.apps:
        await app.initialize()
        await app.start()
        asyncio.create_task(app.updater.start_polling())
    
    await asyncio.Event().wait()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 System Shutting Down.")

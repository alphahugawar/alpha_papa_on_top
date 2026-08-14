#BULLYGAWD_hyperv12_bot_system bsdk credit chori krega toh maa chod duga
# ╔════════════════════════════════════════╗
#   BULLYGAWD 𝐁𝐀𝐀𝐏 • 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐒𝐘𝐒𝐓𝐄𝐌🦋
# ╠════════════════════════════════════════╣
#   𝐏𝐎𝐖𝐄𝐑𝐄𝐃 & 𝐏𝐑𝐎𝐓𝐄𝐂𝐓𝐄𝐃 𝐁𝐘 𝐒𝐒𝐘𝐂𝐇𝐎 𝐁𝐀𝐀𝐏👑
#   𝐔𝐍𝐀𝐔𝐓𝐇𝐎𝐑𝐈𝐙𝐄𝐃 𝐔𝐒𝐄 𝐈𝐒 𝐒𝐓𝐑𝐈𝐂𝐓𝐋𝐘 𝐏𝐑𝐎𝐇𝐈𝐁𝐈𝐓𝐄𝐃🕷️
# ╚════════════════════════════════════════╝

import logging
import asyncio
import random
import io
import time
from datetime import datetime, timedelta
import pytz
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
from telegram.error import RetryAfter, TimedOut

logging.basicConfig(level=logging.CRITICAL)   # telegram library ke logs suppress

# ── Terminal colour helpers ──────────────────────────────────────────────────
def _log(tag: str, msg: str):
    ts = datetime.now(pytz.timezone('Asia/Kolkata')).strftime("%H:%M:%S")
    print(f"[{ts}] {tag} {msg}", flush=True)

def log_cmd(cmd: str, chat_id: int, extra: str = ""):
    """Print a clean command-received line to terminal."""
    gc_info = f"GC: {chat_id}"
    extra_part = f" | {extra}" if extra else ""
    _log("⚡ CMD", f"{cmd:<14} | {gc_info}{extra_part}")

def log_info(msg: str):
    _log("ℹ️ ", msg)

def log_err(where: str, err):
    _log("⚠️ ", f"{where}: {err}")

BOT_TOKENS = [
"8697853761:AAHN9aVg7Zyytf7ojjFV6JyIxUrwYSqI2B4", 

"8855876276:AAFTQv4jAcYzBVHkBefyIDZO2zRq7QTn7xQ", 

"8841812630:AAF9D1hVO99RGin_saN8C1qU2nvh5irZ_xA",

"8971635291:AAFg6k_99FQueLhMXTHGD-CmcHU5A50yKXg", 

"8624975784:AAFhYdvPwazJRXPJZSLAbzPRdtkicyZDU2I", 

"8607199660:AAHtPmC5xIX923r2cVR9YMRgsgTl1MSRdKs", 

"8638454294:AAEHAO-v_WT4ciPuc6j_gkp9qADvtT076KM", 

"8827787228:AAEnybSqJ7egM9d-efudZcSwndtU4Xs87qM", 

"8937705742:AAGKProTkJvQyujqhnaDZpGrzXDsPh7icW4", 

"8626869488:AAER2axtyc29U085CuD_cdo6zIwT90W4B28",


]


OWNER_ID = 8440144439

# ═══════════════════════════════════════════════════════════
# MAX RETRY_AFTER CAP — NCS pause fix
# Telegram kabhi kabhi 30s+ ka retry_after deta hai.
# Hum isse 2s pe cap karenge — isse bots sirf 2s ke liye
# rukenge instead of 30s, preventing big pauses.
# ═══════════════════════════════════════════════════════════
MAX_RETRY_SLEEP = 2.0   # seconds — NC pause fix
MAX_SPAM_RETRY  = 2.0   # seconds — spam pause fix

# ═══════════════════════════════════════════════════════════
# ✏️  SPAM TEMPLATE — !spam <naam> se chalega
# ═══════════════════════════════════════════════════════════
SPAM_TEMPLATE = """🕸️⋆⁺₊✧⋆. 𐙚˚࿔  𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗠ᴀ 𝗞ɪ 𝗖ʜᴜᴛ 𝗠ᴀɪ :➛ 𓂃˖˳·˖ ִֶָ ⋆🐞⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🌹⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗕ʜᴇɴ 𝗞ɪ 𝗖ʜᴜᴛ 𝗠ᴀɪ :➛ 𓂃˖˳·˖ ִֶָ ⋆🔥⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
💀⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗠ᴀᴀ 𝗞𝗮 𝗕ʜᴏꜱᴅᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆💀⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
⚡⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗗ᴀᴅɪ 𝗞ɪ 𝗖ʜᴜᴛ :➛ 𓂃˖˳·˖ ִֶָ ⋆⚡⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🖤⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗥ᴀɴᴅɪ 𝗞ᴀ 𝗕ᴀᴄʜᴄʜᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🖤⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🩸⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗠ᴀᴅᴀʀᴄʜᴏᴅ 𝗛ᴀɪ 𝗧ᴜ :➛ 𓂃˖˳·˖ ִֶָ ⋆🩸⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆cd
🔱⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗧ᴇʀᴀ 𝗕ᴀᴀᴘ 𝗖ʜᴜᴛɪʏᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🔱⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🌑⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗕ᴇʜɴᴄʜᴏᴅ 𝗞ᴀ 𝗕ᴀᴄʜᴄʜᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🌑⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🕷️⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗟ᴀᴜᴅᴀ ᴄʜᴜꜱ :➛ 𓂃˖˳·˖ ִֶָ ⋆🕷️⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🦴⋆⁺₊✧⋆. 𐙚˚࿔ {name} ??𝜚˚⋆ 𝗚ᴀɴᴅᴜ 𝗛ᴀɪ 𝗧ᴜ :➛ 𓂃˖˳·˖ ִֶָ ⋆🦴⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🌿⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗞ᴜᴛᴛᴇ 𝗞ᴀ ᴘɪʟʟᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🌿⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
💠⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗠ᴀ 𝗞ɪ 𝗔ɴᴋʜ :➛ 𓂃˖˳·˖ ִֶָ ⋆💠⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🎐⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗕ᴀᴄʜʜᴀ ʀᴀɴᴅɪ 𝗞ᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🎐⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🧿⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗗𝗼 𝗧ᴀᴋᴇ 𝗞ɪ 𝗔ᴜᴋᴀᴛ :➛ 𓂃˖˳·˖ ִֶָ ⋆🧿⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🪄⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗖ʜᴜᴛɪʏᴀ ɴᴜᴍʙᴀʀ 𝟭 :➛ 𓂃˖˳·˖ ִֶָ ⋆🪄⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🔥⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗡ᴀʟʟᴀ ʜᴀɪ 𝗧ᴜ :➛ 𓂃˖˳·˖ ִֶָ ⋆🔥⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🫀⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗠ᴀᴀ 𝗞ᴀ 𝗬ᴀᴀʀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🫀⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🌊⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗣ɪʟʟᴇ ᴋᴀ ʙᴀᴄʜᴄʜᴀ :➛ 𓂃˖˳·˖ ִֶָ ⋆🌊⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
💣⋆⁺₊✧⋆. 𐙚˚࿔ {name} 𝜗𝜚˚⋆ 𝗧ᴇʀɪ 𝗡ᴀɴɪ 𝗞ɪ 𝗖ʜᴜᴛ :➛ 𓂃˖˳·˖ ִֶָ ⋆💣⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆
🕸️⋆⁺₊✧⋆. 𐙚˚࿔ {name} ??𝜚˚⋆ 𝗧ᴇʀɪ 𝗠ᴀ 𝗞ɪ 𝗖ʜᴜᴛ 𝗠ᴀɪ :➛ 𓂃˖˳·˖ ִֶָ ⋆🐞⋆ ִֶָ˖·˳˖𓂃 ִֶָ✩₊˚.⋆"""


# ═══════════════════════════════════════════════════════════
# ✏️  SLIDE TEXT — !slide command se
# ═══════════════════════════════════════════════════════════
SLIDE_TEXT = [" 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐑ɴᴅʏ 𝐇ᴀɪ 😅⚡",
    "𝐂ʜᴀ𝐋 𝐑ɴᴅʏ𝐊 𝐌ᴀғ𝐈 𝐌ᴀɴ𝐆 𝐀ʟᴘʜᴀ 𝐃ᴀᴅᴅʏ 𝐊ᴇ 𝐏ᴀʀ𝐎 𝐓ᴀʟ𝐄 𝐆ɪR 𝐊ᴇ🩸😂",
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
    "𝙏𝙍𝙔 𝙈𝘼 𝙆𝙊 BULLYGAWD 𝘼𝘽𝘽𝙐 𝙋𝙀𝙇𝙀", "𝘾𝙃𝙐𝘿𝙂𝙀𝙂𝘼 𝙎𝘼𝘼𝙇 𝘽𝙃𝙍 𝙏𝙐𝙏𝙊 𝘽𝙀𝙏𝘼 🍑",
    "𝙔𝙀𝙃 𝙂𝙍𝙀𝙀𝙑 𝙁𝙔𝙏𝙀𝙍 𝙄𝙎𝙆𝙄 𝙈𝙆𝘽", "𝙃𝙑𝘼𝘽𝘼𝘼𝙕 𝘽𝘼𝙉𝙀𝙂𝘼 𝙏𝙈𝙍",
    "𝙅𝙇𝘿𝙄 𝙅𝙇𝘿𝙄 𝘾𝙃𝙐𝘿 BULLYGAWD 𝘼𝘽𝘽𝙐 𝘽𝙐𝙎𝙎𝙔 𝙃𝘼𝙄", "𝘾𝙑𝙍 𝙆𝙍 𝙈𝘼𝙅𝘽𝙐𝙍𝙄𝙔𝘼 𝙉𝘼 𝙎𝙐𝙉𝘼",
    "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝘼 𝙋𝘼𝙏𝙄 BULLYGAWD 𝙃𝘼𝙄", "𝘽𝙃𝘼𝘼𝙂 𝙈𝘼𝙏 𝙋𝙄𝙇𝙇𝙀 𝙊𝙔𝙀",
    "𝘼𝘽𝙀 𝙇𝙊𝘿𝙐 𝙏𝙀𝙍𝙄 𝙂𝘼𝙉𝘿 𝙈𝙀 𝘿𝘼𝙉𝘿??", "𝙏𝙀𝙍𝘼 𝘽𝘼𝘼𝙋 𝙃𝙐 𝙈𝘼𝙄",
    "𝘾𝙃𝘼𝙇 𝙉𝙄𝙆𝘼𝙇 𝘽𝙃𝙊𝙎𝘿𝙄𝙆𝙀", "𝙏𝙀𝙍𝙄 𝙈𝘼 𝙆𝘼 𝘽𝙃𝙊𝙎𝘿𝘼",
    "BULLYGAWD 𝙄𝙎 𝙂𝙊𝘿",    " ᵀᵐᴷᶜ」🦋꙰  ~ ༈  ◠🇮🇳◡", " Teri माँ Dead 😂 ", " ᴛᴇʀᴀ ʙᴀᴀᴘ ᴄᴀʀᴘᴀɴᴛᴇʀ 🪚",
    " ᴛʀʏ ᴅᴀᴅɪ sʟᴜᴛ⚀︎", " ʏᴏᴜʀ ᴍᴏᴍ ᴡʜᴏʀᴇ👞", " ɢᴜʟᴀᴍ ɢᴀɴᴅ ᴋᴀ ᴊᴏʀ ʟɢᴀ😆",
    " ᴛᴇʀᴀ ʙᴀᴀᴘ BULLYGAWD 😼", " ᴛᴇʀʏᴍᴀ ᴡᴇᴅs BULLYGAWD🍇", " ʀɴᴅɪ ᴋᴀ ʟᴅᴄᴀ🍑",
    " ʜᴠᴀʙᴀᴀᴢ ᴄʜᴜᴅᴋᴇ ᴍʀᴀ🧖", " ʀᴀɴᴅɪ ᴋɪ ᴘᴀɪᴅᴀɪsʜ💔", " ᴄʜUD ɢʏɪ ᴍᴀᴀ ᴛᴇʀɪ 🤣",
    " ᴀʙʙᴜ ʙᴏʟ BULLYGAWD ᴋᴏ 😈", " ᴛᴇʀɪ ʙᴇʜᴇɴ ᴍᴇʀɪ ғᴀɴ 🥵", " ᴅᴇᴋʜ BULLYGAWD ᴋɪ ᴘᴏᴡᴇʀ 💪",
    " ᴀʙʙᴇ ɴᴀʟʟᴇ sᴜᴅʜᴀʀ ᴊᴀ 🤬", " ᴛᴇʀᴀ ᴋʜᴀɴᴅᴀᴀɴ ᴄʜUD ɢʏᴀ 💀", " ᴛᴇʀᴇ BULLYGAWD ᴘᴀᴘᴀ ᴀᴀʏᴇ ʜ 🦁",
    " ʙʜᴀᴀɢ ʙʜᴏsᴅɪᴋᴇ ʙʜᴀᴀɢ 🏃", " ᴛᴇʀɪ ᴍᴀᴀ ᴋᴀ ʙʜᴏsᴅᴀ 😹", " ɢᴀᴀɴᴅ ғᴀᴛᴛ ɢʏɪ? 🥺",
    " ᴋᴀ sʏsᴛᴇᴍ ʜᴀɴɢ ʙʏ BULLYGAWD 💻", " ᴛᴇʀᴀ ʙᴀᴀᴘ ᴀᴀʏᴀ 🤬", " ᴍᴀᴀ ᴄʜUDᴀ ʟᴏᴅᴇ 🍑",
    " ʀᴀɴᴅɪ ʀᴏɴᴀ ᴍᴀᴛ ᴋᴀʀ 😭", " ᴛᴇʀɪ ᴍᴀᴀ ᴋɪ ᴄʜᴜᴛ ᴍᴇ ᴘᴀɪʀ 🦶", " BULLYGAWD ᴏɴ ᴛᴏᴘ 🔝",
    " ᴄʜᴀʟ ɴɪᴋᴀʟ ʟᴏᴅᴇ 🚪", " ᴛᴇʀɪ ᴍᴀᴀ ᴋᴀ ʀᴀᴘᴇ 🔞", " sᴀʏ BULLYGAWD ɪs ɢᴏᴅ ⚡",
    " ʙᴏᴛs ᴀʀᴇ ғᴜᴄᴋɪɴɢ ʏᴏᴜ 🤖", " ᴛᴇʀᴀ ʙᴀᴀᴘ ʜᴜ ᴍᴀɪ 🎅", " ᴀᴜᴋᴀᴀᴛ ᴍᴇ ʀᴇʜ 🤬",
    " ɢᴀᴀɴᴅ ᴍᴇ ᴅᴀɴᴅᴀ ᴅᴇ ᴅᴜɴɢᴀ 🎋", " ᴄʜᴜᴘ ᴋᴀʀ ʀᴀɴᴅɪ 🤫", " ᴛᴇʀɪ ʙᴇʜᴇɴ ᴄʜUD ɢʏɪ 💃",
    " ᴅᴇᴋʜ BULLYGAWD ᴋᴀ ᴋʜᴀᴜғ 😈", " ʙʜᴀᴀɢ ᴍᴀᴛ ʀᴀɴᴅɪ 🏃‍♀️", " ᴛᴇʀᴀ ɢʜᴀʀ ᴊᴀʏᴇɢᴀ 🏠",
    " ᴍᴀᴀ ᴄʜUDᴀ ᴀᴘɴɪ 🖕", " BULLYGAWD ᴏᴘ ʙᴏʟᴛᴇ 🔥", " sʏsᴛᴇᴍ ᴘʜᴀᴀᴅ ᴅᴇɴɢᴇ 💥",
    " ᴛᴇʀɪ ɢᴀᴀɴᴅ ʟᴀᴀʟ 🔴", " ʙᴏʟ ɴᴀ ᴍᴀᴅᴀʀᴄʜᴏᴅ 🗣️", " ʙᴏʟ BULLYGAWD ᴋɪ ᴊᴀɪ 🇮🇳"]


# ═══════════════════════════════════════════════════════════
# EMOJIS — exonc mein random use honge
# ═══════════════════════════════════════════════════════════
EMOJIS = [
    "🖤", "💢", "♻️", "❤️", "🪽", "🤍", "🛸", "💛", "🌷", "🩵",
    "👑", "🤎", "🌙", "🩷", "🎀", "🕷️", "🪐", "💚", "💨", "🩶",
    "😈", "🔥", "⚡", "🌊", "🦋"
]

# ═══════════════════════════════════════════════════════════
# NCT EMOJIS — !nct (nctime) mein random use honge
# ═══════════════════════════════════════════════════════════
NCEMO_EMOJIS = [
    "💔", "😖", "🦋", "🤍", "🔥", "⁉️", "😞", "👾", "🤤", "😋",
    "😛", "👌", "☺️", "😝", "😕", "🙂", "🤛", "🤜", "🤚", "👋",
    "🫶", "🙌", "👐", "✍️", "🤟", "🤲", "🙏", "💅", "🩷", "🧡",
    "💚", "❤️", "🩹", "❣️", "💕", "💞", "💟", "💝", "💘", "💖",
    "💓", "💗", "💌", "💢", "💥", "💤", "💦", "💨", "❤️‍🔥", "☮️",
    "🗿", "👑", "🩵", "🔱", "🌷", "❤️‍🩹", "🤮", "🤣", "😭", "🥺",
    "😁", "👿", "🚀", "🥹", "😬", "🙄", "😎", "👽", "👾", "😈",
    "👹", "🤡", "🙀", "🐒", "🦁", "🐅", "🦓", "🐮", "🐉", "🦕",
    "🐲", "🦎", "🐴"
]

# ═══════════════════════════════════════════════════════════
# PFP RUSH CONFIG
# ═══════════════════════════════════════════════════════════
DEFAULT_PIC_DELAY = 0.01  # 10ms

# ═══════════════════════════════════════════════════════════
# ANIMAL NC LINES — !aninc <text> ke liye
# ═══════════════════════════════════════════════════════════
ANINC_LINES = [
    "Tᴇʀɪ ᴍꫝ 🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳 Wʜꫝʟᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬 Dᴏʟᴘʜɪɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄 Uɴɪᴄᴏʀɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎 Lɪᴢꫝʀᴅ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉 Dʀꫝɢᴏɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼 Pꫝɴᴅꫝ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒 Mᴏɴᴋᴇʏ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍 Sɴꫝᴋᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙 Oᴄᴛᴏᴘꪊs ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩 Fʟꫝᴍɪɴɢᴏ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇 Bꫝᴛ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔 Pᴏʀᴄꪊᴘɪɴᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜 Pꫝʀʀᴏᴛ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼 Jᴇʟʟʏғɪsʜ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁 Lɪᴏɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯 Tɪɢᴇʀ ᴄʜᴏᴅᴇɢꫝ 👀",
     "Tᴇʀɪ ᴍꫝ 🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳🐳 Wʜꫝʟᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬 Dᴏʟᴘʜɪɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄🦄 Uɴɪᴄᴏʀɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎🦎 Lɪᴢꫝʀᴅ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉🐉 Dʀꫝɢᴏɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼🐼 Pꫝɴᴅꫝ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒🐒 Mᴏɴᴋᴇʏ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍🐍 Sɴꫝᴋᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙🐙 Oᴄᴛᴏᴘꪊs ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩🦩 Fʟꫝᴍɪɴɢᴏ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇🦇 Bꫝᴛ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔 Pᴏʀᴄꪊᴘɪɴᴇ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜🦜 Pꫝʀʀᴏᴛ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼🪼 Jᴇʟʟʏғɪsʜ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁🦁 Lɪᴏɴ ᴄʜᴏᴅᴇɢꫝ 👀",
    "Tᴇʀɪ ᴍꫝ 🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯🐯 Tɪɢᴇʀ ᴄʜᴏᴅᴇɢꫝ 👀",
]

# ═══════════════════════════════════════════════════════════
# CRASH NC LINES — !crashnc <text> ke liye
# ═══════════════════════════════════════════════════════════
CRASHNC_LINES = [
    "𒐫" * 128,
    "꧅" * 128,
    "𒐫" * 90,
    "꧅" * 100,
    "𝕳" * 80 + "𝖊" * 80,
    "𒐫꧅" * 60,
    "꧅𒐫" * 60,
    "𒐫" * 110,
    "꧅" * 110,
    "𒐫𒐫꧅꧅" * 30,
]

# ═══════════════════════════════════════════════════════════
# GLITCH NC TEXTS — !glitchnc <text> ke liye
# ═══════════════════════════════════════════════════════════
GLITCH_NC_TEXTS = [
    "𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫💚𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫💛𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫🧡𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫❤𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫🩶𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫🩵𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫❤️‍🔥𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫💙𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫💜𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫🖤𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫🤍𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫🤎𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
    "𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫 ᖇᗩᑎᗪI Kᗴ ᒪᗩᗪKᗴ",
]

# ═══════════════════════════════════════════════════════════
# LONG NC TEXTS — !longnc <text> ke liye
# ═══════════════════════════════════════════════════════════
LONG_NC_TEXTS = [
 "💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ💖𒀱ꪳ𒀱ꪳ💖𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ❤️𒀱ꪳ𒀱ꪳ❤️𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ🧡𒀱ꪳ𒀱ꪳ🧡𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ💛𒀱ꪳ𒀱ꪳ💛𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ💚𒀱ꪳ𒀱ꪳ💚𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ💙𒀱ꪳ𒀱ꪳ💙𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ💜𒀱ꪳ𒀱ꪳ💜𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ🖤𒀱ꪳ𒀱ꪳ🖤𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ🤍𒀱ꪳ𒀱ꪳ🤍𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ🤎𒀱ꪳ𒀱ꪳ🤎𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "❤️‍🔥𒀱ꪳ❤️‍🔥  a ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ❤️‍🔥𒀱ꪳ𒀱ꪳ❤️‍🔥𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ❤️‍🩹𒀱ꪳ𒀱ꪳ❤️‍🩹𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ💓𒀱ꪳ𒀱ꪳ💓𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
    "💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ💟𒀱ꪳ𒀱ꪳ💟𒀱ꪳKᑌTTIYᗩ Kᗴ ᒪᗩᗪKᗴ",
]

# ═══════════════════════════════════════════════════════════
# PER-GC STATE CLASS
# ═══════════════════════════════════════════════════════════
class BotState:
    def __init__(self):
        # ── Per-GC NC state ──────────────────────────────────
        self.gc_nc_running     = {}  # chat_id -> bool
        self.gc_exonc_text     = {}  # chat_id -> str
        self.gc_aninc_text     = {}  # chat_id -> str
        self.gc_crashnc_text   = {}  # chat_id -> str
        self.gc_glitchnc_text  = {}  # chat_id -> str
        self.gc_longnc_text    = {}  # chat_id -> str
        self.gc_nct_text       = {}  # chat_id -> str

        # ── Per-GC Spam state ─────────────────────────────────
        self.gc_spam_running   = {}  # chat_id -> bool

        # ── Per-GC Slide state ───────────────────────────────
        self.gc_slide_on           = {}  # chat_id -> bool
        self.gc_slide_target_id    = {}  # chat_id -> user_id or None
        self.gc_slide_target_uname = {}  # chat_id -> str or None

        # ── Per-GC PFP state ─────────────────────────────────
        self.gc_pic_on         = {}  # chat_id -> bool

        # ── Per-GC Task tracking (split by type) ──────────────
        self.gc_nc_tasks       = {}  # chat_id -> [asyncio.Task, ...]
        self.gc_spam_tasks     = {}  # chat_id -> [asyncio.Task, ...]
        self.gc_pic_tasks      = {}  # chat_id -> [asyncio.Task, ...]

        # ── Global delay — runtime me !delay cmd se change hoga
        self.delay             = 0.005   # default 0.005s for ALL workers

        # ── Global ───────────────────────────────────────────
        self.groups            = set()
        self.applications      = []
        self.sudos             = set()
        self.media_cache       = {}   # chat_id -> bytes

        # ── Stats tracking ────────────────────────────────────
        self.start_time        = time.time()
        self.bot_start_times   = {}   # token -> start timestamp
        self.bot_usernames     = {}   # token -> @username
        self.msgs_sent         = {}   # token -> int
        self.nc_calls          = {}   # token -> int


state = BotState()


# ── Task helpers ─────────────────────────────────────────────────────────────
def _add_nc_task(chat_id: int, task):
    state.gc_nc_tasks.setdefault(chat_id, []).append(task)

def _add_spam_task(chat_id: int, task):
    state.gc_spam_tasks.setdefault(chat_id, []).append(task)

def _add_pic_task(chat_id: int, task):
    state.gc_pic_tasks.setdefault(chat_id, []).append(task)

def _cancel_nc_tasks(chat_id: int):
    for t in state.gc_nc_tasks.get(chat_id, []):
        t.cancel()
    state.gc_nc_tasks[chat_id] = []

def _cancel_spam_tasks(chat_id: int):
    for t in state.gc_spam_tasks.get(chat_id, []):
        t.cancel()
    state.gc_spam_tasks[chat_id] = []

def _cancel_pic_tasks(chat_id: int):
    for t in state.gc_pic_tasks.get(chat_id, []):
        t.cancel()
    state.gc_pic_tasks[chat_id] = []

def _stop_nc(chat_id: int):
    """Stop only NC for one GC."""
    state.gc_nc_running[chat_id]    = False
    state.gc_exonc_text.pop(chat_id, None)
    state.gc_aninc_text.pop(chat_id, None)
    state.gc_crashnc_text.pop(chat_id, None)
    state.gc_glitchnc_text.pop(chat_id, None)
    state.gc_longnc_text.pop(chat_id, None)
    state.gc_nct_text.pop(chat_id, None)
    _cancel_nc_tasks(chat_id)

def _stop_spam(chat_id: int):
    """Stop only spam for one GC."""
    state.gc_spam_running[chat_id] = False
    _cancel_spam_tasks(chat_id)

def _stop_slide(chat_id: int):
    """Stop slide for one GC."""
    state.gc_slide_on[chat_id]           = False
    state.gc_slide_target_id[chat_id]    = None
    state.gc_slide_target_uname[chat_id] = None

def _stop_pic(chat_id: int):
    """Stop PFP rush for one GC."""
    state.gc_pic_on[chat_id] = False
    _cancel_pic_tasks(chat_id)

def _stop_all_one_gc(chat_id: int):
    """Stop NC + spam + slide + pic for ONE GC."""
    _stop_nc(chat_id)
    _stop_spam(chat_id)
    _stop_slide(chat_id)
    _stop_pic(chat_id)


def is_main_bot(context: ContextTypes.DEFAULT_TYPE) -> bool:
    return context.bot.token == BOT_TOKENS[0]


def fmt_uptime(seconds: float) -> str:
    td = timedelta(seconds=int(seconds))
    days    = td.days
    hours   = td.seconds // 3600
    minutes = (td.seconds % 3600) // 60
    secs    = td.seconds % 60
    parts = []
    if days:    parts.append(f"{days}d")
    if hours:   parts.append(f"{hours}h")
    if minutes: parts.append(f"{minutes}m")
    parts.append(f"{secs}s")
    return " ".join(parts)


# ═══════════════════════════════════════════════════════════
# SLIDE — jab !slide reply karke do
# ═══════════════════════════════════════════════════════════
async def immediate_slide_flood(chat_id, reply_to_msg_id, uname):
    slide_text = f"{uname} {random.choice(SLIDE_TEXT)}"
    for app in state.applications:
        asyncio.create_task(_one_slide_reply(app, chat_id, reply_to_msg_id, slide_text))


async def _one_slide_reply(app, chat_id, reply_to_msg_id, slide_text):
    try:
        await app.bot.send_message(chat_id, slide_text, reply_to_message_id=reply_to_msg_id)
        state.msgs_sent[app.bot.token] = state.msgs_sent.get(app.bot.token, 0) + 1
    except:
        try:
            await app.bot.send_message(chat_id, slide_text)
            state.msgs_sent[app.bot.token] = state.msgs_sent.get(app.bot.token, 0) + 1
        except:
            pass


# ═══════════════════════════════════════════════════════════
# HANDLER
# ═══════════════════════════════════════════════════════════
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    state.groups.add(chat_id)

    text = update.message.text or update.message.caption or ""
    text = text.strip()

    # ── Slide auto-reply (per-GC) ──
    if state.gc_slide_on.get(chat_id, False) and user_id != OWNER_ID and user_id not in state.sudos:
        if update.message.text or update.message.caption:
            target_id = state.gc_slide_target_id.get(chat_id)
            if target_id is None or user_id == target_id:
                uname = state.gc_slide_target_uname.get(chat_id) or (
                    f"@{update.effective_user.username}"
                    if update.effective_user.username
                    else update.effective_user.first_name
                )
                slide_reply = f"{uname} {random.choice(SLIDE_TEXT)}"
                try:
                    await update.message.reply_text(slide_reply)
                except:
                    pass

    if user_id != OWNER_ID and user_id not in state.sudos:
        return

    if not text:
        return

    # ── helper: safe reply ──
    async def safe_reply(msg_text: str):
        try:
            await update.message.reply_text(msg_text)
        except RetryAfter as e:
            await asyncio.sleep(min(e.retry_after, MAX_RETRY_SLEEP))
            try:
                await update.message.reply_text(msg_text)
            except Exception:
                pass
        except Exception:
            pass

    # ── SUDO MANAGEMENT ───────────────────────────────────────────────
    if user_id == OWNER_ID:
        if text.startswith('!son'):
            if update.message.reply_to_message and is_main_bot(context):
                target = update.message.reply_to_message.from_user.id
                state.sudos.add(target)
                log_cmd("!son", chat_id, f"added {target}")
                await safe_reply(f"BULLYGAWD GOD ADDED THERE SON : {target}")
            return

        elif text.startswith('!delsudo'):
            if update.message.reply_to_message and is_main_bot(context):
                target = update.message.reply_to_message.from_user.id
                state.sudos.discard(target)
                log_cmd("!delsudo", chat_id, f"removed {target}")
                await safe_reply(f"SON REMOVED: {target}")
            return

        elif text == '!listsudo':
            if not is_main_bot(context):
                return
            log_cmd("!listsudo", chat_id)
            if not state.sudos:
                await safe_reply("NO ACTIVE SONS ARE THERE")
            else:
                await safe_reply("\n".join(map(str, state.sudos)))
            return

    # ── EXONC ─────────────────────────────────────────────────────────
    if text.startswith('!exonc '):
        exonc_text = text[7:].strip()
        state.gc_exonc_text[chat_id]  = exonc_text
        state.gc_nc_running[chat_id]  = True
        log_cmd("!exonc", chat_id, f"target={exonc_text} | RUNNING ✅")
        for app in state.applications:
            t = asyncio.create_task(run_exonc_worker(app, chat_id))
            _add_nc_task(chat_id, t)
        if is_main_bot(context):
            await safe_reply(f"💀 EXONC STARTED — TARGET: {exonc_text}")

    # ── ANIMAL NC — !aninc <text> ─────────────────────────────────────
    elif text.startswith('!aninc '):
        aninc_text = text[7:].strip()
        if not aninc_text:
            if is_main_bot(context):
                await safe_reply("⚠️ Text do! Example: !aninc BULLYGAWD HATER")
            return
        state.gc_aninc_text[chat_id] = aninc_text
        state.gc_nc_running[chat_id] = True
        log_cmd("!aninc", chat_id, f"text={aninc_text} | RUNNING ✅")
        for app in state.applications:
            t = asyncio.create_task(run_aninc_worker(app, chat_id))
            _add_nc_task(chat_id, t)
        if is_main_bot(context):
            await safe_reply(f"🐉 ANIMAL NC RUSH STARTED\n🎯 TEXT: {aninc_text}")

    # ── CRASH NC — !crashnc <text> ────────────────────────────────────
    elif text.startswith('!crashnc '):
        crashnc_text = text[9:].strip()
        if not crashnc_text:
            if is_main_bot(context):
                await safe_reply("⚠️ Text do! Example: !crashnc BULLYGAWD HATER")
            return
        state.gc_crashnc_text[chat_id] = crashnc_text
        state.gc_nc_running[chat_id]   = True
        log_cmd("!crashnc", chat_id, f"text={crashnc_text} | RUNNING ✅")
        for app in state.applications:
            t = asyncio.create_task(run_crashnc_worker(app, chat_id))
            _add_nc_task(chat_id, t)
        if is_main_bot(context):
            await safe_reply(f"💥 CRASH NC STARTED\n🎯 TEXT: {crashnc_text}")

    # ── GLITCH NC — !glitchnc <text> ─────────────────────────────────
    elif text.startswith('!glitchnc '):
        glitchnc_text = text[10:].strip()
        if not glitchnc_text:
            if is_main_bot(context):
                await safe_reply("⚠️ Text do! Example: !glitchnc BULLYGAWD HATER")
            return
        state.gc_glitchnc_text[chat_id] = glitchnc_text
        state.gc_nc_running[chat_id]    = True
        log_cmd("!glitchnc", chat_id, f"text={glitchnc_text} | RUNNING ✅")
        for app in state.applications:
            t = asyncio.create_task(run_glitchnc_worker(app, chat_id))
            _add_nc_task(chat_id, t)
        if is_main_bot(context):
            await safe_reply(f"⚡ GLITCH NC STARTED\n🎯 TEXT: {glitchnc_text}")

    # ── LONG NC — !longnc <text> ──────────────────────────────────────
    elif text.startswith('!longnc '):
        longnc_text = text[8:].strip()
        if not longnc_text:
            if is_main_bot(context):
                await safe_reply("⚠️ Text do! Example: !longnc BULLYGAWD")
            return
        state.gc_longnc_text[chat_id] = longnc_text
        state.gc_nc_running[chat_id]  = True
        log_cmd("!longnc", chat_id, f"text={longnc_text} | RUNNING ✅")
        for app in state.applications:
            t = asyncio.create_task(run_longnc_worker(app, chat_id))
            _add_nc_task(chat_id, t)
        if is_main_bot(context):
            await safe_reply(f"📏 LONG NC STARTED\n🎯 TEXT: {longnc_text}")

    # ── NCT (NCTIME) — !nct <text> ───────────────────────────────────
    elif text.startswith('!nct '):
        nct_text = text[5:].strip()
        if not nct_text:
            if is_main_bot(context):
                await safe_reply("⚠️ Text do! Example: !nct BULLYGAWD")
            return
        state.gc_nct_text[chat_id]   = nct_text
        state.gc_nc_running[chat_id] = True
        log_cmd("!nct", chat_id, f"text={nct_text} | RUNNING ✅")
        for app in state.applications:
            t = asyncio.create_task(run_nct_worker(app, chat_id))
            _add_nc_task(chat_id, t)
        if is_main_bot(context):
            await safe_reply(f"⏳ NCT (NCTIME) STARTED\n🎯 TEXT: {nct_text}")

    # ── PFP RUSH — !pic (reply to photo) ─────────────────────────────
    elif text == '!pic':
        msg = update.message.reply_to_message
        if not msg or not msg.photo:
            if is_main_bot(context):
                await safe_reply("⚠️ Photo pe reply karke !pic do")
            return
        if is_main_bot(context):
            f = await msg.photo[-1].get_file()
            b = io.BytesIO()
            await f.download_to_memory(b)
            b.seek(0)
            state.media_cache[chat_id] = b.read()
            state.gc_pic_on[chat_id]   = True
            log_cmd("!pic", chat_id, "PFP RUSH RUNNING ✅")
            for app in state.applications:
                t = asyncio.create_task(pic_worker(app, chat_id))
                _add_pic_task(chat_id, t)
            await safe_reply(f"🖼️ PFP RUSH STARTED ({DEFAULT_PIC_DELAY}s delay)")

    # ── STOPPIC ───────────────────────────────────────────────────────
    elif text == '!stoppic':
        _stop_pic(chat_id)
        log_cmd("!stoppic", chat_id, "PFP RUSH STOPPED ⛔")
        if is_main_bot(context):
            await safe_reply("🛑 PFP RUSH STOPPED (is GC)")

    # ── SPAM ──────────────────────────────────────────────────────────
    elif text.startswith('!spam '):
        name = text[6:].strip()
        state.gc_spam_running[chat_id] = True
        log_cmd("!spam", chat_id, f"name={name} | RUNNING ✅")
        for app in state.applications:
            for _ in range(2):
                t = asyncio.create_task(run_spam_worker(app, chat_id, name))
                _add_spam_task(chat_id, t)
        if is_main_bot(context):
            await safe_reply(f"💬 SPAM STARTED — NAME: {name}")

    # ── SLIDE ─────────────────────────────────────────────────────────
    elif text == '!slide':
        state.gc_slide_on[chat_id] = True

        if update.message.reply_to_message:
            target_user = update.message.reply_to_message.from_user
            state.gc_slide_target_id[chat_id]    = target_user.id
            state.gc_slide_target_uname[chat_id] = (
                f"@{target_user.username}" if target_user.username
                else target_user.first_name
            )
            target_msg_id = update.message.reply_to_message.message_id
            uname = state.gc_slide_target_uname[chat_id]
            log_cmd("!slide", chat_id, f"target={uname} | RUNNING ✅")
            await immediate_slide_flood(chat_id, target_msg_id, uname)
        else:
            state.gc_slide_target_id[chat_id]    = None
            state.gc_slide_target_uname[chat_id] = None
            log_cmd("!slide", chat_id, "ALL users | RUNNING ✅")

        if is_main_bot(context):
            uname = state.gc_slide_target_uname.get(chat_id)
            if uname:
                await safe_reply(
                    f"🎯 SLIDE ON\n"
                    f"👤 TARGET: {uname}\n"
                    f"💥 Uske har message pe reply hoga"
                )
            else:
                await safe_reply("🎯 SLIDE ON\n💥 Sabke messages pe reply hoga")

    # ── PROMOTE ───────────────────────────────────────────────────────
    # !promote          → main bot promotes ALL bots to full admin
    # !promote (reply)  → main bot promotes replied user to full admin
    elif text.startswith('!promote'):
        if not is_main_bot(context):
            return
        log_cmd("!promote", chat_id)

        # Full admin rights set
        FULL_RIGHTS = dict(
            can_manage_chat=True,
            can_change_info=True,
            can_delete_messages=True,
            can_invite_users=True,
            can_restrict_members=True,
            can_pin_messages=True,
            can_promote_members=True,
            can_manage_video_chats=True,
            is_anonymous=False,
        )

        if update.message.reply_to_message:
            # Promote a specific replied-to user with full rights
            target = update.message.reply_to_message.from_user.id
            log_cmd("!promote", chat_id, f"target={target} (reply)")
            promoted = 0
            failed   = 0
            for app in state.applications:
                try:
                    await app.bot.promote_chat_member(chat_id, target, **FULL_RIGHTS)
                    promoted += 1
                    await asyncio.sleep(0.2)
                except Exception as e:
                    failed += 1
                    log_err("!promote-reply", e)
            await safe_reply(
                f"👑 USER PROMOTE DONE\n"
                f"✅ {promoted} bots ne promote kiya\n"
                f"❌ Failed: {failed}\n"
                f"🔑 Full admin rights diye gaye"
            )
        else:
            # Promote ALL bots to full admin using the main bot
            promoted = 0
            failed   = 0
            bot_list = []
            for app in state.applications:
                try:
                    me = await app.bot.get_me()
                    bot_id = me.id
                    uname  = f"@{me.username}" if me.username else me.first_name
                    # Main bot (context.bot) promotes every bot
                    await context.bot.promote_chat_member(chat_id, bot_id, **FULL_RIGHTS)
                    bot_list.append(f"✅ {uname}")
                    promoted += 1
                    await asyncio.sleep(0.3)   # small gap between promotions
                except Exception as e:
                    bot_list.append(f"❌ Bot ({e})")
                    failed += 1
                    log_err("!promote-bots", e)
            result_lines = "\n".join(bot_list)
            await safe_reply(
                f"👑 ALL BOTS PROMOTE DONE\n"
                f"✅ Promoted : {promoted}\n"
                f"❌ Failed   : {failed}\n"
                f"🔑 Full admin rights diye gaye\n\n"
                f"{result_lines}"
            )

    # ── STOPNC — sirf is GC ka NC band ───────────────────────────────
    elif text == '!stopnc':
        _stop_nc(chat_id)
        log_cmd("!stopnc", chat_id, "NC STOPPED (is GC) ⛔")
        if is_main_bot(context):
            await safe_reply("🛑 NC STOPPED ")

    # ── STOPSPAM — sirf is GC ka spam band ───────────────────────────
    elif text == '!stopspam':
        _stop_spam(chat_id)
        log_cmd("!stopspam", chat_id, "SPAM STOPPED (is GC) ⛔")
        if is_main_bot(context):
            await safe_reply("🛑 SPAM STOPPED ")

    # ── STOPSLIDE — sirf is GC ka slide band ─────────────────────────
    elif text == '!stopslide':
        _stop_slide(chat_id)
        log_cmd("!stopslide", chat_id, "SLIDE STOPPED (is GC) ⛔")
        if is_main_bot(context):
            await safe_reply("🛑 SLIDE OFF ")

    # ── STOP — is GC ka sab kuch band (NC + spam + slide + pic) ──────
    elif text == '!stop':
        _stop_all_one_gc(chat_id)
        log_cmd("!stop", chat_id, "THIS GC STOPPED ⛔")
        if is_main_bot(context):
            await safe_reply(
                "🛑 IS GC KA SABA KUCH BAND\n"
                "(NC, Spam, Slide, PFP All activites are stoped in this GC )\n"
                  )

    # ── STOPALL — SARE GCS KA SAB KUCH BAND ──────────────────────────
    elif text == '!stopall':
        all_gcs = list(state.groups)
        for gc in all_gcs:
            _stop_all_one_gc(gc)
        log_cmd("!stopall", chat_id, f"ALL {len(all_gcs)} GCs STOPPED ⛔")
        if is_main_bot(context):
            await safe_reply(
                f"☢️ STOPALL — SARE GCS BAND!\n"
                f"🔴 {len(all_gcs)} GCs ka NC + Spam + Slide + PFP STOPPED!!"
            )

    # ── DELAY — runtime me delay change karo ─────────────────────────
    elif text.startswith('!delay '):
        try:
            new_delay = float(text[7:].strip())
            if new_delay < 0:
                raise ValueError("negative")
            state.delay = new_delay
            log_cmd("!delay", chat_id, f"delay = {new_delay}s")
            if is_main_bot(context):
                await safe_reply(
                    f"⏱️ DELAY CHANGE HO GAYA\n"
                    f"🔧 Naya delay: {new_delay}s\n"
                    f"(Default tha: 0.005s)"
                )
        except (ValueError, IndexError):
            if is_main_bot(context):
                await safe_reply(
                    "⚠️ Valid number do!\n"
                    "Example: !delay 0.01\n"
                    "Default: !delay 0.005"
                )

    # ── PING — har bot ki latency check ───────────────────────────────
    elif text == '!ping':
        if not is_main_bot(context):
            return
        log_cmd("!ping", chat_id)
        lines = ["⚡ 𝗣𝗜𝗡𝗚 𝗥𝗘𝗦𝗨𝗟𝗧𝗦\n"]
        for i, app in enumerate(state.applications, 1):
            token = app.bot.token
            uname = state.bot_usernames.get(token, f"Bot{i}")
            try:
                t0 = time.perf_counter()
                await app.bot.get_me()
                latency_ms = (time.perf_counter() - t0) * 1000
                bar = "🟢" if latency_ms < 300 else ("🟡" if latency_ms < 800 else "🔴")
                lines.append(f"{bar} {uname} — {latency_ms:.0f}ms")
            except Exception as e:
                lines.append(f"🔴 {uname} — ERROR: {e}")
        await safe_reply("\n".join(lines))

    # ── STATS ─────────────────────────────────────────────────────────
    elif text == '!stats':
        if not is_main_bot(context):
            return
        log_cmd("!stats", chat_id)

        now = time.time()
        system_uptime = fmt_uptime(now - state.start_time)

        # Count active GCs
        nc_gcs   = [g for g, v in state.gc_nc_running.items() if v]
        spam_gcs = [g for g, v in state.gc_spam_running.items() if v]
        slide_gcs= [g for g, v in state.gc_slide_on.items() if v]

        lines = [
            "╔══════════════════════════════╗",
            "   📊 BULLYGAWD 𝗛𝗬𝗣𝗘𝗥 𝗩𝟭𝟮 — 𝗦𝗧𝗔𝗧𝗦",
            "╚══════════════════════════════╝",
            f"",
            f"⏱️ System Uptime : {system_uptime}",
            f"🤖 Total Bots    : {len(state.applications)}",
            f"⏱️ Global Delay  : {state.delay}s",
            f"",
            f"📡 GC Status:",
            f"  💀 NC Active GCs   : {len(nc_gcs)}  {nc_gcs}",
            f"  💬 Spam Active GCs : {len(spam_gcs)}  {spam_gcs}",
            f"  🎯 Slide Active GCs: {len(slide_gcs)}  {slide_gcs}",
            f"",
            "━━━ 𝗕𝗢𝗧 𝗗𝗘𝗧𝗔𝗜𝗟𝗦 ━━━",
        ]

        for i, app in enumerate(state.applications, 1):
            token = app.bot.token
            uname    = state.bot_usernames.get(token, f"Bot{i}")
            bot_up   = state.bot_start_times.get(token)
            uptime   = fmt_uptime(now - bot_up) if bot_up else "N/A"
            msgs     = state.msgs_sent.get(token, 0)
            nc_calls = state.nc_calls.get(token, 0)

            try:
                t0 = time.perf_counter()
                await app.bot.get_me()
                ms = f"{(time.perf_counter() - t0)*1000:.0f}ms"
                ping_icon = "🟢"
            except Exception:
                ms = "ERR"
                ping_icon = "🔴"

            lines.append(
                f"\n{ping_icon} {uname}\n"
                f"   ⏱ Uptime   : {uptime}\n"
                f"   📡 Ping     : {ms}\n"
                f"   💬 Msgs Sent: {msgs}\n"
                f"   🔄 NC Calls  : {nc_calls}"
            )

        await safe_reply("\n".join(lines))

    # ── MENU ──────────────────────────────────────────────────────────
    elif text == '!me':
        if not is_main_bot(context):
            return
        log_cmd("!me", chat_id)
        menu = (
            "╭─────────────────╮\n"
            "    🌙 BULLYGAWD 𝗩𝟭𝟮\n"
            "      『 𝗖𝗢𝗠𝗠𝗔𝗡𝗗 𝗠𝗘𝗡𝗨 』\n"
            "╰─────────────────╯\n"
            "\n"
            "〔 💀 NC MODES 〕\n"
            "• !exonc <text>      ➜ Exo NC\n"
            "• !aninc <text>      ➜ Animal NC\n"
            "• !crashnc <text>    ➜ Crash NC\n"
            "• !glitchnc <text>   ➜ Glitch NC\n"
            "• !longnc <text>     ➜ Long NC\n"
            "• !nct <text>        ➜ Time NC\n"
            "\n"
            "〔 🖼️ PFP 〕\n"
            "• !pic               ➜ Mass PFP (Reply Photo)\n"
            "• !stoppic           ➜ Stop PFP\n"
            "\n"
            "〔 💬 SPAM 〕\n"
            "• !spam <name>       ➜ Start Spam\n"
            "• !stopspam          ➜ Stop Spam \n"
            "\n"
            "〔 🎯 SLIDE 〕\n"
            "• !slide             ➜ Reply on Every Message\n"
            "• !stopslide         ➜ Disable Slide\n"
            "\n"
            "〔 🛑 STOP COMMANDS 〕\n"
            "• !stopnc            ➜ Sirf NC band \n"
            "• !stopspam          ➜ Sirf Spam band \n"
            "• !stopslide         ➜ Sirf Slide band \n"
            "• !stoppic           ➜ Sirf PFP band \n"
            "• !stop              ➜ Stop all in this gc\n"
            "• !stopall           ➜ ☢️ Stop all in every gc\n"
            "\n"
            "〔 ⏱️ DELAY 〕\n"
            "• !delay <seconds>   ➜ Delay change karo\n"
            f"  (Current: {state.delay}s | Default: 0.005s)\n"
            "\n"
            "〔 ⚙️ TOOLS 〕\n"
            "• !ping              ➜ Check Latency\n"
            "• !stats             ➜ Bots Status\n"
            "\n"
            "〔 👑 SUDO 〕\n"
            "• !son               ➜ Add Sudo\n"
            "• !delsudo           ➜ Remove Sudo\n"
            "• !listsudo          ➜ Sudo List\n"
            "• !promote           ➜ Promote Admin\n"
            "\n"
            "───────────────────\n"
            "  ⚡BULLYGAWD HYPER ⚡\n"
            "───────────────────"
        )
        await safe_reply(menu)


# ═══════════════════════════════════════════════════════════
# WORKERS — per-GC state check, global delay
# ═══════════════════════════════════════════════════════════

async def run_exonc_worker(app, chat_id: int):
    """EXONC — random emoji + text + random emoji"""
    token = app.bot.token
    while state.gc_nc_running.get(chat_id, False) and state.gc_exonc_text.get(chat_id):
        if not state.gc_nc_running.get(chat_id, False):
            return
        try:
            e1 = random.choice(EMOJIS)
            e2 = random.choice(EMOJIS)
            while e2 == e1:
                e2 = random.choice(EMOJIS)
            title = f"{e1} {state.gc_exonc_text[chat_id]} {e2}"
            await app.bot.set_chat_title(chat_id, title)
            state.nc_calls[token] = state.nc_calls.get(token, 0) + 1
        except RetryAfter as e:
            await asyncio.sleep(min(e.retry_after, MAX_RETRY_SLEEP))
        except TimedOut:
            await asyncio.sleep(1)
        except:
            pass
        await asyncio.sleep(state.delay)


async def run_aninc_worker(app, chat_id: int):
    """ANIMAL NC — text + ANINC_LINES se random line"""
    token = app.bot.token
    while state.gc_nc_running.get(chat_id, False) and state.gc_aninc_text.get(chat_id):
        if not state.gc_nc_running.get(chat_id, False):
            return
        try:
            line = random.choice(ANINC_LINES)
            title = f"{state.gc_aninc_text[chat_id]} {line}"[:255]
            await app.bot.set_chat_title(chat_id, title)
            state.nc_calls[token] = state.nc_calls.get(token, 0) + 1
        except RetryAfter as e:
            await asyncio.sleep(min(e.retry_after, MAX_RETRY_SLEEP))
        except TimedOut:
            await asyncio.sleep(1)
        except:
            pass
        await asyncio.sleep(state.delay)


async def run_crashnc_worker(app, chat_id: int):
    """CRASH NC — crash chars se title"""
    token = app.bot.token
    while state.gc_nc_running.get(chat_id, False) and state.gc_crashnc_text.get(chat_id):
        if not state.gc_nc_running.get(chat_id, False):
            return
        try:
            crash_line = random.choice(CRASHNC_LINES)
            title = f"{state.gc_crashnc_text[chat_id]} {crash_line}"[:255]
            await app.bot.set_chat_title(chat_id, title)
            state.nc_calls[token] = state.nc_calls.get(token, 0) + 1
        except RetryAfter as e:
            await asyncio.sleep(min(e.retry_after, MAX_RETRY_SLEEP))
        except TimedOut:
            await asyncio.sleep(1)
        except:
            pass
        await asyncio.sleep(state.delay)


async def run_glitchnc_worker(app, chat_id: int):
    """GLITCH NC — glitch/zalgo style text"""
    token = app.bot.token
    while state.gc_nc_running.get(chat_id, False) and state.gc_glitchnc_text.get(chat_id):
        if not state.gc_nc_running.get(chat_id, False):
            return
        try:
            glitch_line = random.choice(GLITCH_NC_TEXTS)
            title = f"{state.gc_glitchnc_text[chat_id]} {glitch_line}"[:255]
            await app.bot.set_chat_title(chat_id, title)
            state.nc_calls[token] = state.nc_calls.get(token, 0) + 1
        except RetryAfter as e:
            await asyncio.sleep(min(e.retry_after, MAX_RETRY_SLEEP))
        except TimedOut:
            await asyncio.sleep(1)
        except:
            pass
        await asyncio.sleep(state.delay)


async def run_longnc_worker(app, chat_id: int):
    """LONG NC — very long unicode title"""
    token = app.bot.token
    while state.gc_nc_running.get(chat_id, False) and state.gc_longnc_text.get(chat_id):
        if not state.gc_nc_running.get(chat_id, False):
            return
        try:
            long_line = random.choice(LONG_NC_TEXTS)
            title = f"{state.gc_longnc_text[chat_id]} {long_line}"[:255]
            await app.bot.set_chat_title(chat_id, title)
            state.nc_calls[token] = state.nc_calls.get(token, 0) + 1
        except RetryAfter as e:
            await asyncio.sleep(min(e.retry_after, MAX_RETRY_SLEEP))
        except TimedOut:
            await asyncio.sleep(1)
        except:
            pass
        await asyncio.sleep(state.delay)


async def run_spam_worker(app, chat_id: int, name: str):
    """SPAM — SPAM_TEMPLATE"""
    token = app.bot.token
    msg = SPAM_TEMPLATE.format(name=name)
    while state.gc_spam_running.get(chat_id, False):
        if not state.gc_spam_running.get(chat_id, False):
            return
        try:
            await app.bot.send_message(chat_id, msg)
            state.msgs_sent[token] = state.msgs_sent.get(token, 0) + 1
        except RetryAfter as e:
            await asyncio.sleep(min(e.retry_after, MAX_SPAM_RETRY))
        except TimedOut:
            await asyncio.sleep(1)
        except:
            pass
        await asyncio.sleep(state.delay)


async def run_nct_worker(app, chat_id: int):
    """NCT (NCTIME) — text + random NCEMO emoji + IST time"""
    token = app.bot.token
    while state.gc_nc_running.get(chat_id, False) and state.gc_nct_text.get(chat_id):
        if not state.gc_nc_running.get(chat_id, False):
            return
        try:
            t = datetime.now(pytz.timezone('Asia/Kolkata')).strftime("%I:%M:%S")
            emoji = random.choice(NCEMO_EMOJIS)
            title = f"{state.gc_nct_text[chat_id]} {emoji} {t}"
            await app.bot.set_chat_title(chat_id, title)
            state.nc_calls[token] = state.nc_calls.get(token, 0) + 1
        except RetryAfter as e:
            await asyncio.sleep(min(e.retry_after, MAX_RETRY_SLEEP))
        except TimedOut:
            await asyncio.sleep(1)
        except:
            pass
        await asyncio.sleep(state.delay)


async def pic_worker(app, chat_id: int):
    """PFP RUSH — saare bots baar baar group photo set karte hain"""
    while state.gc_pic_on.get(chat_id, False):
        photo_data = state.media_cache.get(chat_id)
        if not photo_data:
            return
        try:
            await app.bot.set_chat_photo(chat_id, photo=io.BytesIO(photo_data))
            await asyncio.sleep(DEFAULT_PIC_DELAY)
        except RetryAfter as e:
            await asyncio.sleep(min(e.retry_after, MAX_RETRY_SLEEP))
        except TimedOut:
            await asyncio.sleep(1)
        except:
            await asyncio.sleep(2)


# ═══════════════════════════════════════════════════════════
# START
# ═══════════════════════════════════════════════════════════
async def start_bot(token):
    app = (
        ApplicationBuilder()
        .token(token)
        .read_timeout(30)
        .write_timeout(30)
        .connect_timeout(30)
        .pool_timeout(30)
        .build()
    )
    app.add_handler(MessageHandler(filters.ALL, handle_message))

    await app.initialize()
    await app.start()

    state.bot_start_times[token] = time.time()
    try:
        me = await app.bot.get_me()
        uname = f"@{me.username}" if me.username else me.first_name
        state.bot_usernames[token] = uname
        log_info(f"✅ Connected  →  {uname}  (token: {token[:10]}...)")
    except Exception as e:
        state.bot_usernames[token] = f"Bot-{token[:8]}"
        log_info(f"⚠️  Connect failed  →  {token[:10]}...  | {e}")

    state.applications.append(app)
    await app.updater.start_polling(drop_pending_updates=True)


async def main():
    print("", flush=True)
    print("╔══════════════════════════════════════════╗", flush=True)
    print("   🕷️  BULLYGAWD HYPER V12  —  STARTING UP", flush=True)
    print(f"   🤖 Bots to load : {len(BOT_TOKENS)}", flush=True)
    print("╚══════════════════════════════════════════╝", flush=True)
    print("", flush=True)

    await asyncio.gather(*(start_bot(t) for t in BOT_TOKENS))

    print("", flush=True)
    print(f"[✅] All {len(state.applications)} bots online — listening for commands…", flush=True)
    print("     Commands will show here with GC chat_id in real-time.", flush=True)
    print("", flush=True)

    while True:
        await asyncio.sleep(3600)


if __name__ == '__main__':
    asyncio.run(main())

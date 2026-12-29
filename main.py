import asyncio
asyncio.set_event_loop(asyncio.new_event_loop())

import os
import threading
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from zoneinfo import ZoneInfo

from pyrogram import Client, enums, filters
from pyrogram.types import Message

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"].strip()
STRING_SESSION = os.environ["STRING_SESSION"].strip().strip('"').strip("'").strip("`")

IST = ZoneInfo("Asia/Kolkata")
VOICE_NOTE_MSG_ID = None  # Optional: Saved Messages se voice note message ID

app = Client(
    "bday_userbot",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=STRING_SESSION,
)

INTRO_STEPS = [
    (12, "Connecting to Bestie Server... 📡"),
    (9,  "Collecting memories & inside jokes... 45% 🗂️"),
    (6,  "Loading 25+ compliments just for you... 100% ✨"),
    (3,  "Birthday Mode Activated! 👑🔥"),
]

# Phase 1: 10 min se 1.5 min tak — har 30 sec mein (18 messages)
MINUTE_WISHES = [
    (600, "10 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ɪɴ ᴀᴅᴠᴀɴᴄᴇ ᴛᴏ ᴛʜᴇ ᴘᴇʀsᴏɴ ᴡʜᴏ ᴍᴀᴋᴇs ᴇᴠᴇʀʏ ᴏʀᴅɪɴᴀʀʏ ᴅᴀʏ ʙʀɪɢʜᴛᴇʀ! ✨🌙\n`[▓░░░░░░░░░] 10%`"),
    (570, "9.5 ᴍɪɴ ʟᴇғᴛ — ʙɪʀᴛʜᴅᴀʏ ʟᴏᴀᴅɪɴɢ... ᴀɴᴅ ʏᴇs, ʏᴏᴜ'ʀᴇ ɢᴇᴛᴛɪɴɢ ᴀ ʟᴏᴛ ᴏғ sᴘᴀᴍ ᴛᴏɴɪɢʜᴛ! 😂📲"),
    (540, "9 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴍʏ ғᴀᴠᴏᴜʀɪᴛᴇ ɴᴏᴛɪғɪᴄᴀᴛɪᴏɴ ᴏɴ ᴛᴇʟᴇɢʀᴀᴍ. 🤍📩\n`[▓▓░░░░░░░░] 20%`"),
    (510, "8.5 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴍʏ ᴄᴜᴛᴇ ʙʜᴏᴏᴛɴɪ! ᴏɴʟɪɴᴇ ᴍɪʟᴋᴇ ʙʜɪ ᴅɪɴ ʙᴀɴᴀ ᴅᴇᴛɪ ʜᴀɪ. 😄👻"),
    (480, "8 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ sᴏᴍᴇᴏɴᴇ ɢᴇɴᴜɪɴᴇʟʏ ᴋɪɴᴅ, ᴄᴀʟᴍ, ᴀɴᴅ ᴇғғᴏʀᴛʟᴇssʟʏ sᴘᴇᴄɪᴀʟ. 🫶🌿\n`[▓▓▓░░░░░░░] 30%`"),
    (450, "7.5 ᴍɪɴ ʟᴇғᴛ — ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ʜᴀɴᴅʟɪɴɢ ᴀʟʟ ᴍʏ ʀᴀɴᴅᴏᴍ ɴᴏɴsᴇɴsᴇ ᴡɪᴛʜ sᴏ ᴍᴜᴄʜ ᴘᴀᴛɪᴇɴᴄᴇ. 🥹✨"),
    (420, "7 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ! ᴛᴀʟᴋɪɴɢ ᴛᴏ ʏᴏᴜ ɪs ʜᴏɴᴇsᴛʟʏ ᴛʜᴇ ᴇᴀsɪᴇsᴛ ᴘᴀʀᴛ ᴏғ ᴍʏ ᴅᴀʏ. 🥹💬\n`[▓▓▓▓░░░░░░] 40%`"),
    (390, "6.5 ᴍɪɴ ʟᴇғᴛ — ɪɴɴᴏᴄᴇɴᴛ ғᴀᴄᴇ, ᴛᴏᴛᴀʟ ᴛʀᴏᴜʙʟᴇᴍᴀᴋᴇʀ ʙʀᴀɪɴ — sᴏʀʀʏ, ʙʀᴀɪɴ ᴛᴏʜ ʜᴀɪ ʜɪ ɴᴀʜɪ, ɪ ᴋɴᴏᴡ ᴛʜᴇ ᴛʀᴜᴛʜ! 😂🤍"),
    (360, "6 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴛʜᴇ ɢɪʀʟ ᴡɪᴛʜ ᴛʜᴇ ʙᴇsᴛ ᴠɪʙᴇ ᴀɴᴅ ᴛʜᴇ ᴘʀᴇᴛᴛɪᴇsᴛ sᴍɪʟᴇ. 🌸🦋\n`[▓▓▓▓▓░░░░░] 50%`"),
    (330, "5.5 ᴍɪɴ ʟᴇғᴛ — ʜᴀʟғᴡᴀʏ ᴛʜᴇʀᴇ! sᴍɪʟᴇ ᴀ ʟɪᴛᴛʟᴇ, ɪᴛ's ᴀʟᴍᴏsᴛ ʏᴏᴜʀ ᴅᴀʏ. 😊🎉"),
    (300, "5 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴄʜᴜᴅᴀɪʟ😂🤍. sᴏ ɢʟᴀᴅ ᴡᴇ ᴍᴇᴛ ᴏɴʟɪɴᴇ! 🫂✨\n`[▓▓▓▓▓▓░░░░] 60%`"),
    (270, "4.5 ᴍɪɴ ʟᴇғᴛ — ᴡᴏʀʟᴅ's sᴛʀᴇss ᴏɴ ᴏɴᴇ sɪᴅᴇ, ᴀɴᴅ ʟᴀᴜɢʜɪɴɢ ᴡɪᴛʜ ʏᴏᴜ ᴏɴ ᴛʜᴇ ᴏᴛʜᴇʀ. 😄💫"),
    (240, "4 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴘɢʟ 'ᴘʏᴀʀ sᴇ'. ɴᴇᴠᴇʀ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴡᴀʏ ʏᴏᴜ ᴄᴀʀᴇ ᴀʙᴏᴜᴛ ᴘᴇᴏᴘʟᴇ. 👑💖\n`[▓▓▓▓▓▓▓░░░] 70%`"),
    (210, "3.5 ᴍɪɴ ʟᴇғᴛ — ᴍᴀʏ ᴛʜɪs ʏᴇᴀʀ ʙᴇ ʏᴏᴜʀ ʜᴀᴘᴘɪᴇsᴛ, ᴄᴀʟᴍᴇsᴛ, ᴀɴᴅ ʙᴇsᴛ ᴏɴᴇ ʏᴇᴛ. 🌈🤍"),
    (180, "3 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ! ʏᴏᴜ ᴅᴇsᴇʀᴠᴇ ᴇᴠᴇʀʏ ʙɪᴛ ᴏғ ᴘᴇᴀᴄᴇ ᴀɴᴅ ʜᴀᴘᴘɪɴᴇss ᴄᴏᴍɪɴɢ ʏᴏᴜʀ ᴡᴀʏ. 🕊️💫\n`[▓▓▓▓▓▓▓▓░░] 80%`"),
    (150, "2.5 ᴍɪɴ ʟᴇғᴛ — ɴᴏ ᴍᴀᴛᴛᴇʀ ʜᴏᴡ ᴍᴜᴄʜ ɪ ᴛᴇᴀsᴇ ʏᴏᴜ, ʏᴏᴜ ᴋɴᴏᴡ ʏᴏᴜ'ʀᴇ sᴜᴘᴇʀ ᴘʀᴇᴄɪᴏᴜs. 🫶😊"),
    (120, "2 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ sᴏᴍᴇᴏɴᴇ ᴛʀᴜʟʏ ʀᴀʀᴇ. ʀᴇᴀʟʟʏ ʟᴜᴄᴋʏ ᴛᴏ ʜᴀᴠᴇ ʏᴏᴜ ᴀs ᴍʏ ʙᴇsᴛɪᴇ. 💎🤍\n`[▓▓▓▓▓▓▓▓▓░] 90%`"),
    (90,  "1.5 ᴍɪɴ ʟᴇғᴛ — ɢᴇᴛ ʀᴇᴀᴅʏ ᴘɢʟ ʙʜᴏᴏᴛɴɪ... ғɪɴᴀʟ sᴛʀᴇᴛᴄʜ! ⏳🔥"),
]

# Phase 2: Last 85 sec se 15 sec tak — har 5 second mein (15 messages)
FAST_WISHES = [
    (85, "85 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴍʏ ғᴀᴠᴏᴜʀɪᴛᴇ ᴘɢʟ! 😊✨"),
    (80, "80 sᴇᴄ ʟᴇғᴛ — ʏᴏᴜ'ʀᴇ ʟɪᴛᴇʀᴀʟʟʏ ɢᴏᴏᴅ ᴠɪʙᴇs ɪɴ ʜᴜᴍᴀɴ ғᴏʀᴍ! 🌸💫"),
    (75, "75 sᴇᴄ ʟᴇғᴛ — ᴛʜᴀɴᴋs ғᴏʀ ʙᴇɪɴɢ ᴍʏ ᴘᴀʀᴛɴᴇʀ-ɪɴ-ᴄʜᴀᴏs! 😂🤍"),
    (70, "70 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴅʀᴀᴍᴀ ǫᴜᴇᴇɴ! 👑😄"),
    (65, "65 sᴇᴄ ʟᴇғᴛ — ᴋᴇᴇᴘ ᴛʜᴀᴛ sᴍɪʟᴇ ᴏɴ, ɪᴛ sᴜɪᴛs ʏᴏᴜ ᴛʜᴇ ᴍᴏsᴛ! 🌷✨"),
    (60, "1 ᴍɪɴ ʟᴇғᴛ — ᴀʟᴍᴏsᴛ ᴛɪᴍᴇ! ʏᴏᴜʀ sᴘᴇᴄɪᴀʟ ᴅᴀʏ ɪs ᴀʙᴏᴜᴛ ᴛᴏ ʙᴇɢɪɴ... ⏳🔥"),
    (55, "55 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴍʏ ғᴀᴠᴏᴜʀɪᴛᴇ ʜᴜᴍᴀɴ! 🫶✨"),
    (50, "50 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴘʀɪɴᴄᴇss! 👑🌷"),
    (45, "45 sᴇᴄ ʟᴇғᴛ — ʏᴏᴜ ʜᴀᴠᴇ ᴛʜᴇ ᴘʀᴇᴛᴛɪᴇsᴛ ʜᴇᴀʀᴛ, ɢᴇɴᴜɪɴᴇʟʏ! 💖🦋"),
    (40, "40 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ sᴀғᴇsᴛ sᴘᴀᴄᴇ! 🧸🤍"),
    (35, "35 sᴇᴄ ʟᴇғᴛ — ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ᴀʟᴡᴀʏs ʙᴇɪɴɢ sᴏ ʀᴇᴀʟ ᴡɪᴛʜ ᴍᴇ! 🌟💬"),
    (30, "30 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ! sᴛᴀʏ ᴛʜɪs ᴍᴀɢɪᴄᴀʟ ᴀʟᴡᴀʏs. 🪄✨"),
    (25, "25 sᴇᴄ ʟᴇғᴛ — ɴᴏ ᴏɴᴇ ᴍᴀᴛᴄʜᴇs ʏᴏᴜʀ ᴠɪʙᴇ, sᴇʀɪᴏᴜsʟʏ! 💎👑"),
    (20, "20 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴛʜᴇ sᴡᴇᴇᴛᴇsᴛ sᴏᴜʟ! 🎀💫"),
    (15, "15 sᴇᴄ ʟᴇғᴛ — ɢᴇᴛ ʀᴇᴀᴅʏ... ᴛʜᴇ ʙᴇsᴛ ᴅᴀʏ sᴛᴀʀᴛs ɪɴ sᴇᴄᴏɴᴅs! ⏳🎉"),
]

# Phase 3: Last 10 sec live edit (FloodWait se bachne ke liye)
FINAL_COUNTDOWN = [
    (10, "10 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ғᴀᴠᴏᴜʀɪᴛᴇ ᴘᴇʀsᴏɴ! 🫶✨"),
    (9,  "9 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴘʀᴇᴛᴛʏ sᴏᴜʟ! 🌸💫"),
    (8,  "8 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴍʏ ʙᴇsᴛɪᴇ! 🫂🤍"),
    (7,  "7 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, sᴛᴀʏ ʜᴀᴘᴘʏ ᴀʟᴡᴀʏs! 😊🌈"),
    (6,  "6 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ʏᴏᴜ'ʀᴇ ᴛʀᴜʟʏ sᴘᴇᴄɪᴀʟ! 💎✨"),
    (5,  "5 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴘʀɪɴᴄᴇss! 👑💗"),
    (4,  "4 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴋᴇᴇᴘ sʜɪɴɪɴɢ! 🌟🦋"),
    (3,  "3 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, sᴏ ɢʀᴀᴛᴇғᴜʟ ғᴏʀ ʏᴏᴜ! 🥹🤍"),
    (2,  "2 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ... ⏳💓"),
    (1,  "1 sᴇᴄ ʟᴇғᴛ — ʜᴇʀᴇ ᴡᴇ ɢᴏ! 🎉✨"),
]

FINAL_MESSAGE = (
    "ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴘʀɪɴᴄᴇss 👑🎂\n"
    "`[▓▓▓▓▓▓▓▓▓▓] 100% — ᴜɴʟᴏᴄᴋᴇᴅ! 🎉`\n\n"
    "ᴡᴇ ᴍᴇᴛ ᴏɴʟɪɴᴇ, ᴀɴᴅ sᴏᴍᴇʜᴏᴡ ʏᴏᴜ ʙᴇᴄᴀᴍᴇ ᴏɴᴇ ᴏғ ᴛʜᴇ ʙᴇsᴛ ᴀɴᴅ ᴍᴏsᴛ sᴘᴇᴄɪᴀʟ ᴘᴇᴏᴘʟᴇ ɪɴ ᴍʏ ʟɪғᴇ. "
    "ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ᴀʟʟ ᴛʜᴇ ʟᴀᴜɢʜs, ᴛʜᴇ ʟᴀᴛᴇ ᴛᴀʟᴋs, ᴀɴᴅ ᴊᴜsᴛ ʙᴇɪɴɢ ʏᴏᴜʀ ɢᴇɴᴜɪɴᴇ sᴇʟғ. 🫂💫\n\n"
    "ɪ ʜᴏᴘᴇ ᴛʜɪs ɴᴇᴡ ʏᴇᴀʀ ʙʀɪɴɢs ʏᴏᴜ ᴇɴᴅʟᴇss ᴘᴇᴀᴄᴇ, ɢᴏᴏᴅ ʜᴇᴀʟᴛʜ, ᴀɴᴅ ᴇᴠᴇʀʏᴛʜɪɴɢ ʏᴏᴜʀ ʜᴇᴀʀᴛ ǫᴜɪᴇᴛʟʏ ᴡɪsʜᴇs ғᴏʀ. "
    "ᴀʟᴡᴀʏs sᴛᴀʏ ʜᴀᴘᴘʏ — ʏᴏᴜ ᴅᴇsᴇʀᴠᴇ ᴛʜᴇ ᴠᴇʀʏ ʙᴇsᴛ! 🤍🌸"
)

SPOILER_MESSAGE = (
    "|| ᴏɴᴇ ᴘʀᴏᴍɪsᴇ ғᴏʀ ᴛʜɪs ʏᴇᴀʀ: ɴᴏ ᴍᴀᴛᴛᴇʀ ʜᴏᴡ ʙᴜsʏ ʟɪғᴇ ɢᴇᴛs, ɪ'ᴍ ᴀʟᴡᴀʏs ᴊᴜsᴛ ᴏɴᴇ ᴍᴇssᴀɢᴇ ᴀᴡᴀʏ. "
    "ᴛʀᴇᴀᴛ ᴘᴇɴᴅɪɴɢ ʜᴀɪ ʏᴀᴀᴅ ʀᴀᴋʜɴᴀ! 🍕✨ ||"
)


async def sleep_until(target_dt: datetime):
    while True:
        remaining = (target_dt - datetime.now(IST)).total_seconds()
        if remaining <= 0:
            break
        await asyncio.sleep(min(remaining, 15.0))


@app.on_message(filters.me & filters.regex(r"^\.bday$"))
async def birthday_countdown(client: Client, message: Message):
    chat_id = message.chat.id
    await message.delete()

    now = datetime.now(IST)
    midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)

    await client.send_message(
        "me",
        f"✅ Reel-style Birthday countdown armed!\n"
        f"• Intro: {(midnight - timedelta(minutes=10, seconds=12)).strftime('%I:%M:%S %p')} IST\n"
        f"• Start (10m): {(midnight - timedelta(minutes=10)).strftime('%I:%M:%S %p')} IST\n"
        f"• Finale: {midnight.strftime('%I:%M:%S %p')} IST",
    )

    intro_msg = None
    for sec_offset, text in INTRO_STEPS:
        await sleep_until(midnight - timedelta(minutes=10, seconds=sec_offset))
        if intro_msg is None:
            intro_msg = await client.send_message(chat_id, text)
        else:
            try:
                await intro_msg.edit_text(text)
            except Exception:
                pass

    for sec_left, text in MINUTE_WISHES:
        await sleep_until(midnight - timedelta(seconds=sec_left))
        await client.send_message(chat_id, text, parse_mode=enums.ParseMode.MARKDOWN)

    for sec_left, text in FAST_WISHES:
        await sleep_until(midnight - timedelta(seconds=sec_left))
        await client.send_message(chat_id, text)

    countdown_msg = None
    for sec_left, text in FINAL_COUNTDOWN:
        await sleep_until(midnight - timedelta(seconds=sec_left))
        if sec_left in (10, 5):
            try:
                await client.send_chat_action(chat_id, enums.ChatAction.TYPING)
            except Exception:
                pass
        if countdown_msg is None:
            countdown_msg = await client.send_message(chat_id, text)
        else:
            try:
                await countdown_msg.edit_text(text)
            except Exception:
                pass

    await sleep_until(midnight)
    final_msg = await client.send_message(
        chat_id, FINAL_MESSAGE, parse_mode=enums.ParseMode.MARKDOWN
    )
    try:
        await client.pin_chat_message(chat_id, final_msg.id, disable_notification=True)
    except Exception:
        pass

    await sleep_until(midnight + timedelta(seconds=4))
    await client.send_message(
        chat_id, SPOILER_MESSAGE, parse_mode=enums.ParseMode.MARKDOWN
    )

    if VOICE_NOTE_MSG_ID:
        await sleep_until(midnight + timedelta(seconds=8))
        vn = await client.get_messages("me", VOICE_NOTE_MSG_ID)
        if vn and vn.voice:
            await client.send_voice(chat_id, vn.voice.file_id)


# Render free Web Service port-scan timeout rokne ke liye dummy server
@app.on_message(filters.me & filters.regex(r"^\.bdaytest$"))
async def birthday_test(client: Client, message: Message):
    chat_id = message.chat.id
    await message.delete()

    # Phase 0: Intro
    intro_msg = None
    for _, text in INTRO_STEPS:
        if intro_msg is None:
            intro_msg = await client.send_message(chat_id, text)
        else:
            try:
                await intro_msg.edit_text(text)
            except Exception:
                pass
        await asyncio.sleep(1.5)

    # Phase 1: 10m se 2m (1.5 sec gap mein fast test)
    for _, text in MINUTE_WISHES:
        await client.send_message(chat_id, text, parse_mode=enums.ParseMode.MARKDOWN)
        await asyncio.sleep(1.5)

    # Phase 2: 60s se 15s (1 sec gap mein fast test)
    for _, text in FAST_WISHES:
        await client.send_message(chat_id, text)
        await asyncio.sleep(1)

    # Phase 3: 10s se 1s live edit
    countdown_msg = None
    for sec_left, text in FINAL_COUNTDOWN:
        if sec_left in (10, 5):
            try:
                await client.send_chat_action(chat_id, enums.ChatAction.TYPING)
            except Exception:
                pass
        if countdown_msg is None:
            countdown_msg = await client.send_message(chat_id, text)
        else:
            try:
                await countdown_msg.edit_text(text)
            except Exception:
                pass
        await asyncio.sleep(0.8)

    # Phase 4: Finale + Pin + Spoiler
    final_msg = await client.send_message(
        chat_id, FINAL_MESSAGE, parse_mode=enums.ParseMode.MARKDOWN
    )
    try:
        await client.pin_chat_message(chat_id, final_msg.id, disable_notification=True)
    except Exception:
        pass

    await asyncio.sleep(2)
    await client.send_message(
        chat_id, SPOILER_MESSAGE, parse_mode=enums.ParseMode.MARKDOWN
    )

class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")


def run_server():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Health).serve_forever()


if __name__ == "__main__":
    threading.Thread(target=run_server, daemon=True).start()
    print("Pyrogram Userbot running...")
    app.run()

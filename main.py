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

# Reply-trigger state (chat_id -> asyncio.Event)
WAITING_FOR_REPLY = {}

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
    (40, "40 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴍʏ sᴀғᴇsᴛ sᴘᴀᴄᴇ! 🧸🤍"),
    (35, "35 sᴇᴄ ʟᴇғᴛ — ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ᴀʟᴡᴀʏs ʙᴇɪɴɢ sᴏ ʀᴇᴀʟ ᴡɪᴛʜ ᴍᴇ! 🌟💬"),
    (30, "30 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ! sᴛᴀʏ ᴛʜɪs ᴍᴀɢɪᴄᴀʟ ᴀʟᴡᴀʏs. 🪄✨"),
    (25, "25 sᴇᴄ ʟᴇғᴛ — ɴᴏ ᴏɴᴇ ᴍᴀᴛᴄʜᴇs ʏᴏᴜʀ ᴠɪʙᴇ, sᴇʀɪᴏᴜsʟʏ! 💎👑"),
    (20, "20 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴛʜᴇ sᴡᴇᴇᴛᴇsᴛ sᴏᴜʟ! 🎀💫"),
    (15, "15 sᴇᴄ ʟᴇғᴛ — ɢᴇᴛ ʀᴇᴀᴅʏ... ᴛʜᴇ ʙᴇsᴛ ᴅᴀʏ sᴛᴀʀᴛs ɪɴ sᴇᴄᴏɴᴅs! ⏳🎉"),
]

# Phase 3: Last 10 sec (alag-alag messages)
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

SCAN_STEPS = [
    "`[▓░░░░] 20%` sᴄᴀɴɴɪɴɢ ᴛᴀɴᴜ...",
    "`[▓▓░░░] 45%` ᴄʜᴇᴄᴋɪɴɢ ᴅɪᴍᴀᴀɢ... `ɴᴏᴛ ғᴏᴜɴᴅ` 😂",
    "`[▓▓▓░░] 70%` ᴅʀᴀᴍᴀ ʟᴇᴠᴇʟ... `99%` 🔥",
    "`[▓▓▓▓░] 90%` ᴠɪʙᴇ & ғʀɪᴇɴᴅsʜɪᴘ... `ᴛᴏᴘ ᴛɪᴇʀ` ✨",
    "`[▓▓▓▓▓] 100%` ʀᴇsᴜʟᴛ: `ᴄᴇʀᴛɪғɪᴇᴅ ᴄʜᴜᴅᴀɪʟ 🏅`\nʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴀɴᴜ!",
]

JHOOTH_STEPS = [
    "ᴛᴜ ʙᴀʜᴜᴛ ᴍᴀᴛᴜʀᴇ, sᴇʀɪᴏᴜs ᴀᴜʀ sᴀᴍᴀᴊʜᴅᴀᴀʀ ʜᴀɪ...",
    "ᴛᴜ ʙᴀʜᴜᴛ ᴍᴀᴛᴜʀᴇ, sᴇʀɪᴏᴜs ᴀᴜʀ...",
    "ᴛᴜ ʙᴀʜᴜᴛ ᴍᴀᴛᴜʀᴇ...",
    "...sᴏʀʀʏ, ᴊʜᴏᴏᴛ ɴᴀʜɪ ʙᴏʟ ᴘᴀʏᴀ 😂",
    "...sᴏʀʀʏ, ᴊʜᴏᴏᴛ ɴᴀʜɪ ʙᴏʟ ᴘᴀʏᴀ 😂\nʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴄʜᴜᴅᴀɪʟ! 👑",
]

FIREWORK_STEPS = [
    "🌌 🌌 🌌 🌌 🌌\n🌌 🌌 🚀 🌌 🌌",
    "🌌 🌌 🚀 🌌 🌌\n🌌 🌌 ✨ 🌌 🌌",
    "✨ 🎆 💥 🎆 ✨\n🌌 ✨ 🎂 ✨ 🌌",
    "🎉 ✨ 🎆 ✨ 🎉\n✨ 🎂 👑 🎂 ✨\nʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴀɴᴜ!",
    "🎆 🎉 ✨ 🎉 🎆\nʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴄʜᴜᴅᴀɪʟ 👑🎂",
]


async def sleep_until(target_dt: datetime):
    while True:
        remaining = (target_dt - datetime.now(IST)).total_seconds()
        if remaining <= 0:
            break
        await asyncio.sleep(min(remaining, 15.0))


@app.on_message(filters.private & filters.text & ~filters.regex(r"^\."))
async def handle_password_reply(client: Client, message: Message):
    chat_id = message.chat.id
    if chat_id not in WAITING_FOR_REPLY:
        return

    txt = message.text.strip().lower()
    if txt in ("haan", "ha", "haa", "yes", "y", "hn"):
        event = WAITING_FOR_REPLY.pop(chat_id)
        await message.reply_text("✅ ᴀᴄᴄᴇss ɢʀᴀɴᴛᴇᴅ! ᴄᴏɴғᴇssɪᴏɴ sᴀᴠᴇᴅ ғᴏʀᴇᴠᴇʀ 😂")
        event.set()
    elif txt in ("nahi", "no", "na", "nope", "n", "nhi"):
        await message.reply_text("ᴊʜᴏᴏᴛ ʙᴏʟɴᴀ ʙᴀɴᴅ ᴋᴀʀ 😒 sᴀᴄʜ ʟɪᴋʜ, ᴛᴀʙʜɪ ᴜɴʟᴏᴄᴋ ʜᴏɢᴀ!")


async def send_bonus_finale(client: Client, chat_id: int):
    # 1. Live Chudail Scanner (3 sec slow edits)
    scan_msg = await client.send_message(
        chat_id, SCAN_STEPS[0], parse_mode=enums.ParseMode.MARKDOWN
    )
    for step in SCAN_STEPS[1:]:
        await asyncio.sleep(3)
        try:
            await scan_msg.edit_text(step, parse_mode=enums.ParseMode.MARKDOWN)
        except Exception:
            pass

    # 2. Backspace / Jhooth Animation (3 sec slow edits)
    await asyncio.sleep(3)
    jhooth_msg = await client.send_message(chat_id, JHOOTH_STEPS[0])
    for frame in JHOOTH_STEPS[1:]:
        await asyncio.sleep(3)
        try:
            await jhooth_msg.edit_text(frame)
        except Exception:
            pass

    # 3. Fun Birthday Poll
    await asyncio.sleep(3)
    await client.send_poll(
        chat_id,
        question="ʙɪʀᴛʜᴅᴀʏ ᴘᴀʀᴛʏ ᴋᴀʙ ᴍɪʟ ʀᴀʜɪ ʜᴀɪ? 🎂",
        options=["ᴋᴀʟ ᴘᴀᴋᴋᴀ 🍕", "ɪs ᴡᴇᴇᴋᴇɴᴅ 🎉", "ᴍᴀɪɴ ᴋᴀɴᴊᴏᴏs ʜᴏᴏɴ 😂"],
        is_anonymous=False,
    )

    # 4. Interactive Password / Reply-Trigger
    await asyncio.sleep(3)
    event = asyncio.Event()
    WAITING_FOR_REPLY[chat_id] = event
    await client.send_message(
        chat_id,
        "ʟᴀsᴛ sᴜʀᴘʀɪsᴇ ᴜɴʟᴏᴄᴋ ᴋᴀʀɴᴇ ᴋᴇ ʟɪʏᴇ ᴇᴋ sɪᴍᴘʟᴇ sᴀᴡᴀᴀʟ:\n"
        "ᴋʏᴀ ᴛᴜ ᴄʜᴜᴅᴀɪʟ ʜᴀɪ? (ʀᴇᴘʟʏ ᴍᴇɪɴ 'ʜᴀᴀɴ' ʏᴀ 'ɴᴀʜɪ' ʟɪᴋʜ)",
    )
    try:
        # 5 min tak wait karega reply ke liye
        await asyncio.wait_for(event.wait(), timeout=300)
    except asyncio.TimeoutError:
        WAITING_FOR_REPLY.pop(chat_id, None)

    # 5. Mini Emoji Fireworks / Cake Animation (2.5 sec slow edits)
    await asyncio.sleep(2)
    fw_msg = await client.send_message(chat_id, FIREWORK_STEPS[0])
    for frame in FIREWORK_STEPS[1:]:
        await asyncio.sleep(2.5)
        try:
            await fw_msg.edit_text(frame)
        except Exception:
            pass


@app.on_message(filters.me & filters.regex(r"^\.bday$"))
async def birthday_countdown(client: Client, message: Message):
    chat_id = message.chat.id
    await message.delete()

    now = datetime.now(IST)
    midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)

    await client.send_message(
        "me",
        f"✅ Birthday countdown armed!\n"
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

    for sec_left, text in FINAL_COUNTDOWN:
        await sleep_until(midnight - timedelta(seconds=sec_left))
        await client.send_message(chat_id, text)

    await sleep_until(midnight)
    final_msg = await client.send_message(
        chat_id, FINAL_MESSAGE, parse_mode=enums.ParseMode.MARKDOWN
    )
    try:
        await client.pin_chat_message(chat_id, final_msg.id, disable_notification=True)
    except Exception:
        pass
    try:
        await client.send_reaction(chat_id, final_msg.id, "🎉")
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

    await asyncio.sleep(3)
    await send_bonus_finale(client, chat_id)


@app.on_message(filters.me & filters.regex(r"^\.bdaytest$"))
async def birthday_test(client: Client, message: Message):
    chat_id = message.chat.id
    await message.delete()

    # Phase 0: Intro (3.5 sec slow edits)
    intro_msg = None
    for _, text in INTRO_STEPS:
        if intro_msg is None:
            intro_msg = await client.send_message(chat_id, text)
        else:
            try:
                await intro_msg.edit_text(text)
            except Exception:
                pass
        await asyncio.sleep(3.5)

    # Phase 1: 10m se 1.5m (fast test)
    for _, text in MINUTE_WISHES:
        await client.send_message(chat_id, text, parse_mode=enums.ParseMode.MARKDOWN)
        await asyncio.sleep(1.5)

    # Phase 2: 85s se 15s (fast test)
    for _, text in FAST_WISHES:
        await client.send_message(chat_id, text)
        await asyncio.sleep(1)

    # Phase 3: 10s se 1s (alag-alag messages)
    for _, text in FINAL_COUNTDOWN:
        await client.send_message(chat_id, text)
        await asyncio.sleep(0.8)

    # Phase 4: Finale + Pin + Reaction + Spoiler
    final_msg = await client.send_message(
        chat_id, FINAL_MESSAGE, parse_mode=enums.ParseMode.MARKDOWN
    )
    try:
        await client.pin_chat_message(chat_id, final_msg.id, disable_notification=True)
    except Exception:
        pass
    try:
        await client.send_reaction(chat_id, final_msg.id, "🎉")
    except Exception:
        pass

    await asyncio.sleep(3)
    await client.send_message(
        chat_id, SPOILER_MESSAGE, parse_mode=enums.ParseMode.MARKDOWN
    )

    # Phase 5: Scanner + Backspace + Poll + Password + Fireworks
    await asyncio.sleep(3)
    await send_bonus_finale(client, chat_id)


# Render free Web Service port-scan timeout rokne ke liye dummy server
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

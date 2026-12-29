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

# Phase 1: 10 min se 2 min tak (9 messages)
MINUTE_WISHES = [
    (600, "10 min left — Happy Birthday in advance to the person who makes every ordinary day brighter! ✨🌙\n`[▓░░░░░░░░░] 10%`"),
    (540, "9 min left — Happy Birthday to my favourite notification on Telegram. 🤍📩\n`[▓▓░░░░░░░░] 20%`"),
    (480, "8 min left — Happy Birthday to someone genuinely kind, calm, and effortlessly special. 🫶🌿\n`[▓▓▓░░░░░░░] 30%`"),
    (420, "7 min left — Happy Birthday! Talking to you is honestly the easiest part of my day. 🥹💬\n`[▓▓▓▓░░░░░░] 40%`"),
    (360, "6 min left — Happy Birthday to the girl with the best vibe and the prettiest smile. 🌸🦋\n`[▓▓▓▓▓░░░░░] 50%`"),
    (300, "5 min left — Happy Birthday to my comfort person. So glad we met online! 🫂✨\n`[▓▓▓▓▓▓░░░░] 60%`"),
    (240, "4 min left — Happy Birthday, princess. Never change the way you care about people. 👑💖\n`[▓▓▓▓▓▓▓░░░] 70%`"),
    (180, "3 min left — Happy Birthday! You deserve every bit of peace and happiness coming your way. 🕊️💫\n`[▓▓▓▓▓▓▓▓░░] 80%`"),
    (120, "2 min left — Happy Birthday to someone truly rare. Really lucky to have you as my bestie. 💎🤍\n`[▓▓▓▓▓▓▓▓▓░] 90%`"),
]

# Phase 2: Last 1 minute — har 5 second mein naya message (10 messages)
FAST_WISHES = [
    (60, "1 min left — Almost time! Your special day is about to begin... ⏳🔥"),
    (55, "55 sec left — Happy Birthday to my favourite human! 🫶✨"),
    (50, "50 sec left — Happy Birthday, princess! 👑🌷"),
    (45, "45 sec left — You have the prettiest heart, genuinely! 💖🦋"),
    (40, "40 sec left — Happy Birthday to my safest space! 🧸🤍"),
    (35, "35 sec left — Thank you for always being so real with me! 🌟💬"),
    (30, "30 sec left — Happy Birthday! Stay this magical always. 🪄✨"),
    (25, "25 sec left — No one matches your vibe, seriously! 💎👑"),
    (20, "20 sec left — Happy Birthday to the sweetest soul! 🎀💫"),
    (15, "15 sec left — Get ready... the best day starts in seconds! ⏳🎉"),
]

# Phase 3: Last 10 sec live edit (FloodWait se bachne ke liye)
FINAL_COUNTDOWN = [
    (10, "10 sec left — Happy Birthday, favourite person! 🫶✨"),
    (9,  "9 sec left — Happy Birthday, pretty soul! 🌸💫"),
    (8,  "8 sec left — Happy Birthday, my bestie! 🫂🤍"),
    (7,  "7 sec left — Happy Birthday, stay happy always! 😊🌈"),
    (6,  "6 sec left — Happy Birthday, you're truly special! 💎✨"),
    (5,  "5 sec left — Happy Birthday, princess! 👑💗"),
    (4,  "4 sec left — Happy Birthday, keep shining! 🌟🦋"),
    (3,  "3 sec left — Happy Birthday, so grateful for you! 🥹🤍"),
    (2,  "2 sec left — Happy Birthday... ⏳💓"),
    (1,  "1 sec left — Here we go! 🎉✨"),
]

FINAL_MESSAGE = (
    "ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴘʀɪɴᴄᴇss 👑🎂\n"
    "`[▓▓▓▓▓▓▓▓▓▓] 100% — UNLOCKED! 🎉`\n\n"
    "We met online, and somehow you became one of the best and most special people in my life. "
    "Thank you for all the laughs, the late talks, and just being your genuine self. 🫂💫\n\n"
    "I hope this new year brings you endless peace, good health, and everything your heart quietly wishes for. "
    "Always stay happy — you deserve the very best! 🤍🌸"
)

SPOILER_MESSAGE = (
    "|| One promise for this year: no matter how busy life gets, I'm always just one message away. "
    "Treat pending hai yaad rakhna! 🍕✨ ||"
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

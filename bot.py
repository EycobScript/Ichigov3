import os
import random
import asyncio
import datetime
import json
import re
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton, InputFile
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, CallbackContext, MessageHandler, filters

TOKEN = "8759297787:AAHAdzJp3R3ooFhZx8uN1c4yznkDLCJjSls"
os.makedirs("database", exist_ok=True)

DATABASE_FILES = {
    "[ ᴍʟʙʙ ]": "database/mlbbmain.txt",
    "[ ᴄᴏᴅᴍ ]": "database/maingarena.txt",
    "[ ᴀᴜᴛʜɢᴏᴘ ]": "database/authgop.txt",
    "[ 100082 ]": "database/100082.txt",
    "[ ᴜᴘᴀss ]": "database/upass.txt",
    "[ ᴄᴏᴅᴀsʜᴏᴘ ]": "database/codashop.txt",
    "[ ɢᴍᴀɪʟ ]": "database/google.txt",
    "[ ɴᴇᴛғʟɪx ]": "database/netflix.txt",
    "[ 8 ʙᴀʟʟ ᴘᴏᴏʟ ]": "database/8ballpall.txt",
    "[ ᴄʟᴀsʜ ᴏғ ᴄʟᴀɴs ]": "database/supercell.txt",
    "[ ʜᴏᴛᴍᴀɪʟ ]": "database/hotmail.txt",
    "[ ғᴀᴄᴇʙᴏᴏᴋ ]": "database/facebook.txt",
    "[ ʙɪʟɪ-ʙɪʟɪ ]": "database/bilibili.txt",
    "[ ᴛɪᴋᴛᴏᴋ ]": "database/tiktok.txt",
    "[ ᴅɪsᴄᴏʀᴅ ]": "database/discord.txt",
    "[ ᴛɪᴋᴛᴏᴋ ]": "database/tiktok.txt",
    "[ ᴛᴡɪᴛᴛᴇʀ ]": "database/twitter.txt",
    "[ ɪɴsᴛᴀɢʀᴀᴍ ]": "database/instagram.txt",
    "[ ʀᴏʙʟᴏx ]": "database/roblox.txt",
}
LOG_FILE = "logs.loads"
MERGED_FILE = "merged_accounts.txt"
LINES_TO_SEND = 500        # Default lines to send for all databases
LINES_TO_SEND_ROBLOX = 150  # Lines to send for Roblox database
ACCESS_KEYS = {str(5446268639): "lifetime"} # Replace with your Telegram ID
LIFETIME_KEYS_FILE = "lifetime_keys.logs"
TIMED_KEYS_FILE = "timed_keys.json"  # Stores non-lifetime user access
ADMIN_ID = 5446268639  # Replace with your actual Telegram ID
PROOF_FEEDBACK_LINK = "https://t.me/DanielMainChannell"  # Replace with your Proof channel link
FEEDBACK_LINK = "https://t.me/Feedbackniichigo"  # Replace with your Feedback channel link
# Use actual channel ID - get from: https://t.me/Feedbackniichigo and forward a message to @userinfobot
FEEDBACK_CHANNEL_ID = -1003860788356  # IMPORTANT: Use INTEGER (not string) and ensure bot is admin in channel
AD_USAGE_FILE = "ad_usage.json"
AD_MAX_PER_DAY = 5
USER_DATA_FILE = "user_data.json"
GENERATION_COOLDOWN = 10  # 10 seconds cooldown between generations
user_generation_cooldown = {}  # Track last generation time per user

# ========== PREMIUM FEATURES FILES ==========
BANNED_USERS_FILE = "banned_users.json"
MAINTENANCE_FILE = "maintenance_status.json"

def load_user_data():
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_user_data(data):
    with open(USER_DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

user_data = load_user_data()

# ========== PREMIUM FEATURE HELPERS ==========

def load_json_file(filename, default=None):
    """Generic JSON loader"""
    if default is None:
        default = {}
    if os.path.exists(filename):
        try:
            with open(filename, "r") as f:
                return json.load(f)
        except:
            return default
    return default

def save_json_file(filename, data):
    """Generic JSON saver"""
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)

# Ban/Unban System
def ban_user(user_id, reason=""):
    """Ban a user"""
    banned = load_json_file(BANNED_USERS_FILE, {})
    banned[str(user_id)] = {
        "banned_at": datetime.datetime.now().isoformat(),
        "reason": reason
    }
    save_json_file(BANNED_USERS_FILE, banned)

def unban_user(user_id):
    """Unban a user"""
    banned = load_json_file(BANNED_USERS_FILE, {})
    if str(user_id) in banned:
        del banned[str(user_id)]
        save_json_file(BANNED_USERS_FILE, banned)
        return True
    return False

def is_user_banned(user_id):
    """Check if user is banned"""
    banned = load_json_file(BANNED_USERS_FILE, {})
    return str(user_id) in banned

# Maintenance Mode
def set_maintenance_mode(enabled, message=""):
    """Enable/disable maintenance mode"""
    data = {
        "enabled": enabled,
        "message": message,
        "enabled_at": datetime.datetime.now().isoformat()
    }
    save_json_file(MAINTENANCE_FILE, data)

def get_maintenance_status():
    """Get maintenance status"""
    data = load_json_file(MAINTENANCE_FILE, {"enabled": False, "message": ""})
    return data.get("enabled", False), data.get("message", "")



# TXT Splitter & Merger
def split_txt_file(file_path, lines_per_file=500):
    """Split TXT file into multiple files"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        files_created = []
        for i, chunk in enumerate([lines[j:j + lines_per_file] for j in range(0, len(lines), lines_per_file)]):
            output_path = f"{file_path.replace('.txt', '')}_part{i+1}.txt"
            with open(output_path, "w", encoding="utf-8") as f:
                f.writelines(chunk)
            files_created.append(output_path)
        
        return files_created
    except Exception as e:
        print(f"Error splitting file: {e}")
        return []

def merge_txt_files(file_list, output_name="merged.txt"):
    """Merge multiple TXT files"""
    try:
        with open(output_name, "w", encoding="utf-8") as outfile:
            for filename in file_list:
                if os.path.exists(filename):
                    with open(filename, "r", encoding="utf-8") as infile:
                        outfile.write(infile.read())
                        outfile.write("\n")
        return output_name
    except Exception as e:
        print(f"Error merging files: {e}")
        return None

def load_ad_usage():
    if os.path.exists(AD_USAGE_FILE):
        with open(AD_USAGE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_ad_usage(data):
    with open(AD_USAGE_FILE, "w") as f:
        json.dump(data, f, indent=4)

ad_usage = load_ad_usage()

def load_lifetime_keys():
    """Load lifetime access users from file."""
    if os.path.exists(LIFETIME_KEYS_FILE):
        with open(LIFETIME_KEYS_FILE, "r") as file:
            return json.load(file)
    return {}

def save_lifetime_keys():
    """Save lifetime access users to file."""
    with open(LIFETIME_KEYS_FILE, "w") as file:  # Fixed: was "r"
        json.dump({k: v for k, v in ACCESS_KEYS.items() if v == "lifetime"}, file)

def load_timed_keys():
    """Load timed (non-lifetime) user access from file."""
    if os.path.exists(TIMED_KEYS_FILE):
        with open(TIMED_KEYS_FILE, "r") as f:
            raw = json.load(f)
        result = {}
        for uid, expiry_str in raw.items():
            try:
                result[uid] = datetime.datetime.fromisoformat(expiry_str)
            except Exception:
                pass
        return result
    return {}

def save_timed_keys():
    """Save timed user access to file (serialize datetime to ISO string)."""
    timed = {
        k: v.isoformat()
        for k, v in ACCESS_KEYS.items()
        if isinstance(v, datetime.datetime)
    }
    with open(TIMED_KEYS_FILE, "w") as f:
        json.dump(timed, f, indent=4)

ACCESS_KEYS.update(load_lifetime_keys())
ACCESS_KEYS.update(load_timed_keys())

def load_logs():
    """Load log data from file."""
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    return {}

def save_logs(data):
    """Save logs to file."""
    with open(LOG_FILE, "w") as f:
        json.dump(data, f, indent=4)

logs = load_logs()

async def generate_vince_file(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if not has_access(user_id):
        await update.message.reply_text("ʏᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss ᴛᴏ ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ")
        return

    if len(context.args) == 0 or not context.args[0].isdigit():
        await update.message.reply_text("*ɪɴᴠᴀʟɪᴅ ғᴏʀᴍᴀᴛ. Pʟᴇᴀsᴇ ᴜsᴇ /ᴠɪɴᴄᴇ (sɪᴢᴇ) ᴡɪᴛʜ ᴀ sɪᴢᴇ ʙᴇᴛᴡᴇᴇɴ 1ᴍʙ ᴀɴᴅ 50ᴍʙ.*", parse_mode="Markdown")
        return

    size_mb = int(context.args[0])
    if size_mb < 1 or size_mb > 50:
        await update.message.reply_text("ᴏɴʟʏ ғɪʟᴇs ʙᴇᴛᴡᴇᴇɴ 1MB ᴀɴᴅ 50MB ᴀʀᴇ ᴀʟʟᴏᴡᴇᴅ.", parse_mode="Markdown")
        return

    # Convert MB to bytes (1MB = 1,048,576 bytes)
    target_size = size_mb * 1048576

    # Check kung may laman ang logs.txt
    if not os.path.exists("logs.txt"):
        await update.message.reply_text("*ᴛʜᴇ ғɪʟᴇ ʟᴏɢs.ᴛxᴛ ɪs ᴍɪssɪɴɢ ᴏʀ ᴡᴀs ɴᴏᴛ ᴅᴇᴛᴇᴄᴛᴇᴅ.ᴋɪɴᴅʟʏ ᴄᴏɴᴛᴀᴄt @Ichigopogi ᴛᴏ ғɪx ᴛʜɪs ᴘʀᴏʙʟᴇᴍ.*")
        return

    with open("logs", "r", encoding="utf-8") as f:
        lines = f.readlines()

    if not lines:
        await update.message.reply_text("*ᴛʜᴇ ғɪʟᴇ ʟᴏɢs.ᴛxᴛ ɪs ᴍɪssɪɴɢ ᴏʀ ᴡᴀs ɴᴏᴛ ᴅᴇᴛᴇᴄᴛᴇᴅ.ᴋɪɴᴅʟʏ ᴄᴏɴᴛᴀᴄᴛ ᴀxᴇʟ ᴛᴏ ғɪx ᴛʜɪs ᴘʀᴏʙʟᴇᴍ.*")
        return

    # Estimate bytes per line (kunin average)
    avg_line_size = sum(len(line.encode('utf-8')) for line in lines) / len(lines)
    estimated_lines = int(target_size / avg_line_size)

    # Limit sa dami ng available lines
    selected_lines = lines[:min(estimated_lines, len(lines))]

    # Generate exact file
    file_name = f"KEN_{size_mb}MB.txt"
    with open(file_name, "w", encoding="utf-8") as f:
        f.writelines(selected_lines)

    # Send file
    with open(file_name, "rb") as f:
        await update.message.reply_document(document=InputFile(f), caption=f"✅ *Generated {size_mb}MB logs file!*", parse_mode="Markdowns")

async def vince_searcher(update: Update, context: CallbackContext):
    try:
        os.remove(filename)
    except Exception:
        pass
    user_id = update.callback_query.from_user.id
    if not has_access(user_id):
        await update.callback_query.answer("ʏᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss ᴛᴏ ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ")
        return

    await update.callback_query.message.edit_text(
        "*ᴋɪɴᴅʟʏ sᴘᴇᴄɪғʏ ᴀ ғɪʟᴇ sɪᴢᴇ ʙᴇᴛᴡᴇᴇɴ 1ᴍʙ ᴀɴᴅ 50ᴍʙ ᴛᴏ ᴘʀᴏᴄᴇᴇᴅ ᴡɪᴛʜ ɢᴇɴᴇʀᴀᴛɪᴏɴ.*\n\n"
        "*ᴇxᴀᴍᴘʟᴇ:* /ICHIGO 10 ( ғᴏʀ 10ᴍʙ ғɪʟᴇ )",
        parse_mode="Markdown"
    )

async def send_tool(update: Update, context: CallbackContext):
    query = update.callback_query
    user_id = query.from_user.id
    if not has_access(user_id):
        await query.answer("ʏᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss ᴛᴏ ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ")
        return

    tool_files = {
        "isa_tools": "ISA_Tools.zip",
        "vince_tools": "Vince_Tools.zip"
    }

    selected_tool = query.data
    file_name = tool_files.get(selected_tool)

    if not file_name or not os.path.exists(file_name):
        await query.message.edit_text("ᴛʜɪs ᴛᴏᴏʟ ғɪʟᴇ ɪs ᴇᴍᴘᴛʏ.*")
        return

    await query.message.edit_text("*ᴜᴘʟᴏᴀᴅɪɴɢ...*")
    await asyncio.sleep(2)

    with open(file_name, "rb") as f:
        await query.message.reply_document(document=InputFile(f), caption=f"✅ *Here's `{file_name}`!*", parse_mode="Markdown")

async def tools_menu(update: Update, context: CallbackContext):  
    try:
        os.remove(filename)
    except Exception:
        pass
    query = update.callback_query
    user_id = query.from_user.id
    if not has_access(user_id):
        await query.answer("ʏᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss ᴛᴏ ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ")
        return

    keyboard = [
        [InlineKeyboardButton("🔧 ISA Tools", callback_data="isa_tools")],
        [InlineKeyboardButton("🔨 Vince Tools", callback_data="vince_tools")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.message.edit_text(
        "🛠 *Piliin ang tool na gusto mong i-download!*",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

import string

async def genkey(update: Update, context: CallbackContext):
    """Entry point for genkey — works from /genkey command or button."""
    if update.message:
        user_id = update.message.from_user.id
    else:
        user_id = update.callback_query.from_user.id

    if user_id != ADMIN_ID:
        if update.message:
            await update.message.reply_text("*ᴜɴᴀᴜᴛʜᴏʀɪᴢᴇᴅ ᴀᴄᴄᴇss.*", parse_mode="Markdown")
        else:
            await update.callback_query.answer("⛔ ᴀᴅᴍɪɴ ᴏɴʟʏ.")
        return

    # Ask for amount first
    context.user_data["awaiting_key_amount"] = True
    text = (
        "────────────────────────\n"
        "  🔑 *ɢᴇɴᴇʀᴀᴛᴇ ᴋᴇʏs*\n"
        "────────────────────────\n"
        "ʜᴏᴡ ᴍᴀɴʏ ᴋᴇʏs ᴅᴏ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ɢᴇɴᴇʀᴀᴛᴇ?\n\n"
        "_ᴇxᴀᴍᴘʟᴇ: `1`, `5`, `10`_"
    )
    if update.message:
        await update.message.reply_text(text, parse_mode="Markdown")
    else:
        await update.callback_query.message.edit_text(text, parse_mode="Markdown")


async def genkey_show_duration(update: Update, context: CallbackContext):
    """Show duration buttons after amount is confirmed."""
    amount = context.user_data.get("key_amount", 1)
    keyboard = [
        [
            InlineKeyboardButton("[ 1 ʜᴏᴜʀ ]", callback_data="duration:1hour"),
            InlineKeyboardButton("[ 6 ʜᴏᴜʀs ]", callback_data="duration:6hours")
        ],
        [
            InlineKeyboardButton("[ 1 ᴅᴀʏ ]", callback_data="duration:1day"),
            InlineKeyboardButton("[ 1 ᴡᴇᴇᴋ ]", callback_data="duration:1week")
        ],
        [
            InlineKeyboardButton("[ 1 ᴍᴏɴᴛʜ ]", callback_data="duration:1month"),
            InlineKeyboardButton("[ 1 ʏᴇᴀʀ ]", callback_data="duration:1year")
        ],
        [
            InlineKeyboardButton("[ ʟɪғᴇᴛɪᴍᴇ ]", callback_data="duration:lifetime"),
            InlineKeyboardButton("[ ᴄᴜsᴛᴏᴍ ᴅᴜʀᴀᴛɪᴏɴ ]", callback_data="duration:custom")
        ],
        [
            InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="admin_panel")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"────────────────────────\n"
        f"  🔑 *ɢᴇɴᴇʀᴀᴛᴇ ᴋᴇʏs*\n"
        f"────────────────────────\n"
        f"📦 *ᴀᴍᴏᴜɴᴛ:* `{amount}` ᴋᴇʏ{'s' if amount > 1 else ''}\n\n"
        f"ɴᴏᴡ sᴇʟᴇᴄᴛ ᴅᴜʀᴀᴛɪᴏɴ:",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

async def duration_selection(update: Update, context: CallbackContext):
    """Handle the user's selection of duration for key generation."""
    query = update.callback_query
    duration = query.data.split(":")[1]
    amount = context.user_data.get("key_amount", 1)

    if duration == "custom":
        context.user_data["awaiting_custom_duration"] = True
        await query.message.reply_text(
            "*ᴇɴᴛᴇʀ ᴛʜᴇ ᴄᴜsᴛᴏᴍ ᴅᴜʀᴀᴛɪᴏɴ (e.g., '2 days', '3 hours'):*",
            parse_mode="Markdown"
        )
        return

    duration_map = {
        '1hour': datetime.timedelta(hours=1),
        '6hours': datetime.timedelta(hours=6),
        '1day': datetime.timedelta(days=1),
        '1week': datetime.timedelta(weeks=1),
        '1month': datetime.timedelta(days=30),
        '1year': datetime.timedelta(days=365),
        'lifetime': None
    }

    expiration_time = "lifetime" if duration == "lifetime" else datetime.datetime.now() + duration_map[duration]
    expiry_text = "ʟɪғᴇᴛɪᴍᴇ" if expiration_time == "lifetime" else f"ᴠᴀʟɪᴅ ᴜɴᴛɪʟ: {expiration_time.strftime('%Y-%m-%d')}"

    # Generate keys (bulk)
    generated_keys = []
    for _ in range(amount):
        key = ''.join(random.choice(string.digits) for _ in range(8))
        formatted_key = f"ICHIGO-{key}"
        ACCESS_KEYS[formatted_key] = expiration_time
        generated_keys.append(formatted_key)

    if expiration_time == "lifetime":
        save_lifetime_keys()

    # Build message
    keys_text = "\n".join([f"`{k}`" for k in generated_keys])
    await query.message.reply_text(
        f"────────────────────────\n"
        f"  🔑 *ɢᴇɴᴇʀᴀᴛᴇᴅ ᴋᴇʏs*\n"
        f"────────────────────────\n"
        f"📦 *ᴀᴍᴏᴜɴᴛ:* `{amount}`\n"
        f"⏳ *{expiry_text}*\n"
        f"────────────────────────\n"
        f"{keys_text}\n"
        f"────────────────────────\n"
        f"📋 _Tap a key to copy_",
        parse_mode="Markdown"
    )

async def parse_custom_duration(text: str):
    """Parse a duration string like '2days', '3hours', etc. into a timedelta."""
    pattern = r"(\d+)\s*(hour|hours|hr|day|days|week|weeks|month|months|year|years|minute|minutes|min|m)s?"
    match = re.match(pattern, text.lower().strip())
    if not match:
        return None
    quantity = int(match.group(1))
    unit = match.group(2)

    if unit in ["minute", "minutes", "min", "m"]:
        return datetime.timedelta(minutes=quantity)
    elif unit in ["hour", "hours", "hr"]:
        return datetime.timedelta(hours=quantity)
    elif unit in ["day", "days"]:
        return datetime.timedelta(days=quantity)
    elif unit in ["week", "weeks"]:
        return datetime.timedelta(weeks=quantity)
    elif unit in ["month", "months"]:
        return datetime.timedelta(days=30*quantity)
    elif unit in ["year", "years"]:
        return datetime.timedelta(days=365*quantity)
    return None

async def handle_custom_duration_message(update: Update, context: CallbackContext):
    """Handle the custom duration message after user selects 'Custom Duration'."""
    if not context.user_data.get("awaiting_custom_duration"):
        return

    text = update.message.text
    amount = context.user_data.get("key_amount", 1)

    parsed_duration = await parse_custom_duration(text)
    if not parsed_duration:
        await update.message.reply_text("*ɪɴᴠᴀʟɪᴅ ғᴏʀᴍᴀᴛ* ᴇxᴀᴍᴘʟᴇ: 1ᴅᴀʏs, 3ʜᴏᴜʀs, 1ᴡᴇᴇᴋ.", parse_mode="Markdown")
        return

    expiration_time = datetime.datetime.now() + parsed_duration
    expiry_text = f"ᴠᴀʟɪᴅ ᴜɴᴛɪʟ: {expiration_time.strftime('%Y-%m-%d')}"

    generated_keys = []
    for _ in range(amount):
        key = ''.join(random.choice(string.digits) for _ in range(8))
        formatted_key = f"ICHIGO-{key}"
        ACCESS_KEYS[formatted_key] = expiration_time
        generated_keys.append(formatted_key)

    keys_text = "\n".join([f"`{k}`" for k in generated_keys])
    await update.message.reply_text(
        f"────────────────────────\n"
        f"  🔑 *ɢᴇɴᴇʀᴀᴛᴇᴅ ᴋᴇʏs*\n"
        f"────────────────────────\n"
        f"📦 *ᴀᴍᴏᴜɴᴛ:* `{amount}`\n"
        f"⏳ *{expiry_text}*\n"
        f"────────────────────────\n"
        f"{keys_text}\n"
        f"────────────────────────\n"
        f"📋 _Tap a key to copy_",
        parse_mode="Markdown"
    )

    context.user_data["awaiting_custom_duration"] = False
    context.user_data["key_amount"] = 1

async def enter_key(update: Update, context: CallbackContext):
    """User enters a key to gain access. Keys are one-time use only."""
    if len(context.args) == 0:
        await update.message.reply_text("⚠️ *Kulang ang command!*\nUsage: `/key <access_key>`", parse_mode="Markdown")
        return

    key = context.args[0]
    user_id = str(update.message.from_user.id)  # Convert user ID to string
    username = update.message.from_user.username or "Unknown User"
    current_time = datetime.datetime.now().strftime("%Y-%m-%d ")  # Format Date & Time

    # CHECK IF THE KEY EXISTS
    if key in ACCESS_KEYS:
        expiration_time = ACCESS_KEYS[key]  # Get expiration time before deleting
        del ACCESS_KEYS[key]  # DELETE KEY AFTER USE (ONE-TIME USE ONLY)

        # Grant access to user
        ACCESS_KEYS[user_id] = expiration_time

        # Save username
        user_data[user_id] = username
        save_user_data(user_data)

        # Save keys if applicable
        if expiration_time == "lifetime":
            save_lifetime_keys()
            key_type = "ʟɪғᴇᴛɪᴍᴇ ᴀᴄᴄᴇss"
        else:
            save_timed_keys()  # ← persist timed access so restart keeps it
            key_type = f"ᴇxᴘɪʀᴇᴅ ᴏɴ: `{expiration_time.strftime('%Y-%m-%d')}`" if isinstance(expiration_time, datetime.datetime) else "Unknown Expiry"

        # User confirmation
        await update.message.reply_text(
            "*ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ ɪᴄʜɪɢᴏ ɢᴇɴᴇʀᴀᴛᴏʀ ʙᴏᴛ*\n"
            "*ᴜsᴇ [ /sᴛᴀʀᴛ ] ᴛᴏ sᴛᴀʀᴛ ᴀɴᴅ ᴜsᴇ ᴏᴜʀ ʙᴏᴛ*",
            parse_mode="Markdown"
        )

        # Notify the admin with formatted details
        admin_message = (
            "────────────────────────\n"
            "*ᴋᴇʏ ʜᴀs ʙᴇᴇɴ sᴜᴄᴇssғᴜʟʟʏ ʀᴇᴅᴇᴇᴍᴇᴅ*\n"
            "────────────────────────\n"
            f"*୨୧ ᴜsᴇʀɴᴀᴍᴇ:* `{username}`\n"
            f"*୨୧ ᴜsᴇʀ ɪᴅ:* `{user_id}`\n"
            f"**୨୧ {key_type}\n"
            "────────────────────────"
        )
        await context.bot.send_message(chat_id=ADMIN_ID, text=admin_message, parse_mode="Markdown")
        return

    # ❌ INVALID KEY RESPONSE
    await update.message.reply_text("*ᴛʜᴇ ᴋᴇʏ ɪs ɪɴᴄᴏʀʀᴇᴄᴛ ᴏʀ ʜᴀs ᴀʟʀᴇᴀᴅʏ ʙᴇᴇɴ ᴜsᴇᴅ.*", parse_mode="Markdown")

def has_access(user_id):
    """Check if the user has access and remove expired access."""
    user_id_str = str(user_id)  # Convert to string for consistency

    if user_id_str in ACCESS_KEYS:
        if ACCESS_KEYS[user_id_str] == "lifetime":
            return True
        elif isinstance(ACCESS_KEYS[user_id_str], datetime.datetime):
            # Remove expired access and persist deletion
            if datetime.datetime.now() > ACCESS_KEYS[user_id_str]:
                del ACCESS_KEYS[user_id_str]
                save_timed_keys()  # ← persist deletion so restart won't restore expired user
                return False
            return True

    return False  # No access

def cleanup_expired_keys_sync():
    """Remove expired timed keys on startup and persist changes."""
    expired = [
        uid for uid, expiry in list(ACCESS_KEYS.items())
        if isinstance(expiry, datetime.datetime) and datetime.datetime.now() > expiry
    ]
    if expired:
        for uid in expired:
            del ACCESS_KEYS[uid]
        save_timed_keys()

async def checkers_menu(update: Update, context: CallbackContext):
    query = update.callback_query
    user_id = query.from_user.id
    if not has_access(user_id):
        await query.answer("ʏᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴘᴇʀᴍɪssɪᴏɴ ᴛᴏ ᴀᴄᴄᴇss ᴛʜɪs ғᴜɴᴄᴛɪᴏɴ.")
        return

    keyboard = [
        [InlineKeyboardButton("🎯 CODM Checker", callback_data="codm_checker")],
        [InlineKeyboardButton("🎮 Roblox Checker", callback_data="roblox_checker")],
        [InlineKeyboardButton("⚔️ ML Checker", callback_data="ml_checker")],
        [InlineKeyboardButton("💰 Codashop Checker", callback_data="codashop_checker")],  # <-- New Codashop Checker Button
        [InlineKeyboardButton("🔙 Back", callback_data="menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.message.edit_text(
        "🛠 *Piliin ang checker na gusto mong gamitin!*",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

# Help menu handler
async def help_menu(update: Update, context: CallbackContext):
    """Send help information when user clicks the Help button."""
    help_text = (
        "📚 <b>Help Section:</b>\n\n"
        "Welcome to ICHIGO Premium Generator Bot!\n\n"
        "• Use /start to open the main menu.\n"
        "• Select <b>Database</b> to choose from available databases.\n"
        "• Use your access key with /key &lt;your_key&gt; to gain access.\n"
        "• For assistance, contact the admin.\n\n"
        "Thank you for using our bot!"
    )
    if update.callback_query:
        await update.callback_query.message.edit_text(help_text, parse_mode="HTML")
    elif update.message:
        await update.message.reply_text(help_text, parse_mode="HTML")

# ============================================================
# ADMIN PANEL
# ============================================================

async def admin_panel(update: Update, context: CallbackContext):
    if update.callback_query:
        user_id = update.callback_query.from_user.id
    else:
        user_id = update.message.from_user.id

    if user_id != ADMIN_ID:
        if update.callback_query:
            await update.callback_query.answer("⛔ ᴀᴅᴍɪɴ ᴏɴʟʏ.")
        else:
            await update.message.reply_text("⛔ *ᴜɴᴀᴜᴛʜᴏʀɪᴢᴇᴅ.*", parse_mode="Markdown")
        return

    keyboard = [
        [
            InlineKeyboardButton("[ 🔑 ɢᴇɴ ᴋᴇʏ ]", callback_data="admin_genkey"),
            InlineKeyboardButton("[ 🗑 ᴅᴇʟᴇᴛᴇ ᴋᴇʏ ]", callback_data="admin_deletekey"),
        ],
        [
            InlineKeyboardButton("[ 👥 ᴜsᴇʀs ]", callback_data="admin_users"),
            InlineKeyboardButton("[ 📢 ʙʀᴏᴀᴅᴄᴀsᴛ ]", callback_data="admin_broadcast"),
        ],
        [
            InlineKeyboardButton("[ 📂 ᴜᴘʟᴏᴀᴅ ᴅᴀᴛᴀʙᴀsᴇ ]", callback_data="admin_db_upload"),
        ],
        [
            InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="menu")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    text = (
        "────────────────────────\n"
        "  🛡 *ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ*\n"
        "────────────────────────\n"
        "ᴄʜᴏᴏsᴇ ᴀɴ ᴀᴄᴛɪᴏɴ ʙᴇʟᴏᴡ:"
    )
    if update.callback_query:
        await update.callback_query.message.edit_text(text, parse_mode="Markdown", reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode="Markdown", reply_markup=reply_markup)


async def admin_deletekey_prompt(update: Update, context: CallbackContext):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("⛔ ᴀᴅᴍɪɴ ᴏɴʟʏ.")
        return
    context.user_data["awaiting_delete_key"] = True
    await query.message.edit_text(
        "────────────────────────\n"
        "  🗑 *ᴅᴇʟᴇᴛᴇ ᴋᴇʏ*\n"
        "────────────────────────\n"
        "ᴘʟᴇᴀsᴇ sᴇɴᴅ ᴛʜᴇ ᴋᴇʏ ᴏʀ ᴜsᴇʀ ɪᴅ ᴛᴏ ᴅᴇʟᴇᴛᴇ:\n\n"
        "_ᴇxᴀᴍᴘʟᴇ: `ICHIGO-12345678` ᴏʀ ᴜsᴇʀ ɪᴅ_",
        parse_mode="Markdown"
    )


async def handle_delete_key_message(update: Update, context: CallbackContext):
    if not context.user_data.get("awaiting_delete_key"):
        return
    if update.message.from_user.id != ADMIN_ID:
        return

    target = update.message.text.strip()
    context.user_data["awaiting_delete_key"] = False

    if target in ACCESS_KEYS:
        del ACCESS_KEYS[target]
        if os.path.exists(LIFETIME_KEYS_FILE):
            save_lifetime_keys()
        await update.message.reply_text(
            f"────────────────────────\n"
            f"✅ *ᴋᴇʏ/ᴜsᴇʀ ᴅᴇʟᴇᴛᴇᴅ*\n"
            f"────────────────────────\n"
            f"🗑 `{target}` ʜᴀs ʙᴇᴇɴ ʀᴇᴍᴏᴠᴇᴅ.",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text(
            f"────────────────────────\n"
            f"❌ *ɴᴏᴛ ғᴏᴜɴᴅ*\n"
            f"────────────────────────\n"
            f"`{target}` ᴅᴏᴇs ɴᴏᴛ ᴇxɪsᴛ ɪɴ ᴛʜᴇ sʏsᴛᴇᴍ.",
            parse_mode="Markdown"
        )


async def admin_users(update: Update, context: CallbackContext):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("⛔ ᴀᴅᴍɪɴ ᴏɴʟʏ.")
        return

    now = datetime.datetime.now()
    lines = ["────────────────────────\n👥 *ᴜsᴇʀ ʟɪsᴛ*\n────────────────────────\n"]
    count = 0
    for uid, expiry in ACCESS_KEYS.items():
        # Skip unredeemed keys (ICHIGO- prefix), show users only
        if str(uid).startswith("ICHIGO-"):
            continue

        uname = user_data.get(uid, "Unknown")
        display = f"@{uname}" if uname != "Unknown" else f"ID: {uid}"

        if expiry == "lifetime":
            status = "♾ ʟɪғᴇᴛɪᴍᴇ"
        elif isinstance(expiry, datetime.datetime):
            if now > expiry:
                status = "❌ ᴇxᴘɪʀᴇᴅ"
            else:
                status = f"✅ {expiry.strftime('%Y-%m-%d')}"
        else:
            status = "⚙️ ᴀᴅᴍɪɴ"

        lines.append(f"👤 {display} — {status}")
        count += 1

    lines.append(f"\n────────────────────────\n📊 *ᴛᴏᴛᴀʟ:* `{count}` ᴜsᴇʀs")
    text = "\n".join(lines)

    keyboard = [[InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="admin_panel")]]
    await query.message.edit_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))


async def admin_broadcast_menu(update: Update, context: CallbackContext):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("⛔ ᴀᴅᴍɪɴ ᴏɴʟʏ.")
        return

    keyboard = [
        [
            InlineKeyboardButton("[ 🚨 ᴀʟᴇʀᴛ ]", callback_data="bc_type:alert"),
            InlineKeyboardButton("[ 📣 ᴀɴɴᴏᴜɴᴄᴇ ]", callback_data="bc_type:announce"),
        ],
        [
            InlineKeyboardButton("[ 🔄 ᴜᴘᴅᴀᴛᴇ ]", callback_data="bc_type:update"),
        ],
        [InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="admin_panel")]
    ]
    await query.message.edit_text(
        "────────────────────────\n"
        "  📢 *ʙʀᴏᴀᴅᴄᴀsᴛ*\n"
        "────────────────────────\n"
        "ᴄʜᴏᴏsᴇ ʙʀᴏᴀᴅᴄᴀsᴛ ᴛʏᴘᴇ:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def admin_broadcast_type(update: Update, context: CallbackContext):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("⛔ ᴀᴅᴍɪɴ ᴏɴʟʏ.")
        return

    bc_type = query.data.split(":")[1]
    context.user_data["bc_type"] = bc_type
    context.user_data["awaiting_broadcast"] = True

    type_labels = {
        "alert": "🚨 ᴀʟᴇʀᴛ",
        "announce": "📣 ᴀɴɴᴏᴜɴᴄᴇ",
        "update": "🔄 ᴜᴘᴅᴀᴛᴇ"
    }
    await query.message.edit_text(
        f"────────────────────────\n"
        f"  {type_labels[bc_type]}\n"
        f"────────────────────────\n"
        f"ᴘʟᴇᴀsᴇ sᴇɴᴅ ʏᴏᴜʀ ᴍᴇssᴀɢᴇ ɴᴏᴡ:",
        parse_mode="Markdown"
    )


async def handle_broadcast_message(update: Update, context: CallbackContext):
    if not context.user_data.get("awaiting_broadcast"):
        return
    if update.message.from_user.id != ADMIN_ID:
        return

    bc_type = context.user_data.get("bc_type", "alert")
    message = update.message.text.strip()
    context.user_data["awaiting_broadcast"] = False

    headers = {
        "alert":    "🚨 *[ ᴀʟᴇʀᴛ ]*",
        "announce": "📣 *[ ᴀɴɴᴏᴜɴᴄᴇᴍᴇɴᴛ ]*",
        "update":   "🔄 *[ ᴜᴘᴅᴀᴛᴇ ]*"
    }
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    broadcast_text = (
        f"────────────────────────\n"
        f"{headers[bc_type]}\n"
        f"────────────────────────\n"
        f"{message}\n"
        f"────────────────────────\n"
        f"🕐 _{timestamp}_"
    )

    sent = 0
    failed = 0
    for uid in list(ACCESS_KEYS.keys()):
        try:
            await context.bot.send_message(chat_id=int(uid), text=broadcast_text, parse_mode="Markdown")
            sent += 1
        except Exception:
            failed += 1

    await update.message.reply_text(
        f"────────────────────────\n"
        f"✅ *ʙʀᴏᴀᴅᴄᴀsᴛ sᴇɴᴛ*\n"
        f"────────────────────────\n"
        f"📤 sᴇɴᴛ: `{sent}`\n"
        f"❌ ғᴀɪʟᴇᴅ: `{failed}`",
        parse_mode="Markdown"
    )


# ============================================================
# POST AD (ALL USERS, 5/DAY LIMIT)
# ============================================================

async def post_ad_prompt(update: Update, context: CallbackContext):
    query = update.callback_query
    user_id = str(query.from_user.id)
    if not has_access(int(user_id)):
        await query.answer("ʏᴏᴜ ᴅᴏ ɴᴏᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss.")
        return

    today = datetime.date.today().isoformat()
    usage = ad_usage.get(user_id, {})
    count_today = usage.get(today, 0)

    if count_today >= AD_MAX_PER_DAY:
        await query.message.edit_text(
            "────────────────────────\n"
            "  📣 *ᴘᴏsᴛ ᴀᴅ*\n"
            "────────────────────────\n"
            "❌ *ʏᴏᴜ ʜᴀᴠᴇ ʀᴇᴀᴄʜᴇᴅ ʏᴏᴜʀ*\n"
            f"*5/ᴅᴀʏ ᴀᴅ ʟɪᴍɪᴛ.*\n"
            "────────────────────────\n"
            "⏳ ᴛʀʏ ᴀɢᴀɪɴ ᴛᴏᴍᴏʀʀᴏᴡ!",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="menu")]])
        )
        return

    remaining = AD_MAX_PER_DAY - count_today
    context.user_data["awaiting_ad"] = True
    await query.message.edit_text(
        f"────────────────────────\n"
        f"  📣 *ᴘᴏsᴛ ᴀᴅ*\n"
        f"────────────────────────\n"
        f"ʏᴏᴜ ʜᴀᴠᴇ `{remaining}` ᴀᴅs ʀᴇᴍᴀɪɴɪɴɢ ᴛᴏᴅᴀʏ.\n\n"
        f"ᴘʟᴇᴀsᴇ sᴇɴᴅ ʏᴏᴜʀ ᴀᴅ ᴍᴇssᴀɢᴇ ɴᴏᴡ:",
        parse_mode="Markdown"
    )


async def handle_post_ad_message(update: Update, context: CallbackContext):
    if not context.user_data.get("awaiting_ad"):
        return

    user_id = str(update.message.from_user.id)
    username = update.message.from_user.username or "Unknown"
    if not has_access(int(user_id)):
        return

    today = datetime.date.today().isoformat()
    usage = ad_usage.get(user_id, {})
    count_today = usage.get(today, 0)

    if count_today >= AD_MAX_PER_DAY:
        await update.message.reply_text("❌ *ʏᴏᴜ ʜᴀᴠᴇ ʀᴇᴀᴄʜᴇᴅ ʏᴏᴜʀ 5/ᴅᴀʏ ʟɪᴍɪᴛ.*", parse_mode="Markdown")
        return

    ad_message = update.message.text.strip()
    context.user_data["awaiting_ad"] = False

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    broadcast_text = (
        f"────────────────────────\n"
        f"📣 *[ ᴀᴅᴠᴇʀᴛɪsᴇᴍᴇɴᴛ ]*\n"
        f"────────────────────────\n"
        f"{ad_message}\n"
        f"────────────────────────\n"
        f"👤 _ᴘᴏsᴛᴇᴅ ʙʏ: @{username}_\n"
        f"🕐 _{timestamp}_"
    )

    sent = 0
    for uid in list(ACCESS_KEYS.keys()):
        try:
            await context.bot.send_message(chat_id=int(uid), text=broadcast_text, parse_mode="Markdown")
            sent += 1
        except Exception:
            pass

    usage[today] = count_today + 1
    ad_usage[user_id] = usage
    save_ad_usage(ad_usage)

    remaining = AD_MAX_PER_DAY - usage[today]
    await update.message.reply_text(
        f"────────────────────────\n"
        f"✅ *ᴀᴅ sᴇɴᴛ!*\n"
        f"────────────────────────\n"
        f"📤 sᴇɴᴛ ᴛᴏ `{sent}` ᴜsᴇʀs\n"
        f"📊 ʀᴇᴍᴀɪɴɪɴɢ ᴀᴅs ᴛᴏᴅᴀʏ: `{remaining}`",
        parse_mode="Markdown"
    )


# ============================================================
# PROOF & FEEDBACK
# ============================================================

async def proof_feedback(update: Update, context: CallbackContext):
    query = update.callback_query
    if not has_access(query.from_user.id):
        await query.answer("ʏᴏᴜ ᴅᴏ ɴᴏᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss.")
        return

    keyboard = [
                [InlineKeyboardButton("[ 📸 ᴘʀᴏᴏғ ]", url=PROOF_FEEDBACK_LINK),
                 InlineKeyboardButton("[ 💬 ғᴇᴇᴅʙᴀᴄᴋ ]", url=FEEDBACK_LINK)],
                [InlineKeyboardButton("[ 📨 sᴇɴᴅ ғᴇᴇᴅʙᴀᴄᴋ ]", callback_data="send_feedback")],
                [InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="menu")]]
    await query.message.edit_text(
        "────────────────────────\n"
        "  ✅ <b>ᴘʀᴏᴏғ &amp; ғᴇᴇᴅʙᴀᴄᴋ</b>\n"
        "────────────────────────\n"
        "ʜᴇʀᴇ ʏᴏᴜ ᴄᴀɴ sᴇᴇ ʀᴇᴀʟ ᴘʀᴏᴏғs\n"
        "ᴀɴᴅ ʜᴏɴᴇsᴛ ғᴇᴇᴅʙᴀᴄᴋ ғʀᴏᴍ ᴏᴜʀ\n"
        "ᴠᴀʟᴜᴇᴅ ᴜsᴇʀs. 🌟\n"
        "────────────────────────\n"
        "👇 <b>ᴄʟɪᴄᴋ ᴛʜᴇ ʙᴜᴛᴛᴏɴ ʙᴇʟᴏᴡ:</b>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# ============================================================
# SEND FEEDBACK FEATURE
# ============================================================

async def send_feedback_prompt(update: Update, context: CallbackContext):
    """Prompt user to send feedback (photo, message, or photo+message)."""
    query = update.callback_query
    if not has_access(query.from_user.id):
        await query.answer("ʏᴏᴜ ᴅᴏ ɴᴏᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss.")
        return

    context.user_data["awaiting_feedback"] = True
    context.user_data["feedback_photo"] = None

    await query.message.edit_text(
        "────────────────────────\n"
        "  📨 <b>sᴇɴᴅ ғᴇᴇᴅʙᴀᴄᴋ</b>\n"
        "────────────────────────\n"
        "ᴘʟᴇᴀsᴇ sᴇɴᴅ ʏᴏᴜʀ ғᴇᴇᴅʙᴀᴄᴋ ɴᴏᴡ.\n\n"
        "ʏᴏᴜ ᴄᴀɴ sᴇɴᴅ:\n"
        "• 📝 <b>ᴛᴇxᴛ ᴏɴʟʏ</b>\n"
        "• 📸 <b>ᴘʜᴏᴛᴏ ᴏɴʟʏ</b>\n"
        "• 📸💬 <b>ᴘʜᴏᴛᴏ + ᴄᴀᴘᴛɪᴏɴ</b>\n\n"
        "────────────────────────\n"
        "⚠️ <i>ʏᴏᴜʀ ғᴇᴇᴅʙᴀᴄᴋ ᴡɪʟʟ ʙᴇ\n"
        "ғᴏʀᴡᴀʀᴅᴇᴅ ᴛᴏ ᴏᴜʀ ᴄʜᴀɴɴᴇʟ.</i>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("[ ❌ ᴄᴀɴᴄᴇʟ ]", callback_data="cancel_feedback")]
        ])
    )


async def cancel_feedback(update: Update, context: CallbackContext):
    """Cancel the feedback process."""
    query = update.callback_query
    context.user_data["awaiting_feedback"] = False
    context.user_data["feedback_photo"] = None
    await query.answer("❌ ғᴇᴇᴅʙᴀᴄᴋ ᴄᴀɴᴄᴇʟʟᴇᴅ.")
    await proof_feedback(update, context)


async def handle_feedback_message(update: Update, context: CallbackContext):
    """Handle text-only feedback from user."""
    if not context.user_data.get("awaiting_feedback"):
        return

    user = update.message.from_user
    user_id = user.id
    username = f"@{user.username}" if user.username else f"ID: {user_id}"

    if not has_access(user_id):
        return

    text = update.message.text.strip()
    context.user_data["awaiting_feedback"] = False

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    feedback_caption = (
        "────────────────────────\n"
        "  💬 <b>ɴᴇᴡ ғᴇᴇᴅʙᴀᴄᴋ</b>\n"
        "────────────────────────\n"
        f"👤 <b>ᴜsᴇʀ:</b> {username}\n"
        f"🆔 <b>ɪᴅ:</b> <code>{user_id}</code>\n"
        f"🕐 <b>ᴛɪᴍᴇ:</b> {timestamp}\n"
        "────────────────────────\n"
        f"📝 <b>ᴍᴇssᴀɢᴇ:</b>\n{text}\n"
        "────────────────────────"
    )

    try:
        # Ensure channel ID is integer
        chat_id = int(FEEDBACK_CHANNEL_ID) if isinstance(FEEDBACK_CHANNEL_ID, str) else FEEDBACK_CHANNEL_ID
        
        await context.bot.send_message(
            chat_id=chat_id,
            text=feedback_caption,
            parse_mode="HTML"
        )
        await update.message.reply_text(
            "────────────────────────\n"
            "  ✅ <b>ғᴇᴇᴅʙᴀᴄᴋ sᴇɴᴛ!</b>\n"
            "────────────────────────\n"
            "ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ʏᴏᴜʀ ғᴇᴇᴅʙᴀᴄᴋ! 🌟\n"
            "ᴡᴇ ᴀᴘᴘʀᴇᴄɪᴀᴛᴇ ʏᴏᴜʀ ᴏᴘɪɴɪᴏɴ.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="menu")]
            ])
        )
    except Exception as e:
        print(f"❌ FEEDBACK ERROR: {e}")
        await update.message.reply_text(
            "❌ <b>ғᴀɪʟᴇᴅ ᴛᴏ sᴇɴᴅ ғᴇᴇᴅʙᴀᴄᴋ.</b>\n\n"
            "⚠️ <b>ᴘᴏssɪʙʟᴇ ɪssᴜᴇs:</b>\n"
            "• ʙᴏᴛ ɪs ɴ'ᴛ ᴀɴ ᴀᴅᴍɪɴ ɪɴ ғᴇᴇᴅʙᴀᴄᴋ ᴄʜᴀɴɴᴇʟ\n"
            "• ɪɴᴠᴀʟɪᴅ ᴄʜᴀɴɴᴇʟ ɪᴅ\n"
            "• ᴄʜᴀɴɴᴇʟ ᴅᴏᴇs ɴ'ᴛ ᴇxɪsᴛ\n\n"
            "📌 <b>ᴄᴏɴᴛᴀᴄᴛ ᴀᴅᴍɪɴ:</b> @Ichigopogi",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="menu")]
            ])
        )


async def handle_feedback_photo(update: Update, context: CallbackContext):
    """Handle photo (with optional caption) feedback from user."""
    if not context.user_data.get("awaiting_feedback"):
        return

    user = update.message.from_user
    user_id = user.id
    username = f"@{user.username}" if user.username else f"ID: {user_id}"

    if not has_access(user_id):
        return

    context.user_data["awaiting_feedback"] = False

    photo = update.message.photo[-1]  # Highest resolution
    caption_from_user = update.message.caption or ""

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    feedback_caption = (
        "────────────────────────\n"
        "  📸 <b>ɴᴇᴡ ғᴇᴇᴅʙᴀᴄᴋ</b>\n"
        "────────────────────────\n"
        f"👤 <b>ᴜsᴇʀ:</b> {username}\n"
        f"🆔 <b>ɪᴅ:</b> <code>{user_id}</code>\n"
        f"🕐 <b>ᴛɪᴍᴇ:</b> {timestamp}\n"
        "────────────────────────"
    )
    if caption_from_user:
        feedback_caption += f"\n💬 <b>ᴄᴀᴘᴛɪᴏɴ:</b>\n{caption_from_user}\n────────────────────────"

    try:
        # Ensure channel ID is integer
        chat_id = int(FEEDBACK_CHANNEL_ID) if isinstance(FEEDBACK_CHANNEL_ID, str) else FEEDBACK_CHANNEL_ID
        
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=photo.file_id,
            caption=feedback_caption,
            parse_mode="HTML"
        )
        await update.message.reply_text(
            "────────────────────────\n"
            "  ✅ <b>ғᴇᴇᴅʙᴀᴄᴋ sᴇɴᴛ!</b>\n"
            "────────────────────────\n"
            "ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ʏᴏᴜʀ ғᴇᴇᴅʙᴀᴄᴋ! 🌟\n"
            "ᴡᴇ ᴀᴘᴘʀᴇᴄɪᴀᴛᴇ ʏᴏᴜʀ ᴏᴘɪɴɪᴏɴ.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="menu")]
            ])
        )
    except Exception as e:
        print(f"❌ PHOTO FEEDBACK ERROR: {e}")
        await update.message.reply_text(
            "❌ <b>ғᴀɪʟᴇᴅ ᴛᴏ sᴇɴᴅ ғᴇᴇᴅʙᴀᴄᴋ.</b>\n\n"
            "⚠️ <b>ᴘᴏssɪʙʟᴇ ɪssᴜᴇs:</b>\n"
            "• ʙᴏᴛ ɪs ɴ'ᴛ ᴀɴ ᴀᴅᴍɪɴ ɪɴ ғᴇᴇᴅʙᴀᴄᴋ ᴄʜᴀɴɴᴇʟ\n"
            "• ɪɴᴠᴀʟɪᴅ ᴄʜᴀɴɴᴇʟ ɪᴅ\n"
            "• ᴄʜᴀɴɴᴇʟ ᴅᴏᴇs ɴ'ᴛ ᴇxɪsᴛ\n\n"
            "📌 <b>ᴄᴏɴᴛᴀᴄᴛ ᴀᴅᴍɪɴ:</b> @Ichigopogi",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="menu")]
            ])
        )


# Exit handler
async def exit_bot(update: Update, context: CallbackContext):
    await update.callback_query.answer("🚪 *You have exited the bot.*")
    await update.callback_query.message.edit_text("👋 *Thank you for using the bot! You can start again anytime.*")


async def tools_menu(update: Update, context: CallbackContext):
    """Display available tools menu."""
    query = update.callback_query
    keyboard = [
        [InlineKeyboardButton("[ 🧹 ᴜʀʟ ᴄʟᴇᴀɴᴇʀ ]", callback_data="url_cleaner")],
        [InlineKeyboardButton("[ 🔙 ʙᴀᴄᴋ ]", callback_data="menu")]
    ]
    await query.message.edit_text(
        "────────────────────────\n"
        "  🔧 <b>ᴛᴏᴏʟs</b>\n"
        "────────────────────────\n"
        "sᴇʟᴇᴄᴛ ᴀ ᴛᴏᴏʟ ᴛᴏ ᴜsᴇ:\n"
        "────────────────────────",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def url_cleaner_start(update: Update, context: CallbackContext):
    """Prompt user to upload a file for URL cleaning."""
    query = update.callback_query
    await query.answer()
    await query.message.reply_text(
        "📂 <b>ᴜʀʟ ᴄʟᴇᴀɴᴇʀ</b>\n\n"
        "sᴇɴᴅ ᴛʜᴇ .ᴛxᴛ ғɪʟᴇ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ᴄʟᴇᴀɴ.\n"
        "ᴀʟʟ ᴜʀʟs ᴡɪʟʟ ʙᴇ ʀᴇᴍᴏᴠᴇᴅ.",
        parse_mode="HTML"
    )
    context.user_data["waiting_for_file"] = "url_cleaner"

async def clean_urls(text):
    """Remove all URLs from text."""
    import re
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    cleaned = re.sub(url_pattern, '', text)
    cleaned = '\n'.join([line.strip() for line in cleaned.split('\n') if line.strip()])
    return cleaned

async def handle_file_upload(update: Update, context: CallbackContext):
    """Handle file uploads — routes to url_cleaner, split_file, merge_files, or analyze_file."""
    mode = context.user_data.get("waiting_for_file")

    if not mode:
        return

    if not update.message.document:
        await update.message.reply_text("❌ Please send a <b>.txt file</b>.", parse_mode="HTML")
        return

    file = update.message.document
    if not file.file_name.endswith(".txt"):
        await update.message.reply_text("❌ Only <b>.txt</b> files are supported.", parse_mode="HTML")
        return

    file_obj = await context.bot.get_file(file.file_id)
    file_data = bytes(await file_obj.download_as_bytearray())

    # ── URL CLEANER ──────────────────────────────────────────
    if mode == "url_cleaner":
        text = file_data.decode("utf-8", errors="ignore")
        cleaned_text = await clean_urls(text)
        cleaned_file = cleaned_text.encode("utf-8")
        await update.message.reply_document(
            document=cleaned_file,
            filename=f"cleaned_{file.file_name}",
            caption="✅ URLs have been removed!"
        )
        context.user_data.pop("waiting_for_file", None)

    # ── SPLIT FILE ───────────────────────────────────────────
    elif mode == "split_file":
        context.user_data["split_file_data"] = file_data
        context.user_data["split_file_name"] = file.file_name
        context.user_data["awaiting_split_lines"] = True
        lines = file_data.decode("utf-8", errors="ignore").splitlines()
        total_lines = len(lines)
        await update.message.reply_text(
            f"✂️ <b>File received!</b>\n\n"
            f"📄 <b>Filename:</b> {file.file_name}\n"
            f"📊 <b>Total lines:</b> {total_lines:,}\n\n"
            f"✏️ Type how many <b>lines per part</b> you want:\n"
            f"<i>Example: 300</i>",
            parse_mode="HTML"
        )

    # ── MERGE FILES ──────────────────────────────────────────
    elif mode == "merge_files":
        if "merge_file_list" not in context.user_data:
            context.user_data["merge_file_list"] = []
        context.user_data["merge_file_list"].append((file.file_name, file_data))
        count = len(context.user_data["merge_file_list"])
        keyboard = [
            [InlineKeyboardButton(f"✅ Done — Merge {count} file(s)", callback_data="merge_now")],
            [InlineKeyboardButton("🔙 Cancel", callback_data="file_tools")]
        ]
        await update.message.reply_text(
            f"📥 <b>File {count} received:</b> {file.file_name}\n\n"
            f"Send more files or press <b>Merge Now</b>.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    # ── DATABASE UPLOADER ─────────────────────────────────────
    elif mode == "db_upload":
        user_id = update.message.from_user.id
        if user_id != ADMIN_ID:
            await update.message.reply_text("❌ Admin only!")
            context.user_data.pop("waiting_for_file", None)
            return

        target_db = match_db_from_filename(file.file_name)
        if not target_db:
            await update.message.reply_text(
                f"❌ <b>Database not recognized!</b>\n\n"
                f"Filename: <code>{file.file_name}</code>\n\n"
                f"Make sure the filename matches a known database.\n"
                f"Example: <code>roblox.txt</code>, <code>netflix.txt</code>, <code>100082.txt</code>",
                parse_mode="HTML"
            )
            context.user_data.pop("waiting_for_file", None)
            return

        # Read new lines from uploaded file
        new_text = file_data.decode("utf-8", errors="ignore")
        new_lines = set(line.strip() for line in new_text.splitlines() if line.strip())

        # Read existing lines from DB
        os.makedirs("database", exist_ok=True)
        existing_lines = set()
        if os.path.exists(target_db):
            with open(target_db, "r", encoding="utf-8") as f:
                existing_lines = set(line.strip() for line in f.readlines() if line.strip())

        # Find truly new lines (no duplicates)
        lines_to_add = new_lines - existing_lines
        duplicate_count = len(new_lines) - len(lines_to_add)

        if lines_to_add:
            with open(target_db, "a", encoding="utf-8") as f:
                for line in lines_to_add:
                    f.write(line + "\n")

        # Count total lines in DB after update
        with open(target_db, "r", encoding="utf-8") as f:
            total_after = sum(1 for l in f if l.strip())

        await update.message.reply_text(
            f"✅ <b>DATABASE UPDATED!</b>\n\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"📁 <b>File uploaded:</b> <code>{file.file_name}</code>\n"
            f"🗄 <b>Added to:</b> <code>{target_db}</code>\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"➕ <b>New lines added:</b> {len(lines_to_add):,}\n"
            f"🔁 <b>Duplicates skipped:</b> {duplicate_count:,}\n"
            f"📊 <b>Total lines in DB:</b> {total_after:,}\n"
            f"━━━━━━━━━━━━━━━━",
            parse_mode="HTML"
        )
        context.user_data.pop("waiting_for_file", None)

    # ── ANALYZE FILE ─────────────────────────────────────────
    elif mode == "analyze_file":
        text = file_data.decode("utf-8", errors="ignore")
        lines = text.splitlines()
        total_lines = len(lines)
        non_empty = sum(1 for l in lines if l.strip())
        empty = total_lines - non_empty
        size_kb = len(file_data) / 1024
        unique_lines = len(set(lines))
        duplicates = total_lines - unique_lines
        await update.message.reply_text(
            f"📊 <b>FILE ANALYSIS</b>\n\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"📄 <b>Filename:</b> {file.file_name}\n"
            f"💾 <b>File size:</b> {size_kb:.2f} KB\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"📝 <b>Total lines:</b> {total_lines:,}\n"
            f"✅ <b>Non-empty lines:</b> {non_empty:,}\n"
            f"⬜ <b>Empty lines:</b> {empty:,}\n"
            f"🔁 <b>Duplicate lines:</b> {duplicates:,}\n"
            f"🆔 <b>Unique lines:</b> {unique_lines:,}\n"
            f"━━━━━━━━━━━━━━━━",
            parse_mode="HTML"
        )
        context.user_data.pop("waiting_for_file", None)

async def main_menu(update: Update, context: CallbackContext):
    user_id = None

    if update.message:
        user_id = str(update.message.from_user.id)
    elif update.callback_query:
        user_id = str(update.callback_query.from_user.id)

    if not user_id or not has_access(user_id):
        if update.message:
            await update.message.reply_text(
                "*ᴀᴄᴄᴇss ᴅᴇɴɪᴇᴅ. ᴘʟᴇᴀsᴇ ᴜsᴇ ᴛʜᴇ ᴄᴏʀʀᴇᴄᴛ ᴋᴇʏ ᴡɪᴛʜ /ᴋᴇʏ <ᴀᴄᴄᴇss_ᴋᴇʏ>.*"
            )
        elif update.callback_query:
            await update.callback_query.answer("ʏᴏᴜ ᴅᴏ ɴᴏᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss")
        return

    keyboard = [
        [
            InlineKeyboardButton("[ ᴅᴀᴛᴀʙᴀsᴇ ]", callback_data="database"),
            InlineKeyboardButton("[ ʜᴇʟᴘ ]", callback_data="help"),
        ],
        [
            InlineKeyboardButton("🔧 [ ғɪʟᴇ ᴛᴏᴏʟs ]", callback_data="file_tools"),
            InlineKeyboardButton("[ 🔧 ᴛᴏᴏʟs ]", callback_data="tools_menu"),
        ],
        [
            InlineKeyboardButton("[ 📣 ᴘᴏsᴛ ᴀᴅ ]", callback_data="post_ad"),
            InlineKeyboardButton("[ ✅ ᴘʀᴏᴏғ & ғᴇᴇᴅʙᴀᴄᴋ ]", callback_data="proof_feedback"),
        ],
        [
            InlineKeyboardButton("[ 📨 sᴇɴᴅ ғᴇᴇᴅʙᴀᴄᴋ ]", callback_data="send_feedback"),
        ],
        [
            InlineKeyboardButton("[ 🛡 ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ ]", callback_data="admin_panel"),
        ],
        [
            InlineKeyboardButton("[ ᴇxɪᴛ ]", callback_data="exit")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.message:
        await update.message.reply_text(
            "────────────────────────\n"
            "  <b>✨ ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ ɪᴄʜɪɢᴏ ᴘʀᴇᴍɪᴜᴍ ɢᴇɴᴇʀᴀᴛᴏʀ ✨</b>\n"
            "────────────────────────\n"
            "📌 <b>ʜᴏᴡ ᴛᴏ ᴜsᴇ:</b>\n"
            "୨୧ ᴜsᴇ /key &lt;ʏᴏᴜʀ_ᴋᴇʏ&gt; ᴛᴏ ɢᴀɪɴ ᴀᴄᴄᴇss\n"
            "୨୧ ᴄᴏɴᴛᴀᴄᴛ ᴀᴅᴍɪɴ ᴛᴏ ᴘᴜʀᴄʜᴀsᴇ ᴀ ᴋᴇʏ\n\n"
            "💰 <b>ᴘʀɪᴄᴇ ʟɪsᴛ:</b>\n"
            "୨୧ 1 ʜᴏᴜʀ — ꜰʀᴇᴇ\n"
            "୨୧ 1 ᴅᴀʏ — ꜰʀᴇᴇ\n"
            "୨୧ 1 ᴡᴇᴇᴋ — ꜰʀᴇᴇ\n"
            "୨୧ 1 ᴍᴏɴᴛʜ — ꜰʀᴇᴇ\n"
            "୨୧ ʟɪꜰᴇᴛɪᴍᴇ — 100\n\n"
            "📦 <b>ᴡʜᴀᴛ ᴡᴇ ᴏꜰꜰᴇʀ:</b>\n"
            "୨୧ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴏᴜɴᴛ ᴅᴀᴛᴀʙᴀsᴇ\n"
            "୨୧ ᴍᴜʟᴛɪᴘʟᴇ ɢᴀᴍᴇs &amp; ᴘʟᴀᴛꜰᴏʀᴍs\n"
            "୨୧ ʀᴇɢᴜʟᴀʀʟʏ ᴜᴘᴅᴀᴛᴇᴅ ᴅᴀᴛᴀ\n\n"
            "👤 <b>ᴄᴏɴᴛᴀᴄᴛ ᴀᴅᴍɪɴ:</b>\n"
            "୨୧ @Ichigopogi\n"
            "୨୧ @Zvroon\n\n"
            "⚠️ <b>ɴᴏᴛᴇ:</b>\n"
            "୨୧ ᴋᴇʏs ᴀʀᴇ ᴏɴᴇ-ᴛɪᴍᴇ ᴜsᴇ ᴏɴʟʏ\n"
            "୨୧ ᴅᴏ ɴᴏᴛ sʜᴀʀᴇ ʏᴏᴜʀ ᴀᴄᴄᴇss\n"
            "────────────────────────\n"
            "<b>ᴋɪɴᴅʟʏ ᴄʜᴏᴏsᴇ ᴀɴ ᴏᴘᴛɪᴏɴ ʙᴇʟᴏᴡ:</b>",
            parse_mode="HTML",
            reply_markup=reply_markup
        )
    elif update.callback_query:
        await update.callback_query.message.edit_text(
            "────────────────────────\n"
            "  <b>✨ ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ ɪᴄʜɪɢᴏ ᴘʀᴇᴍɪᴜᴍ ɢᴇɴᴇʀᴀᴛᴏʀ ✨</b>\n"
            "────────────────────────\n"
            "📌 <b>ʜᴏᴡ ᴛᴏ ᴜsᴇ:</b>\n"
            "୨୧ ᴜsᴇ /key &lt;ʏᴏᴜʀ_ᴋᴇʏ&gt; ᴛᴏ ɢᴀɪɴ ᴀᴄᴄᴇss\n"
            "୨୧ ᴄᴏɴᴛᴀᴄᴛ ᴀᴅᴍɪɴ ᴛᴏ ᴘᴜʀᴄʜᴀsᴇ ᴀ ᴋᴇʏ\n\n"
            "💰 <b>ᴘʀɪᴄᴇ ʟɪsᴛ:</b>\n"
            "୨୧ 1 ʜᴏᴜʀ — ꜰʀᴇᴇ\n"
            "୨୧ 1 ᴅᴀʏ — ꜰʀᴇᴇ\n"
            "୨୧ 1 ᴡᴇᴇᴋ — ꜰʀᴇᴇ\n"
            "୨୧ 1 ᴍᴏɴᴛʜ — ꜰʀᴇᴇ\n"
            "୨୧ ʟɪꜰᴇᴛɪᴍᴇ — 100\n\n"
            "📦 <b>ᴡʜᴀᴛ ᴡᴇ ᴏꜰꜰᴇʀ:</b>\n"
            "୨୧ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴏᴜɴᴛ ᴅᴀᴛᴀʙᴀsᴇ\n"
            "୨୧ ᴍᴜʟᴛɪᴘʟᴇ ɢᴀᴍᴇs &amp; ᴘʟᴀᴛꜰᴏʀᴍs\n"
            "୨୧ ʀᴇɢᴜʟᴀʀʟʏ ᴜᴘᴅᴀᴛᴇᴅ ᴅᴀᴛᴀ\n\n"
            "👤 <b>ᴄᴏɴᴛᴀᴄᴛ ᴀᴅᴍɪɴ:</b>\n"
            "୨୧ @Ichigopogi\n"
            "୨୧ @Zvroon\n\n"
            "⚠️ <b>ɴᴏᴛᴇ:</b>\n"
            "୨୧ ᴋᴇʏs ᴀʀᴇ ᴏɴᴇ-ᴛɪᴍᴇ ᴜsᴇ ᴏɴʟʏ\n"
            "୨୧ ᴅᴏ ɴᴏᴛ sʜᴀʀᴇ ʏᴏᴜʀ ᴀᴄᴄᴇss\n"
            "────────────────────────\n"
            "<b>ᴋɪɴᴅʟʏ ᴄʜᴏᴏsᴇ ᴀɴ ᴏᴘᴛɪᴏɴ ʙᴇʟᴏᴡ:</b>",
            parse_mode="HTML",
            reply_markup=reply_markup
        )


ITEMS_PER_PAGE = 9  

async def database_menu(update, context: CallbackContext, page=0):
    user_id = update.callback_query.from_user.id
    if not has_access(user_id):
        await update.callback_query.answer("ʏᴏᴜ ᴅᴏ ɴᴏᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss.")
        return

    game_list = list(DATABASE_FILES.keys())
    total_pages = (len(game_list) // ITEMS_PER_PAGE) + (1 if len(game_list) % ITEMS_PER_PAGE > 0 else 0)

    start = page * ITEMS_PER_PAGE
    end = start + ITEMS_PER_PAGE
    button_list = [InlineKeyboardButton(game, callback_data=f"game:{game}") for game in game_list[start:end]]

    keyboard = [button_list[i:i + 3] for i in range(0, len(button_list), 3)]
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton("[ ʙᴀᴄᴋ ]", callback_data=f"page:{page - 1}"))
    if page < total_pages - 1:
        nav_buttons.append(InlineKeyboardButton("[ ɴᴇxᴛ ]", callback_data=f"page:{page + 1}"))

    if nav_buttons:
        keyboard.append(nav_buttons)

    # Append exit button as a separate row to appear below back/next buttons
    keyboard.append([InlineKeyboardButton("[ ᴇxɪᴛ ]", callback_data="exit_database")])

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.callback_query.message.edit_text(
        f"*ᴋɪɴᴅʟʏ ᴄʜᴏᴏsᴇ ᴀ ᴅᴀᴛᴀʙᴀsᴇ ᴛᴏ ᴘʀᴏᴄᴇᴇᴅ.* ( ᴘᴀɢᴇ: {page + 1} )",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )


async def logs_menu(update: Update, context: CallbackContext):
    user_id = update.callback_query.from_user.id
    if not has_access(user_id):
        await update.callback_query.answer("ʏᴏᴜ ᴅᴏ ɴᴏᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss.")
        return

    log_text = "\n".join([f"👤 {user}: {count} generated" for user, count in logs.items()])
    log_message = f"📜 **Generation Logs**\n{log_text if log_text else 'Wala pang kupal na nag-generate!'}"

    await update.callback_query.message.edit_text(log_message, parse_mode="Markdown")


def check_generation_cooldown(user_id):
    """
    Check if user is in cooldown period. Returns (is_in_cooldown, remaining_seconds)
    """
    if user_id not in user_generation_cooldown:
        return False, 0
    
    last_generation = user_generation_cooldown[user_id]
    elapsed = datetime.datetime.now() - last_generation
    
    if elapsed.total_seconds() < GENERATION_COOLDOWN:
        remaining = GENERATION_COOLDOWN - int(elapsed.total_seconds())
        return True, remaining
    
    return False, 0

def set_generation_cooldown(user_id):
    """Set the generation cooldown timestamp for a user"""
    user_generation_cooldown[user_id] = datetime.datetime.now()

def remove_used_lines_from_database(file_name, used_lines):
    """Remove used lines from the database file to prevent duplicates."""
    try:
        with open(file_name, "r", encoding="utf-8") as f:
            remaining_lines = f.readlines()
        
        # Filter out the used lines
        used_set = set(used_lines)
        new_lines = [line for line in remaining_lines if line not in used_set]
        
        # Write back the remaining lines
        with open(file_name, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
        
        return len(used_lines)  # Return count of removed lines
    except Exception as e:
        print(f"Error removing lines: {e}")
        return 0


async def generate_file(update: Update, context: CallbackContext):
    query = update.callback_query
    user_id = query.from_user.id
    if not has_access(user_id):
        await query.answer("ʏᴏᴜ ᴅᴏ ɴᴏᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss.")
        return

    # Check if user is banned
    if is_user_banned(user_id):
        await query.answer("❌ You have been banned from using this bot.", show_alert=True)
        return

    # Check maintenance mode
    is_maintenance, msg = get_maintenance_status()
    if is_maintenance:
        maintenance_msg = msg or "🔧 Bot is under maintenance. Please try again later!"
        await query.answer(maintenance_msg, show_alert=True)
        return

    # Check cooldown
    in_cooldown, remaining = check_generation_cooldown(user_id)
    if in_cooldown:
        await query.answer(f"⏳ *ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ {remaining} sᴇᴄᴏɴᴅs ʙᴇғᴏʀᴇ ɢᴇɴᴇʀᴀᴛɪɴɢ ᴀɢᴀɪɴ!*", show_alert=True)
        return

    _, game = query.data.split(":")
    file_name = DATABASE_FILES.get(game)
    
    if not file_name or not os.path.exists(file_name):
        await query.message.edit_text("*ɴᴏ ᴅᴀᴛᴀ ғᴏᴜɴᴅ ɪɴ ᴛʜᴇ ᴅᴀᴛᴀʙᴀsᴇ.*")
        return

    await query.message.edit_text("*ᴘʀᴏᴄᴇssɪɴɢ...*")
    await asyncio.sleep(2)

    with open(file_name, "r", encoding="utf-8") as f:
        lines = f.readlines()
    if not lines:
        await query.message.edit_text("*ɴᴏ ᴅᴀᴛᴀ ғᴏᴜɴᴅ ɪɴ ᴛʜᴇ ᴅᴀᴛᴀʙᴀsᴇ.*")
        return

    lines_limit = LINES_TO_SEND_ROBLOX if game == "[ ʀᴏʙʟᴏx ]" else LINES_TO_SEND
    selected_lines = random.sample(lines, min(lines_limit, len(lines)))
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = f"**Generated by KEN Premium Bot**\n📅 **Date & Time:** {timestamp}\n🎮 **Game:** {game}\n\n🔹 *Data Below:*\n"

    result_file = f"{game}_hits.txt"
    with open(result_file, "w", encoding="utf-8") as f:
        f.write(header)
        f.writelines(selected_lines)

    logs[str(user_id)] = logs.get(str(user_id), 0) + 1
    save_logs(logs)

    # Auto-remove used lines from database
    removed_count = remove_used_lines_from_database(file_name, selected_lines)

    # Set cooldown for this user
    set_generation_cooldown(user_id)

    with open(result_file, "rb") as f:
        await query.message.reply_document(document=InputFile(f), caption=f"🌟 **{game} Data Generated!** 📁\n🔹 *File includes source & timestamp.*\n✅ *Removed {removed_count} lines from database.*\n⏳ *Wait 5 seconds before generating again!*\n\n🚀 *Gusto mo pa? Gamitin mo `/start`!*", parse_mode="Markdown")

async def send_checker(update: Update, context: CallbackContext):
    try:
        os.remove(filename)
    except Exception:
        pass
    query = update.callback_query
    user_id = query.from_user.id
    if not has_access(user_id):
        await query.answer("ʏᴏᴜ ᴅᴏ ɴᴏᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss.")
        return

    checker_files = {
        "codm_checker": "codm_checker.py",
        "roblox_checker": "roblox_checker.py",
        "ml_checker": "ml_checker.py",
        "codashop_checker": "codashop_checker.py"  # <-- New Codashop Checker
    }

    selected_checker = query.data
    file_name = checker_files.get(selected_checker)

    if not file_name or not os.path.exists(file_name):
        await query.message.edit_text("❌ *Wala pang laman itong checker file!*")
        return

    await query.message.edit_text("⚙️ *Uploading...* ⏳")
    await asyncio.sleep(2)

    with open(file_name, "rb") as f:
        await query.message.reply_document(document=InputFile(f), caption=f"✅ *Here's the `{file_name}` file!*", parse_mode="Markdown")

async def merge_now_execute(update: Update, context: CallbackContext):
    """Merge all collected files into one"""
    query = update.callback_query
    file_list = context.user_data.get("merge_file_list", [])

    if not file_list:
        await query.message.edit_text(
            "❌ <b>No files to merge!</b>\nPlease send at least 2 .txt files first.",
            parse_mode="HTML"
        )
        return

    if len(file_list) < 2:
        await query.answer("⚠️ Send at least 2 files to merge!", show_alert=True)
        return

    await query.message.edit_text("⏳ <b>Merging files...</b>", parse_mode="HTML")

    merged_content = ""
    total_lines = 0
    for fname, fdata in file_list:
        text = fdata.decode("utf-8", errors="ignore")
        merged_content += text
        if not merged_content.endswith("\n"):
            merged_content += "\n"
        total_lines += len(text.splitlines())

    merged_bytes = merged_content.encode("utf-8")
    await query.message.reply_document(
        document=merged_bytes,
        filename="merged_output.txt",
        caption=(
            f"✅ <b>Merge complete!</b>\n"
            f"📦 {len(file_list)} files merged\n"
            f"📄 {total_lines:,} total lines"
        ),
        parse_mode="HTML"
    )
    context.user_data.pop("merge_file_list", None)
    context.user_data.pop("waiting_for_file", None)

# ========== FILE TOOLS HANDLERS ==========

async def split_file_prompt(update: Update, context: CallbackContext):
    """Ask user to upload a file to split"""
    query = update.callback_query
    context.user_data["waiting_for_file"] = "split_file"
    keyboard = [
        [InlineKeyboardButton("🔙 Back", callback_data="file_tools")]
    ]
    await query.message.edit_text(
        "✂️ <b>TXT SPLITTER</b>\n\n"
        "📤 Send your <b>.txt file</b> now.\n"
        "Then choose how many lines per part.",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def merge_files_prompt(update: Update, context: CallbackContext):
    """Ask user to upload files to merge"""
    query = update.callback_query
    context.user_data["waiting_for_file"] = "merge_files"
    context.user_data["merge_file_list"] = []
    keyboard = [
        [InlineKeyboardButton("✅ Done — Merge Now", callback_data="merge_now")],
        [InlineKeyboardButton("🔙 Back", callback_data="file_tools")]
    ]
    await query.message.edit_text(
        "🔗 <b>TXT MERGER</b>\n\n"
        "📤 Send your <b>.txt files one by one</b>.\n"
        "When done, press <b>Merge Now</b>.",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def analyze_file_prompt(update: Update, context: CallbackContext):
    """Ask user to upload a file to analyze"""
    query = update.callback_query
    context.user_data["waiting_for_file"] = "analyze_file"
    keyboard = [
        [InlineKeyboardButton("🔙 Back", callback_data="file_tools")]
    ]
    await query.message.edit_text(
        "📊 <b>FILE ANALYZER</b>\n\n"
        "📤 Send your <b>.txt file</b> now.",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def split_file_execute(update: Update, context: CallbackContext):
    """Execute the split after user picks lines per part"""
    query = update.callback_query
    lines_per_part = int(query.data.split(":")[1])
    file_data = context.user_data.get("split_file_data")
    file_name = context.user_data.get("split_file_name", "file.txt")

    if not file_data:
        await query.message.edit_text("❌ File data lost. Please try again.", parse_mode="HTML")
        return

    await query.message.edit_text("⏳ <b>Splitting file...</b>", parse_mode="HTML")

    lines = file_data.decode("utf-8", errors="ignore").splitlines(keepends=True)
    chunks = [lines[i:i + lines_per_part] for i in range(0, len(lines), lines_per_part)]

    base_name = file_name.replace(".txt", "")
    sent = 0
    for i, chunk in enumerate(chunks):
        part_bytes = "".join(chunk).encode("utf-8")
        part_name = f"{base_name}_part{i+1}.txt"
        await query.message.reply_document(
            document=part_bytes,
            filename=part_name,
            caption=f"✂️ Part {i+1}/{len(chunks)} — {len(chunk)} lines"
        )
        sent += 1

    await query.message.reply_text(
        f"✅ <b>Split complete!</b>\n"
        f"📦 {sent} file(s) sent.\n"
        f"📄 {lines_per_part} lines per part.",
        parse_mode="HTML"
    )
    context.user_data.pop("split_file_data", None)
    context.user_data.pop("split_file_name", None)

# ========== PREMIUM FEATURES MENU FUNCTIONS ==========

async def file_tools_menu(update: Update, context: CallbackContext):
    """Show TXT Splitter & Merger menu"""
    query = update.callback_query
    user_id = query.from_user.id
    
    if is_user_banned(user_id):
        await query.answer("❌ You have been banned from using this bot.")
        return
    
    tools_text = """
🔧 **FILE TOOLS**

━━━━━━━━━━━━━━━━
📁 **AVAILABLE TOOLS**
━━━━━━━━━━━━━━━━

✂️ **TXT SPLITTER**
Split large files into smaller chunks
Lines per file: 500, 1000, or custom

🔗 **TXT MERGER**
Combine multiple TXT files into one
Perfect for batch processing

📊 **FILE ANALYZER**
Check file size and line count
Get file statistics

━━━━━━━━━━━━━━━━
📤 **UPLOAD FILES**
━━━━━━━━━━━━━━━━
Send a .txt file and choose an action!
"""
    
    keyboard = [
        [InlineKeyboardButton("✂️ Split File", callback_data="split_file")],
        [InlineKeyboardButton("🔗 Merge Files", callback_data="merge_files")],
        [InlineKeyboardButton("📊 Analyze File", callback_data="analyze_file")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(tools_text, parse_mode="Markdown", reply_markup=reply_markup)

async def admin_maintenance_menu(update: Update, context: CallbackContext):
    """Admin maintenance mode menu"""
    query = update.callback_query
    user_id = query.from_user.id
    
    if user_id != ADMIN_ID:
        await query.answer("❌ Admin only!")
        return
    
    is_maintenance, msg = get_maintenance_status()
    status = "🔴 **ENABLED**" if is_maintenance else "🟢 **DISABLED**"
    
    maintenance_text = f"""
🔧 **MAINTENANCE MODE**

Current Status: {status}

━━━━━━━━━━━━━━━━
⚙️ **CONTROLS**
━━━━━━━━━━━━━━━━

Message: {msg or 'No message set'}
"""
    
    keyboard = [
        [InlineKeyboardButton("🟢 Enable", callback_data="maintenance_enable")],
        [InlineKeyboardButton("🔴 Disable", callback_data="maintenance_disable")],
        [InlineKeyboardButton("✏️ Set Message", callback_data="maintenance_msg")],
        [InlineKeyboardButton("🚫 Ban User", callback_data="admin_ban_user")],
        [InlineKeyboardButton("✅ Unban User", callback_data="admin_unban_user")],
        [InlineKeyboardButton("👥 View Banned", callback_data="view_banned")],
        [InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(maintenance_text, parse_mode="Markdown", reply_markup=reply_markup)

async def admin_ban_user_prompt(update: Update, context: CallbackContext):
    """Prompt admin to ban a user"""
    query = update.callback_query
    user_id = query.from_user.id
    
    if user_id != ADMIN_ID:
        await query.answer("❌ Admin only!")
        return
    
    context.user_data["awaiting_ban_user"] = True
    await query.message.edit_text("*Enter the User ID to ban:*\n\n(Send their ID number)", parse_mode="Markdown")

async def handle_ban_user_message(update: Update, context: CallbackContext):
    """Handle ban user input"""
    if update.message.from_user.id != ADMIN_ID:
        return
    
    try:
        ban_id = int(update.message.text.strip())
        ban_user(ban_id, "Banned by admin")
        await update.message.reply_text(f"✅ *User {ban_id} has been banned!*", parse_mode="Markdown")
    except:
        await update.message.reply_text("❌ *Invalid User ID!*", parse_mode="Markdown")
    
    context.user_data["awaiting_ban_user"] = False

async def admin_unban_user_prompt(update: Update, context: CallbackContext):
    """Prompt admin to unban a user"""
    query = update.callback_query
    user_id = query.from_user.id
    
    if user_id != ADMIN_ID:
        await query.answer("❌ Admin only!")
        return
    
    context.user_data["awaiting_unban_user"] = True
    await query.message.edit_text("*Enter the User ID to unban:*\n\n(Send their ID number)", parse_mode="Markdown")

async def handle_unban_user_message(update: Update, context: CallbackContext):
    """Handle unban user input"""
    if update.message.from_user.id != ADMIN_ID:
        return
    
    try:
        unban_id = int(update.message.text.strip())
        if unban_user(unban_id):
            await update.message.reply_text(f"✅ *User {unban_id} has been unbanned!*", parse_mode="Markdown")
        else:
            await update.message.reply_text(f"❌ *User {unban_id} was not banned!*", parse_mode="Markdown")
    except:
        await update.message.reply_text("❌ *Invalid User ID!*", parse_mode="Markdown")
    
    context.user_data["awaiting_unban_user"] = False

# ========== DATABASE UPLOADER FEATURE ==========

# Map filename keywords to their database file paths
DB_FILENAME_MAP = {
    "mlbb": "database/mlbbmain.txt",
    "mlbbmain": "database/mlbbmain.txt",
    "codm": "database/maingarena.txt",
    "maingarena": "database/maingarena.txt",
    "garena": "database/maingarena.txt",
    "authgop": "database/authgop.txt",
    "100082": "database/100082.txt",
    "upass": "database/upass.txt",
    "codashop": "database/codashop.txt",
    "google": "database/google.txt",
    "gmail": "database/google.txt",
    "netflix": "database/netflix.txt",
    "8ball": "database/8ballpall.txt",
    "8ballpall": "database/8ballpall.txt",
    "supercell": "database/supercell.txt",
    "clashofclans": "database/supercell.txt",
    "coc": "database/supercell.txt",
    "hotmail": "database/hotmail.txt",
    "facebook": "database/facebook.txt",
    "bilibili": "database/bilibili.txt",
    "tiktok": "database/tiktok.txt",
    "discord": "database/discord.txt",
    "twitter": "database/twitter.txt",
    "instagram": "database/instagram.txt",
    "roblox": "database/roblox.txt",
}

def match_db_from_filename(filename: str):
    """Match an uploaded filename to its target database file."""
    name = filename.lower().replace(".txt", "").replace(" ", "").replace("-", "").replace("_", "")
    for key, path in DB_FILENAME_MAP.items():
        if key in name:
            return path
    return None

async def admin_db_upload_prompt(update: Update, context: CallbackContext):
    """Prompt admin to upload a .txt file to add to a database."""
    query = update.callback_query
    user_id = query.from_user.id

    if user_id != ADMIN_ID:
        await query.answer("❌ ᴀᴅᴍɪɴ ᴏɴʟʏ!")
        return

    context.user_data["waiting_for_file"] = "db_upload"

    keyboard = [[InlineKeyboardButton("🔙 Cancel", callback_data="admin_panel")]]
    await query.message.edit_text(
        "📂 <b>DATABASE UPLOADER</b>\n\n"
        "━━━━━━━━━━━━━━━━\n"
        "📤 <b>Upload a .txt file</b> and its contents will be <b>added</b> to the matching database.\n\n"
        "📌 <b>Filename examples:</b>\n"
        "• <code>roblox.txt</code> → roblox database\n"
        "• <code>100082.txt</code> → 100082 database\n"
        "• <code>netflix.txt</code> → netflix database\n"
        "• <code>codm.txt</code> → CODM database\n"
        "• <code>facebook.txt</code> → facebook database\n\n"
        "⚠️ <b>Duplicate lines will be automatically removed!</b>\n"
        "━━━━━━━━━━━━━━━━\n"
        "📥 <b>Send your .txt file now:</b>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def view_banned_users(update: Update, context: CallbackContext):
    """Show list of banned users"""
    query = update.callback_query
    user_id = query.from_user.id
    
    if user_id != ADMIN_ID:
        await query.answer("❌ Admin only!")
        return
    
    banned = load_json_file(BANNED_USERS_FILE, {})
    
    if not banned:
        banned_text = "✅ *No banned users!*"
    else:
        banned_text = "🚫 **BANNED USERS**\n\n"
        for uid, info in banned.items():
            banned_text += f"👤 ID: `{uid}`\n"
            banned_text += f"📅 Banned: {info.get('banned_at', 'Unknown')[:10]}\n"
            banned_text += f"📝 Reason: {info.get('reason', 'No reason')}\n\n"
    
    keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="admin_maintenance")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(banned_text, parse_mode="Markdown", reply_markup=reply_markup)

async def callback_handler(update: Update, context: CallbackContext):
    try:
        os.remove(filename)
    except Exception:
        pass
    query = update.callback_query
    user_id = query.from_user.id

    await query.answer()

    # Admin panel routes (has its own auth check inside)
    if query.data == "admin_panel":
        await admin_panel(update, context)
        return
    elif query.data == "admin_genkey":
        await genkey(update, context)
        return
    elif query.data == "admin_deletekey":
        await admin_deletekey_prompt(update, context)
        return
    elif query.data == "admin_users":
        await admin_users(update, context)
        return
    elif query.data == "admin_broadcast":
        await admin_broadcast_menu(update, context)
        return
    elif query.data == "admin_db_upload":
        await admin_db_upload_prompt(update, context)
        return
    elif query.data.startswith("bc_type:"):
        await admin_broadcast_type(update, context)
        return

    # General access check for non-admin routes
    if not has_access(user_id):
        await query.answer("ʏᴏᴜ ᴅᴏ ɴᴏᴛ ʜᴀᴠᴇ ᴀᴄᴄᴇss.")
        return

    # Premium Features Routes
    if query.data == "file_tools":
        await file_tools_menu(update, context)
        return
    elif query.data == "split_file":
        await split_file_prompt(update, context)
        return
    elif query.data == "merge_files":
        await merge_files_prompt(update, context)
        return
    elif query.data == "analyze_file":
        await analyze_file_prompt(update, context)
        return
    elif query.data.startswith("split_lines:"):
        await split_file_execute(update, context)
        return
    elif query.data == "merge_now":
        await merge_now_execute(update, context)
        return
    elif query.data == "admin_maintenance":
        await admin_maintenance_menu(update, context)
        return
    elif query.data == "admin_ban_user":
        await admin_ban_user_prompt(update, context)
        return
    elif query.data == "admin_unban_user":
        await admin_unban_user_prompt(update, context)
        return
    elif query.data == "view_banned":
        await view_banned_users(update, context)
        return
    
    if query.data == "menu":
        await main_menu(update, context)
    elif query.data == "database":
        await database_menu(update, context)
    elif query.data == "help":
        await help_menu(update, context)
    elif query.data == "exit":
        await exit_bot(update, context)
    elif query.data == "exit_database":
        await main_menu(update, context)
    elif query.data.startswith("game:"):
        await generate_file(update, context)
    elif query.data.startswith("page:"):
        page = int(query.data.split(":")[1])
        await database_menu(update, context, page)
    elif query.data == "back_to_menu":
        await main_menu(update, context)
    elif query.data.startswith("duration:"):
        await duration_selection(update, context)
    elif query.data == "post_ad":
        await post_ad_prompt(update, context)
    elif query.data == "proof_feedback":
        await proof_feedback(update, context)
    elif query.data == "send_feedback":
        await send_feedback_prompt(update, context)
    elif query.data == "cancel_feedback":
        await cancel_feedback(update, context)
    elif query.data == "tools_menu":
        await tools_menu(update, context)
    elif query.data == "url_cleaner":
        await url_cleaner_start(update, context)

async def handle_all_messages(update: Update, context: CallbackContext):
    """Route all incoming text messages to the right handler."""
    if context.user_data.get("awaiting_key_amount"):
        user_id = update.message.from_user.id
        if user_id != ADMIN_ID:
            return
        text = update.message.text.strip()
        if not text.isdigit() or int(text) < 1 or int(text) > 50:
            await update.message.reply_text(
                "❌ *ɪɴᴠᴀʟɪᴅ ᴀᴍᴏᴜɴᴛ.*\nᴇɴᴛᴇʀ ᴀ ɴᴜᴍʙᴇʀ ʙᴇᴛᴡᴇᴇɴ `1` ᴀɴᴅ `50`.",
                parse_mode="Markdown"
            )
            return
        context.user_data["key_amount"] = int(text)
        context.user_data["awaiting_key_amount"] = False
        await genkey_show_duration(update, context)
    elif context.user_data.get("awaiting_delete_key"):
        await handle_delete_key_message(update, context)
    elif context.user_data.get("awaiting_broadcast"):
        await handle_broadcast_message(update, context)
    elif context.user_data.get("awaiting_ad"):
        await handle_post_ad_message(update, context)
    elif context.user_data.get("awaiting_custom_duration"):
        await handle_custom_duration_message(update, context)
    elif context.user_data.get("awaiting_feedback"):
        await handle_feedback_message(update, context)
    elif context.user_data.get("awaiting_split_lines"):
        await handle_split_lines_input(update, context)

async def handle_split_lines_input(update: Update, context: CallbackContext):
    """Handle the custom lines-per-part input for split file"""
    text = update.message.text.strip()

    if not text.isdigit() or int(text) < 1:
        await update.message.reply_text(
            "❌ <b>Invalid input!</b>\nPlease enter a valid number (e.g. 300).",
            parse_mode="HTML"
        )
        return

    lines_per_part = int(text)
    file_data = context.user_data.get("split_file_data")
    file_name = context.user_data.get("split_file_name", "file.txt")

    if not file_data:
        await update.message.reply_text("❌ File data lost. Please upload the file again.")
        context.user_data.pop("awaiting_split_lines", None)
        return

    context.user_data["awaiting_split_lines"] = False

    await update.message.reply_text("⏳ <b>Splitting file...</b>", parse_mode="HTML")

    lines = file_data.decode("utf-8", errors="ignore").splitlines(keepends=True)
    chunks = [lines[i:i + lines_per_part] for i in range(0, len(lines), lines_per_part)]
    base_name = file_name.replace(".txt", "")

    for i, chunk in enumerate(chunks):
        part_bytes = "".join(chunk).encode("utf-8")
        part_name = f"{base_name}_part{i+1}.txt"
        await update.message.reply_document(
            document=part_bytes,
            filename=part_name,
            caption=f"✂️ Part {i+1}/{len(chunks)} — {len(chunk):,} lines"
        )

    await update.message.reply_text(
        f"✅ <b>Split complete!</b>\n"
        f"📦 {len(chunks)} part(s) sent.\n"
        f"📄 {lines_per_part:,} lines per part.",
        parse_mode="HTML"
    )

    context.user_data.pop("split_file_data", None)
    context.user_data.pop("split_file_name", None)
    context.user_data.pop("waiting_for_file", None)

# === MAIN FUNCTION ===
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("genkey", genkey))
    app.add_handler(CommandHandler("start", main_menu))
    app.add_handler(CommandHandler("key", enter_key))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(CallbackQueryHandler(database_menu, pattern="^logs$"))
    app.add_handler(CallbackQueryHandler(help_menu, pattern="^help$"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_all_messages))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file_upload))
    app.add_handler(MessageHandler(filters.PHOTO, handle_feedback_photo))

    # Clean up expired keys on startup
    cleanup_expired_keys_sync()

    app.run_polling()

if __name__ == "__main__":
    main()


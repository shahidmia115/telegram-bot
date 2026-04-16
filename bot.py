from telegram import Update, ChatPermissions
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8763713025:AAHWUtW6W44d1a3ZCnCm2ZsoNR5LaXCV548"
ADMIN_IDS = [6888636014]

users_links = {}
checked_users = set()
tracking_active = False

# ---------------- START ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global users_links, checked_users, tracking_active

    if update.effective_user.id not in ADMIN_IDS:
        return

    users_links = {}
    checked_users = set()
    tracking_active = False

    chat_id = update.effective_chat.id

    await context.bot.set_chat_permissions(chat_id, ChatPermissions(can_send_messages=True))

    await context.bot.send_message(chat_id, "🚀 New Season Start")
    msg = await context.bot.send_message(chat_id, "EVERYONE DROP YOUR LINK...")
    await context.bot.pin_chat_message(chat_id, msg.message_id)

# ---------------- PIN ----------------
async def p(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return

    msg = await context.bot.send_message(update.effective_chat.id, "EVERYONE DROP YOUR LINK...")
    await context.bot.pin_chat_message(update.effective_chat.id, msg.message_id)

# ---------------- LOCK ----------------
async def close(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return

    await context.bot.set_chat_permissions(update.effective_chat.id, ChatPermissions(can_send_messages=False))
    await update.message.reply_text("Group Locked ⛔")

async def reopen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return

    await context.bot.set_chat_permissions(update.effective_chat.id, ChatPermissions(can_send_messages=True))
    await update.message.reply_text("Group Opened ✅")

# ---------------- COUNT ----------------
async def count(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Total Users: {len(users_links)}")

# ---------------- LIST ----------------
async def list_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = ""
    i = 1
    for u in users_links.values():
        msg += f"{i}. @{u['name']} → {u['link']}\n"
        i += 1

    await update.message.reply_text(msg if msg else "No data")

# ---------------- CHECK ----------------
async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global tracking_active, checked_users

    if update.effective_user.id not in ADMIN_IDS:
        return

    tracking_active = True
    checked_users = set(users_links.keys())

    await update.message.reply_text("Tracking Started ✅")

# ---------------- HANDLE TEXT (MAIN SYSTEM) ----------------
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global users_links, checked_users, tracking_active

    raw_text = update.message.text
    text = raw_text.lower().strip().replace("/", "")

    user = update.effective_user
    user_id = user.id

    # -------- SAVE LINK --------
    if "twitter.com" in text or "x.com" in text:
        users_links[user_id] = {
            "name": user.username or user.first_name,
            "link": raw_text
        }
        return

    # -------- DONE SYSTEM --------
    if not tracking_active:
        return

    if text in ["done", "d", "add", "approve"]:
        if user_id not in users_links:
            return

        if user_id in checked_users:
            checked_users.remove(user_id)
            await update.message.reply_text("Approved ✅")

# ---------------- SR ----------------
async def sr(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return

    if not update.message.reply_to_message:
        return

    checked_users.add(update.message.reply_to_message.from_user.id)
    await update.message.reply_text("Re-added ❗")

# ---------------- ADD (reply) ----------------
async def add_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return

    if not update.message.reply_to_message:
        return

    uid = update.message.reply_to_message.from_user.id

    if uid in checked_users:
        checked_users.remove(uid)

    await update.message.reply_text("Approved manually ✅")

# ---------------- UNSAFE ----------------
async def unsafe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global users_links

    if not tracking_active:
        return

    msg = "Remaining Users:\n"
    i = 1
    new_list = {}

    for uid in checked_users:
        name = users_links.get(uid, {}).get("name", "Unknown")
        msg += f"{i}. @{name}\n"
        new_list[uid] = users_links.get(uid)
        i += 1

    users_links = new_list

    await update.message.reply_text(msg if checked_users else "All done ✅")

# ---------------- MUTE ----------------
async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not update.message.reply_to_message:
        return

    await context.bot.restrict_chat_member(
        update.effective_chat.id,
        update.message.reply_to_message.from_user.id,
        ChatPermissions(can_send_messages=False)
    )
    await update.message.reply_text("Muted ✅")

# ---------------- UNMUTE ----------------
async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not update.message.reply_to_message:
        return

    await context.bot.restrict_chat_member(
        update.effective_chat.id,
        update.message.reply_to_message.from_user.id,
        ChatPermissions(can_send_messages=True)
    )
    await update.message.reply_text("Unmuted ✅")

# ---------------- DELETE ----------------
async def delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return

    chat_id = update.effective_chat.id
    current_id = update.message.message_id

    for i in range(1, 300):
        try:
            await context.bot.delete_message(chat_id, current_id - i)
        except:
            pass

    await update.message.reply_text("Messages cleaned ✅")

# ---------------- END ----------------
async def end(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global users_links, checked_users, tracking_active

    if update.effective_user.id not in ADMIN_IDS:
        return

    users_links = {}
    checked_users = set()
    tracking_active = False

    await context.bot.set_chat_permissions(update.effective_chat.id, ChatPermissions(can_send_messages=False))
    await update.message.reply_text("Season End ⛔ Data Cleared")

# ---------------- APP ----------------
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("p", p))
app.add_handler(CommandHandler("close", close))
app.add_handler(CommandHandler("reopen", reopen))
app.add_handler(CommandHandler("count", count))
app.add_handler(CommandHandler("list", list_users))
app.add_handler(CommandHandler("check", check))
app.add_handler(CommandHandler("unsafe", unsafe))
app.add_handler(CommandHandler("sr", sr))
app.add_handler(CommandHandler("add", add_reply))
app.add_handler(CommandHandler("mute", mute))
app.add_handler(CommandHandler("unmute", unmute))
app.add_handler(CommandHandler("delete", delete))
app.add_handler(CommandHandler("end", end))

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

app.run_polling()
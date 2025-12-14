import json
import random

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

message_count = 0
SPAWN_AFTER = 10

def is_group(update):
    return update.message.chat.type in ["group", "supergroup"]


import os
BOT_TOKEN = os.environ.get("BOT_TOKEN")

with open("characters.json", "r", encoding="utf-8") as f:
    characters = json.load(f)

current_character = None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to OtakuGrabBot!\n\n"
        "/spawn - spawn character\n"
        "/grab - grab character"
    )

async def spawn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_group(update):
        await update.message.reply_text("❌ Ye command sirf group me kaam karti hai.")
        return

    global current_character
    current_character = random.choice(characters)
    await update.message.reply_photo(
        photo=current_character["image"],
        caption=f"✨ {current_character['name']} appeared!\nType /grab fast!"
    )
async def auto_spawn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global message_count, current_character

    if not is_group(update):
        return

    if update.message.text.startswith("/"):
        return

    message_count += 1

    if message_count >= SPAWN_AFTER and current_character is None:
        message_count = 0
        current_character = random.choice(characters)

        await update.message.reply_photo(
            photo=current_character["image"],
            caption=(
                f"✨ {current_character['name']} appeared!\n"
                f"Rarity: {current_character['rarity']}\n"
                f"Type /grab fast!"
            )
        )


async def grab(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global current_character
    if not current_character:
        await update.message.reply_text("❌ Nothing to grab.")
        return
    user = update.effective_user.first_name
    await update.message.reply_text(
        f"🎉 {user} grabbed {current_character['name']}!"
    )
    current_character = None

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("spawn", spawn))
    app.add_handler(CommandHandler("grab", grab))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto_spawn))

    print("🤖 OtakuGrabBot running...")
    app.run_polling()

if __name__ == "__main__":
    main()

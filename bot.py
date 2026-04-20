from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
import config
import pipeline
import traceback

user_sessions = {}

CATEGORIES = ["Women's Apparel", "Kids Wear", "Jewellery", "Footwear", "Bags"]
VIDEO_STYLES = ["UGC Style", "Ad Style", "Lifestyle Reel", "Trending Reel"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to ZOOP Reel Generator! 🎬\nSend me a product image to get started."
    )

async def handle_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.effective_user.id
        print(f"Image received from user {user_id}")
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        user_sessions[user_id] = {
            "image_file_id": photo.file_id,
            "file_path": file.file_path,
            "step": "awaiting_product_name"
        }
        await update.message.reply_text(
            "Got your product image! 📸\nWhat is the name of this product?\n(e.g. Floral Kurti, Gold Necklace, Kids Frock)"
        )
        print("Asked for product name")
    except Exception as e:
        print(f"ERROR in handle_image: {e}")
        traceback.print_exc()

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.effective_user.id
        session = user_sessions.get(user_id, {})
        if session.get("step") == "awaiting_product_name":
            product_name = update.message.text
            user_sessions[user_id]["product_name"] = product_name
            user_sessions[user_id]["step"] = "awaiting_category"
            print(f"Product name set: {product_name}")
            keyboard = [[InlineKeyboardButton(c, callback_data=f"cat_{c}")] for c in CATEGORIES]
            await update.message.reply_text(
                f"Got it — {product_name}! 👌\nNow select the category:",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
    except Exception as e:
        print(f"ERROR in handle_text: {e}")
        traceback.print_exc()

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        user_id = query.from_user.id
        await query.answer()
        print(f"Button pressed: {query.data} by user {user_id}")

        if query.data.startswith("cat_"):
            category = query.data.replace("cat_", "")
            user_sessions[user_id]["category"] = category
            print(f"Category set: {category}")
            keyboard = [[InlineKeyboardButton(s, callback_data=f"style_{s}")] for s in VIDEO_STYLES]
            await query.edit_message_text(
                "Now choose your video style:",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        elif query.data.startswith("style_"):
            style = query.data.replace("style_", "")
            user_sessions[user_id]["style"] = style
            print(f"Style set: {style}")
            await query.edit_message_text(
                "Got it! Generating your reel now... this takes 3-5 minutes ⏳"
            )
            session = user_sessions[user_id]
            output_path = await pipeline.run(
                image_file_path=session["file_path"],
                category=session["category"],
                style=session["style"],
                product_name=session.get("product_name", "")
            )
            await context.bot.send_video(
                chat_id=user_id,
                video=open(output_path, "rb"),
                caption=f"Your {style} reel is ready! 🎬"
            )
            print("Video sent to user!")

    except Exception as e:
        print(f"ERROR in handle_callback: {e}")
        traceback.print_exc()
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=f"Something went wrong: {str(e)}"
            )
        except:
            pass

def main():
    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_image))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(CallbackQueryHandler(handle_callback))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
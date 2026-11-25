import os
import asyncio
from dotenv import load_dotenv
import threading
from telegram.error import NetworkError, BadRequest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes
)

load_dotenv()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_message = (
        "Heyy! 👋\n\n"
        "Welcome to Word Study!\n\n"
        "We're so happy to have you 😁\n\n"
        "We've created a simple process to help you get onboarded to the unit.\n\n"
        "Let's get started!"
    )

    # First: Send the welcome message and form button
    form_url = os.getenv("FORM_URL")

    form_keyboard = [
        [InlineKeyboardButton("Fill Biodata Form", url=form_url)]
    ]

    await update.message.reply_text(
        welcome_message,
        reply_markup=InlineKeyboardMarkup(form_keyboard)
    )

    # Second: Ask the student to confirm form completion
    status_keyboard = [
        [InlineKeyboardButton(
            "I've completed the form",
            callback_data="form_done"
        )],
        [InlineKeyboardButton(
            "Not yet",
            callback_data="form_not_yet"
        )]
    ]

    await update.message.reply_text(
        "When you've submitted the form, return here to continue your onboarding:",
        reply_markup=InlineKeyboardMarkup(status_keyboard)
    )


async def delete_after(context, chat_id, message_id, seconds):
    await asyncio.sleep(seconds)

    for attempt in range(3):
        try:
            await context.bot.delete_message(
                chat_id=chat_id,
                message_id=message_id
            )

            print(f"Deleted group-link message: {message_id}")
            return

        except BadRequest as e:
            if "message to delete not found" in str(e).lower():
                print(f"Message {message_id} is already deleted.")
                return

            print(f"Deletion rejected: {e}")
            return

        except NetworkError as e:
            print(f"Deletion attempt {attempt + 1} failed: {e}")

            if attempt < 2:
                await asyncio.sleep(5)
            else:
                print(f"Could not delete message {message_id} after 3 attempts.")



async def form_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "form_done":

        keyboard = []

        for i in range(1, 6):
            name = os.getenv(f"SUBUNIT_{i}_NAME")

            keyboard.append([
                InlineKeyboardButton(
                    name,
                    callback_data=f"subunit_{i}"
                )
            ])

        await query.edit_message_text(
            "Great! Please select the subunit you chose "
            "on the biodata form:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data == "form_not_yet":

        form_url = os.getenv("FORM_URL")

        keyboard = [
            [InlineKeyboardButton("Open Biodata Form", url=form_url)],
            [InlineKeyboardButton(
                "I've completed the form",
                callback_data="form_done"
            )]
        ]

        await query.edit_message_text(
            "No problem! Please complete the form and return here.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data.startswith("subunit_"):

        subunit_number = query.data.split("_")[1]

        # Remember the student's selection
        context.user_data["selected_subunit"] = subunit_number

        subunit_name = os.getenv(
            f"SUBUNIT_{subunit_number}_NAME"
        )

        subunit_url = os.getenv(
            f"SUBUNIT_{subunit_number}_URL"
        )

        general_url = os.getenv("GENERAL_GROUP_URL")

        # Prepare group links
        group_keyboard = [
            [InlineKeyboardButton(
                "General Word Study Group",
                url=general_url
            )],
            [InlineKeyboardButton(
                f"{subunit_name} Group",
                url=subunit_url
            )]
        ]

        await query.edit_message_text(
            f"You selected: {subunit_name}."
        )

        link_message = await query.message.reply_text(
            "Here are your Word Study group links. Please join both groups:",
            reply_markup=InlineKeyboardMarkup(group_keyboard)
        )

        context.user_data["link_message_id"] = link_message.message_id

        # Ask whether the student has joined
        joined_keyboard = [
            [InlineKeyboardButton(
                "Yes, I've joined both groups",
                callback_data="groups_yes"
            )],
            [InlineKeyboardButton(
                "Not yet",
                callback_data="groups_no"
            )]
        ]

        await query.message.reply_text(
            "Have you joined both groups?",
            reply_markup=InlineKeyboardMarkup(joined_keyboard)
        )

    elif query.data == "groups_no":

        subunit_number = context.user_data.get("selected_subunit")

        if not subunit_number:
            await query.edit_message_text(
                "Please restart onboarding using /start."
            )
            return

        subunit_name = os.getenv(
            f"SUBUNIT_{subunit_number}_NAME"
        )

        subunit_url = os.getenv(
            f"SUBUNIT_{subunit_number}_URL"
        )

        general_url = os.getenv("GENERAL_GROUP_URL")

        group_keyboard = [
            [InlineKeyboardButton(
                "General Word Study Group",
                url=general_url
            )],
            [InlineKeyboardButton(
                f"{subunit_name} Group",
                url=subunit_url
            )]
        ]

        await query.edit_message_text(
            "No problem! Please join both groups using these links.\n"
            "The link will vanish is 1 mintue"
        )

        link_message = await query.message.reply_text(
            "Your group links:",
                reply_markup=InlineKeyboardMarkup(group_keyboard)
            )
        
        context.user_data["link_message_id"] = link_message.message_id
        
        
        old_task = context.user_data.get("link_delete_task")
        if old_task and not old_task.done():
            old_task.cancel()

        context.user_data["link_delete_task"] = (
            context.application.create_task(
                    delete_after(
                        context,
                        query.message.chat_id,
                        link_message.message_id,
                        60
                    )
                )
            )

        await query.message.reply_text(
            "Have you joined both groups now?",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(
                    "Yes, I've joined both groups",
                    callback_data="groups_yes"
                )],
                [InlineKeyboardButton(
                    "Not yet",
                    callback_data="groups_no"
                )]
            ])
        )

    elif query.data == "groups_yes":

        link_message_id = context.user_data.get("link_message_id")

        old_task = context.user_data.get("link_delete_task")

        if old_task and not old_task.done():
             
            old_task.cancel()

        if link_message_id:
            context.user_data["link_delete_task"] = (
                    context.application.create_task(
                        delete_after(
                            context,
                            query.message.chat_id,
                            link_message_id,
                            30
                        )
                    )
                )

        # Locate and send the welcome letter
        letter_file = os.getenv("WELCOME_LETTER_FILE")

        if letter_file:
            letter_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                letter_file
            )

            if os.path.isfile(letter_path):
                extension = os.path.splitext(letter_path)[1].lower()

                if extension == ".pdf":
                    await query.message.reply_document(
                        document=letter_path,
                        caption="Your Word Study Welcome Letter 📄"
                    )

                elif extension in [".jpg", ".jpeg", ".png"]:
                    await query.message.reply_photo(
                        photo=letter_path,
                        caption="Your Word Study Welcome Letter 💌"
                    )

                else:
                    await query.message.reply_text(
                        "The welcome letter format is not supported."
                    )
            else:
                print(f"Welcome letter not found: {letter_path}")
                await query.message.reply_text(
                    "We couldn't locate the welcome letter."
                )
        else:
            await query.message.reply_text(
                "The welcome letter file has not been configured."
            )

        # Send the final welcome message
        final_message = (
            "Welcome officially to Word Study! 🎉\n\n"
            "We're excited to have you as part of the unit.\n\n"
            "We look forward to growing and getting better together,\n"
            "as we strive to become rooted and grounded in Christ.\n\n"
            "Once again, welcome! 😊"
        )

        await query.message.reply_text(final_message)


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"status": "ok"}')
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


    def do_HEAD(self):
       if self.path == "/health":
        body = b'{"status": "ok"}'

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
       else:
        self.send_response(404)
        self.end_headers()


def start_health_server():
    port = int(os.environ.get("PORT", 10000))

    server = ThreadingHTTPServer(
        ("0.0.0.0", port),
        HealthHandler
    )
    print(f"Health server running on port {port}")
    server.serve_forever()
            

def main():
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise ValueError("BOT_TOKEN has not been configured.")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(form_status))

    print("Word Study Bot is running...")

    threading.Thread(
    target=start_health_server,
    daemon=True
    ).start()

    app.run_polling()


if __name__ == "__main__":
    main()

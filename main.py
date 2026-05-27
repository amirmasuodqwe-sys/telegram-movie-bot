import os
import json
import logging
import threading
import time
import requests

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

from keep_alive import keep_alive

BOT_TOKEN = os.getenv("AAH6IWLa0O6vG76Saqnt8caPQ30S5bAsA2c")

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(message)s",
    level=logging.INFO
)

FILES_DB = "files.json"


def load_files():

    if not os.path.exists(FILES_DB):

        with open(FILES_DB,"w") as f:
            json.dump({},f)

    with open(FILES_DB,"r") as f:

        return json.load(f)


def save_files(data):

    with open(FILES_DB,"w") as f:

        json.dump(
            data,
            f,
            indent=4
        )


def heartbeat():

    while True:

        try:

            requests.get(
                "https://api.telegram.org",
                timeout=5
            )

        except:
            pass

        try:

            with open(
                "heartbeat.log",
                "a"
            ) as f:

                f.write(
                    str(time.time())
                    + "\n"
                )

        except:
            pass

        print("[HEARTBEAT] alive")

        time.sleep(30)


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(
        "ربات روشنه ✅"
    )


async def addfile(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if len(context.args) < 2:

        await update.message.reply_text(
            "/addfile movie_name file_id"
        )

        return

    key = context.args[0]

    file_id = context.args[1]

    db = load_files()

    db[key] = file_id

    save_files(db)

    await update.message.reply_text(
        f"ثبت شد ✅\n{key}"
    )


async def listfiles(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    db = load_files()

    if not db:

        await update.message.reply_text(
            "فایلی ثبت نشده"
        )

        return

    text = ""

    for key in db:

        text += f"{key}\n"

    await update.message.reply_text(text)


async def file(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not context.args:

        return

    key = context.args[0]

    db = load_files()

    if key not in db:

        await update.message.reply_text(
            "پیدا نشد ❌"
        )

        return

    await update.message.reply_document(
        db[key]
    )


def run_bot():

    while True:

        try:

            app = (
                Application
                .builder()
                .token(BOT_TOKEN)
                .build()
            )

            app.add_handler(
                CommandHandler(
                    "start",
                    start
                )
            )

            app.add_handler(
                CommandHandler(
                    "addfile",
                    addfile
                )
            )

            app.add_handler(
                CommandHandler(
                    "listfiles",
                    listfiles
                )
            )

            app.add_handler(
                CommandHandler(
                    "file",
                    file
                )
            )

            print("Bot Started")

            app.run_polling()

        except Exception as e:

            print(
                f"Crash: {e}"
            )

            time.sleep(5)


def main():

    keep_alive()

    threading.Thread(
        target=heartbeat,
        daemon=True
    ).start()

    run_bot()


if name == "main":

    main()
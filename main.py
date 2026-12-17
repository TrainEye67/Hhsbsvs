import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.client.default import DefaultBotProperties
from aiohttp import web

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))
PORT = int(os.getenv("PORT", 8080))

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=None)
)
dp = Dispatcher()

spam_task = None

async def spam_loop():
    """Бесконечный цикл: отправляет сообщение и удаляет его."""
    while True:
        try:
            msg = await bot.send_message(ADMIN_ID, "🚀")
            await asyncio.sleep(2)
            await bot.delete_message(ADMIN_ID, msg.message_id)
        except Exception as e:
            print(f"Ошибка: {e}")
        await asyncio.sleep(1)

async def handle_ping(request):
    return web.Response(text="ok")

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()

@dp.message(Command("start"))
async def cmd_start(message: Message):
    global spam_task
    if spam_task is None or spam_task.done():
        spam_task = asyncio.create_task(spam_loop())
        await message.answer("✅ Уведомления запущены.")
    else:
        await message.answer("Уже запущено.")

@dp.message(Command("stop"))
async def cmd_stop(message: Message):
    global spam_task
    if spam_task and not spam_task.done():
        spam_task.cancel()
        await message.answer("🛑 Уведомления остановлены.")
    else:
        await message.answer("Нечего останавливать.")

async def main():
    await start_web_server()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

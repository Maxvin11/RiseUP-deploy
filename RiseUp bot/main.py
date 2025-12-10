from aiogram import Bot, Dispatcher
import asyncio
import logging
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, BotCommand
from handlers.handlers import router
from tortoise import Tortoise, run_async
from models import User
import config
import os


async def init():
    await Tortoise.init(
        db_url=f"postgres://{config.user}:{config.password}@{config.host}:{config.port}/{config.dbname}",
        modules={'models': ['models']}
    )
    await Tortoise.generate_schemas()


# bazaga ulanish kerak

bot = Bot(token = config.TOKEN)
dp = Dispatcher()


@dp.message(Command("help"))
async def helper(message: Message):
    await message.answer("Bot ma'lumotlari:\n/start - ishga tushirish\n/help - yordam\n/ask - AI-yordamchi orqali muloqot")

async def main():
    logging.basicConfig(level=logging.INFO)
    dp.include_router(router) #routerni chaqirib olish
    await bot.set_my_commands([
        BotCommand(command = "/start", description="Botni ishga tushirish"),
        BotCommand(command = "/help", description="Yordam"),
        BotCommand(command = "/course", description = "Kurslar ro'yxati"),
        BotCommand(command = "/task", description = "Vazifalar ro'yxati"),
        BotCommand(command = "/ask", description = "AI-yordamchi orqali muloqot"),

    ])
    await init()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot, polling_timeout=1)
    
if __name__ == "__main__":
    asyncio.run(main())

#db logging
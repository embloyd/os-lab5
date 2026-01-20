import os
import asyncio
import pymysql
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv

load_dotenv()

TOKEN=os.getenv("BOT_TOKEN")
DB_HOST=os.getenv("DB_HOST", "db")
DB_USER=os.getenv("DB_USER", "root")
DB_PASS=os.getenv("DB_PASS", "root")
DB_NAME=os.getenv("DB_NAME", "lab_db")

print(DB_HOST, DB_USER, DB_PASS, DB_NAME)
bot=Bot(token=TOKEN)
dp=Dispatcher()

def init_db():
    conn=pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS)
    cursor=conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    conn.select_db(DB_NAME)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            content TEXT
        )
    """)
    conn.commit()
    conn.close()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Напиши текст для сохранения в бд. /list - прочитать всё.")

@dp.message(Command("list"))
async def cmd_list(message: types.Message):
    conn=pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)
    with conn.cursor() as cursor:
        cursor.execute("SELECT content FROM notes")
        rows=cursor.fetchall()
        text="\n".join([r[0] for r in rows]) if rows else "*бд пуста*"
    await message.answer(f"Записи в бд:\n{text}")
    conn.close()

@dp.message()
async def save_note(message: types.Message):
    conn=pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)
    with conn.cursor() as cursor:
        cursor.execute("INSERT INTO notes (content) VALUES (%s)", (message.text,))
    conn.commit()
    conn.close()
    await message.answer("Записано в бд")

async def main():
    init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
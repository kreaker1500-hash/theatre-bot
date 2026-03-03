import asyncio
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv
import ollama

# Загружаем переменные окружения
load_dotenv()

# Загружаем базу знаний при старте бота
try:
    with open('theatre_info.txt', 'r', encoding='utf-8') as f:
        KNOWLEDGE_BASE = f.read()
    print("✅ База знаний загружена успешно!")
    print(f"Размер базы знаний: {len(KNOWLEDGE_BASE)} символов")
except FileNotFoundError:
    print("❌ Файл theatre_info.txt не найден!")
    KNOWLEDGE_BASE = "Информация о театре временно недоступна."

# Инициализация бота и диспетчера
bot = Bot(token=os.getenv('BOT_TOKEN'))
dp = Dispatcher()


# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я помощник театра. Я могу рассказать:\n"
        "• о расписании спектаклей\n"
        "• о ценах на билеты\n"
        "• контактную информацию\n"
        "• правила посещения\n\n"
        "Что вас интересует?"
    )


# Обработчик всех текстовых сообщений
@dp.message()
async def handle_message(message: types.Message):
    try:
        # Показываем, что бот печатает
        await bot.send_chat_action(message.chat.id, action="typing")

        # Формируем промпт с контекстом
        prompt = f"""Ты — дружелюбный помощник театра. Отвечай на вопросы кратко и по делу, используя только информацию ниже.
Если ответа нет в информации, вежливо скажи, что не знаешь, и предложи обратиться к администратору театра.

Информация о театре:
{KNOWLEDGE_BASE}

Вопрос пользователя: {message.text}
"""

        # Отправляем запрос к Ollama
        response = ollama.chat(
            model='llama3.2',
            messages=[{'role': 'user', 'content': prompt}]
        )
        answer = response['message']['content']
        await message.answer(answer)

    except Exception as e:
        await message.answer(f"Извините, произошла техническая ошибка. Пожалуйста, попробуйте позже.")
        print(f"Ошибка: {e}")


# Функция запуска бота
async def main():
    print("🤖 Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
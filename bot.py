import asyncio
import logging
from datetime import date, datetime
from html import escape

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)


BOT_TOKEN = "PASTE_YOUR_BOT_TOKEN_HERE"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
router = Router()

HOTEL_NAME = "Учебный отель «Сосновый берег»"
NEWS = [
    "В лобби открылся уютный уголок для чтения. (Демонстрационная новость.)",
    "На выходных планируется вечер настольных игр. (Демонстрационная новость.)",
]
PROMOTIONS = [
    "«Две ночи по цене одной» — учебный пример акции, в реальном отеле не действует.",
    "«Завтрак в подарок» — учебный пример акции, в реальном отеле не действует.",
]

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📰 Новости"), KeyboardButton(text="🎁 Акции")],
        [KeyboardButton(text="📍 Контакты"), KeyboardButton(text="🛏 Забронировать")],
    ],
    resize_keyboard=True,
)


class BookingForm(StatesGroup):
    name = State()
    check_in = State()
    check_out = State()
    guests = State()


def parse_date(value: str) -> date:
    try:
        return datetime.strptime(value.strip(), "%d.%m.%Y").date()
    except ValueError as error:
        raise ValueError("Введите дату в формате ДД.ММ.ГГГГ.") from error


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        f"Добро пожаловать в {HOTEL_NAME}!\n"
        "Это учебный проект: новости, акции и бронирование здесь демонстрационные.",
        reply_markup=menu,
    )


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Демонстрация бронирования отменена.", reply_markup=menu)


@router.message(F.text == "📰 Новости")
async def show_news(message: Message) -> None:
    await message.answer("<b>Новости отеля</b>\n\n" + "\n\n".join(NEWS))


@router.message(F.text == "🎁 Акции")
async def show_promotions(message: Message) -> None:
    await message.answer("<b>Учебные акции</b>\n\n" + "\n\n".join(PROMOTIONS))


@router.message(F.text == "📍 Контакты")
async def show_contacts(message: Message) -> None:
    await message.answer(
        f"<b>{HOTEL_NAME}</b>\n"
        "Адрес: г. Учебный, ул. Примерная, 1\n"
        "Телефон: +7 (000) 000-00-00\n"
        "Email: hello@example.invalid\n"
        "Все контакты вымышлены и приведены для демонстрации."
    )


@router.message(F.text == "🛏 Забронировать")
async def begin_booking(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(BookingForm.name)
    await message.answer("Как вас зовут? Для отмены отправьте /cancel.")


@router.message(BookingForm.name)
async def get_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if len(name) < 2:
        await message.answer("Введите имя (не менее двух символов).")
        return
    await state.update_data(name=name)
    await state.set_state(BookingForm.check_in)
    await message.answer("Введите дату заезда в формате ДД.ММ.ГГГГ.")


@router.message(BookingForm.check_in)
async def get_check_in(message: Message, state: FSMContext) -> None:
    try:
        check_in = parse_date(message.text or "")
        if check_in < date.today():
            raise ValueError("Дата заезда не может быть в прошлом.")
    except ValueError as error:
        await message.answer(str(error))
        return
    await state.update_data(check_in=check_in.isoformat())
    await state.set_state(BookingForm.check_out)
    await message.answer("Введите дату выезда в формате ДД.ММ.ГГГГ.")


@router.message(BookingForm.check_out)
async def get_check_out(message: Message, state: FSMContext) -> None:
    try:
        check_out = parse_date(message.text or "")
    except ValueError as error:
        await message.answer(str(error))
        return

    data = await state.get_data()
    check_in = date.fromisoformat(data["check_in"])
    if check_out <= check_in:
        await message.answer("Дата выезда должна быть позже даты заезда.")
        return

    await state.update_data(check_out=check_out.isoformat())
    await state.set_state(BookingForm.guests)
    await message.answer("Сколько гостей будет проживать? Введите число от 1 до 8.")


@router.message(BookingForm.guests)
async def get_guests(message: Message, state: FSMContext) -> None:
    try:
        guests = int((message.text or "").strip())
    except ValueError:
        await message.answer("Введите число гостей от 1 до 8.")
        return
    if not 1 <= guests <= 8:
        await message.answer("Количество гостей должно быть от 1 до 8.")
        return

    await state.update_data(guests=guests)
    data = await state.get_data()
    summary = (
        "<b>Демонстрационная заявка</b>\n"
        f"Имя: {escape(data['name'])}\n"
        f"Заезд: {data['check_in']}\n"
        f"Выезд: {data['check_out']}\n"
        f"Гостей: {guests}\n\n"
        "Нажмите кнопку, чтобы увидеть пример подтверждения."
    )
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Показать подтверждение", callback_data="demo:confirm")],
            [InlineKeyboardButton(text="Отмена", callback_data="demo:cancel")],
        ]
    )
    await message.answer(summary, reply_markup=keyboard)


@router.callback_query(F.data == "demo:confirm")
async def confirm_demo(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        "Демонстрация завершена: номер не забронирован, данные не сохранены "
        "и никому не отправлены.",
        reply_markup=menu,
    )
    await callback.answer()


@router.callback_query(F.data == "demo:cancel")
async def cancel_demo(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer("Демонстрация отменена.", reply_markup=menu)
    await callback.answer()


async def main() -> None:
    if BOT_TOKEN == "PASTE_YOUR_BOT_TOKEN_HERE":
        raise RuntimeError("В bot.py замените BOT_TOKEN на токен, полученный у @BotFather.")

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = Dispatcher(storage=MemoryStorage())
    dispatcher.include_router(router)
    await bot.delete_webhook(drop_pending_updates=False)
    logger.info("Webhook cleared; starting demo bot polling.")
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

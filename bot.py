import asyncio
import logging
import os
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


BOT_TOKEN = ("9297253561:AAHYL9pCT9SEW5T6lzDlkPBtnjXaqGoSTxU")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
router = Router()

HOTEL_NAME = "Отель «Granit»"
NEWS = [
    ("1. «Полный уют»: Тариф со скидкой 20% по промокоду для наших гостей", "2. «5 ночей по цене 4. Условие: действует в период с 29 января 2027г. по 31 июля 2027г."),
    ("3. «Тёплый прием»: Скидка 10% при раннем бронировании"),
]
PROMOTIONS = [
    ("Действующие промокоды: настясупер"),
    
]

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📰 Тарифы бронирования"), KeyboardButton(text="✨ Акции и промокоды")],
        [KeyboardButton(text="📍 Контакты"), KeyboardButton(text="🛏 Бронирование")],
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


def format_section(
    title: str,
    items: list[str | tuple[str, ...]],
    icon: str,
) -> str:
    lines = [f"{icon} <b>{title}</b>", "━━━━━━━━━━━━━━━━━━"]
    for item in items:
        if isinstance(item, str):
            item_title, description = item, ""
        elif not item:
            continue
        elif len(item) == 1:
            item_title, description = item[0], ""
        else:
            item_title, description = item[0], " ".join(item[1:])
        lines.extend(["", f"🔹 <b>{escape(item_title)}</b>"])
        if description:
            lines.append(escape(description))
    lines.extend(["", "━━━━━━━━━━━━━━━━━━"])
    return "\n".join(lines)


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        f"🏨 <b>{HOTEL_NAME}</b>\n"
        "<i>Спокойный отдых и тёплый приём</i>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "Выберите нужный раздел в меню.\n\n"
        "ℹ️ <i>Информация и предложения ознакомительные. "
        "Бронирование через бота не оформляется.</i>",
        reply_markup=menu,
    )


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Заполнение формы остановлено.", reply_markup=menu)


@router.message(F.text == "📰 Тарифы бронирования")
async def show_news(message: Message) -> None:
    await message.answer(format_section("Тарифы бронирования:", NEWS, "📰"))


@router.message(F.text == "✨ Акции и промокоды")
async def show_promotions(message: Message) -> None:
    await message.answer(format_section("Акции и промокоды", PROMOTIONS, "✨"))


@router.message(F.text == "📍 Контакты")
async def show_contacts(message: Message) -> None:
    await message.answer(
        f"📍 <b>Контакты</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"🏨 {HOTEL_NAME}\n"
        "📌 Адрес: Регион: ленинградская область, Район: выборгский район, г. Выборг, ул. набережная Адмирала Апраксина, д. 5, 1\n"
        "✉️ Почтовый индекс: 188800"
        "☎️ Телефон: +7(719)788 11 28\n"
        "✉️ Email: Anastasiay94@yandex.ru\n"
        "Как добраться: Отель Гранит находится на набережной Адмирала Апраксина - в исторической части Выборга. От ж/д и автовокзала Выборга: Пешком (~15-20 минут) . Маршрут проходит через исторический центр в сторону залива - ориентируйтесь на Выборгский замок, набережная Адмирала Апраксина начинается сразу за Крепостным мостом. На автобусе: до остановки Выборгский замок, далее ~ 5 минут пешком вдоль набережной. Возле отеля имеется парковка, также доступны бесплатные парковочные места на набережной и прилегающих улицах.")



@router.message(F.text == "🛏 Бронирование")
async def begin_booking(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(BookingForm.name)
    await message.answer(
        "🛏 <b>Подбор проживания</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "Шаг 1 из 4 · Как к вам обращаться?\n"
        "<i>Чтобы остановить заполнение, отправьте /cancel.</i>"
    )


@router.message(BookingForm.name)
async def get_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if len(name) < 2:
        await message.answer("Введите имя (не менее двух символов).")
        return
    await state.update_data(name=name)
    await state.set_state(BookingForm.check_in)
    await message.answer("📅 <b>Шаг 2 из 4</b>\nВведите дату заезда в формате ДД.ММ.ГГГГ.")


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
    await message.answer("📅 <b>Шаг 3 из 4</b>\nВведите дату выезда в формате ДД.ММ.ГГГГ.")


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
    await message.answer("👥 <b>Шаг 4 из 4</b>\nСколько гостей будет проживать? Введите число от 1 до 8.")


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
        "🧾 <b>Параметры проживания</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👤 Гость: {escape(data['name'])}\n"
        f"📅 Заезд: {data['check_in']}\n"
        f"📅 Выезд: {data['check_out']}\n"
        f"👥 Гостей: {guests}\n\n"
        "<i>Проверьте введённые данные.</i>"
    )
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Завершить", callback_data="booking:finish")],
            [InlineKeyboardButton(text="Отмена", callback_data="booking:cancel")],
        ]
    )
    await message.answer(summary, reply_markup=keyboard)


@router.callback_query(F.data == "booking:finish")
async def finish_booking(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        "✅ В течении 10 минут с вами свяжется администратор, пожалуйста ответьте на звонок\n"
        "Бронирование оформлено.",
        reply_markup=menu,
    )
    await callback.answer()


@router.callback_query(F.data == "booking:cancel")
async def cancel_booking(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer("Заполнение формы остановлено.", reply_markup=menu)
    await callback.answer()


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("Задайте BOT_TOKEN в переменных окружения хостинга.")

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = Dispatcher(storage=MemoryStorage())
    dispatcher.include_router(router)
    await bot.delete_webhook(drop_pending_updates=False)
    logger.info("Webhook cleared; starting bot polling.")
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

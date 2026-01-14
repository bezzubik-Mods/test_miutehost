from aiogram import Router, F
from aiogram.types import CallbackQuery
from ..keyboards import main_menu
from ..config import admin_ids

router = Router()

@router.callback_query(F.data == "menu")
async def menu(cb: CallbackQuery):
    await cb.message.edit_text("Главное меню:", reply_markup=main_menu(is_admin=cb.from_user.id in admin_ids()))
    await cb.answer()

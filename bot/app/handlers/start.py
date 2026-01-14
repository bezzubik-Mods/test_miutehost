from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from ..api_client import ApiClient
from ..keyboards import main_menu
from ..config import admin_ids

router = Router()
api = ApiClient()

@router.message(CommandStart())
async def start(m: Message):
    await api.ensure_user(m.from_user.id, m.from_user.username)
    is_admin = m.from_user.id in admin_ids()
    await m.answer("Добро пожаловать в MuteHost.", reply_markup=main_menu(is_admin=is_admin))

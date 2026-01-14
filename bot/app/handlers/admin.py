from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from ..config import admin_ids
from ..api_client import ApiClient
from ..keyboards import main_menu

router = Router()
api = ApiClient()

class AdminStates(StatesGroup):
    maint_message = State()
    outage_message = State()

def is_admin(uid: int) -> bool:
    return uid in admin_ids()

@router.callback_query(F.data == "admin:users")
async def admin_users(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        await cb.answer("Нет доступа", show_alert=True)
        return
    users = await api.admin_users(cb.from_user.id)
    txt = "Пользователи:\n" + "\n".join([f"- {u['tg_user_id']} @{u.get('username') or '-'} banned={u['is_banned']}" for u in users][:40])
    await cb.message.edit_text(txt, reply_markup=main_menu(is_admin=True))
    await cb.answer()

@router.callback_query(F.data == "admin:maint")
async def admin_maint(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id):
        await cb.answer("Нет доступа", show_alert=True)
        return
    await cb.message.edit_text("Пришли сообщение для тех.работ (или '-' чтобы выключить).")
    await state.set_state(AdminStates.maint_message)
    await cb.answer()

@router.callback_query(F.data == "admin:outage")
async def admin_outage(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id):
        await cb.answer("Нет доступа", show_alert=True)
        return
    await cb.message.edit_text("Пришли сообщение для аварии (или '-' чтобы выключить).")
    await state.set_state(AdminStates.outage_message)
    await cb.answer()

@router.message(AdminStates.maint_message)
async def set_maint(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id):
        await state.clear()
        return
    msg = (m.text or "").strip()
    if msg == "-":
        await api.set_maintenance(m.from_user.id, False, "")
        await m.answer("Тех.работы выключены.", reply_markup=main_menu(is_admin=True))
    else:
        await api.set_maintenance(m.from_user.id, True, msg)
        await m.answer("Тех.работы включены.", reply_markup=main_menu(is_admin=True))
    await state.clear()

@router.message(AdminStates.outage_message)
async def set_outage(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id):
        await state.clear()
        return
    msg = (m.text or "").strip()
    if msg == "-":
        await api.set_outage(m.from_user.id, False, "")
        await m.answer("Авария выключена.", reply_markup=main_menu(is_admin=True))
    else:
        await api.set_outage(m.from_user.id, True, msg)
        await m.answer("Авария включена.", reply_markup=main_menu(is_admin=True))
    await state.clear()

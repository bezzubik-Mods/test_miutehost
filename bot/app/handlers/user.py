from aiogram import Router, F
from aiogram.types import CallbackQuery
from ..api_client import ApiClient
from ..keyboards import plans_kb, servers_kb, server_actions, main_menu
from ..config import admin_ids

router = Router()
api = ApiClient()

def fmt_server(s: dict) -> str:
    ports = s.get("ports") or {}
    http = ports.get("80/tcp") or ports.get("80/tcp".lower())
    port_line = f"HTTP порт: {http}" if http else "HTTP порт: (нет)"
    return (
        f"ID: {s.get('id')}\n"
        f"Имя: {s.get('name')}\n"
        f"Статус: {s.get('status')}\n"
        f"Образ: {s.get('image')}\n"
        f"{port_line}"
    )

@router.callback_query(F.data == "balance")
async def balance(cb: CallbackQuery):
    b = await api.get_balance(cb.from_user.id)
    await cb.message.edit_text(f"Ваш баланс: {b['amount']}", reply_markup=main_menu(is_admin=cb.from_user.id in admin_ids()))
    await cb.answer()

@router.callback_query(F.data == "plans")
async def plans(cb: CallbackQuery):
    plans = await api.list_plans()
    lines = ["Доступные тарифы:"]
    for p in plans:
        if not p.get("enabled"):
            continue
        lines.append(f"- {p['name']} ({p['code']}): CPU {p['cpu']}, RAM {p['memory_mb']}MB, DISK {p['disk_mb']}MB")
    await cb.message.edit_text("\n".join(lines), reply_markup=plans_kb([p for p in plans if p.get("enabled")]))
    await cb.answer()

@router.callback_query(F.data == "servers")
async def servers(cb: CallbackQuery):
    items = await api.list_servers(cb.from_user.id)
    if not items:
        await cb.message.edit_text("У вас пока нет серверов.", reply_markup=main_menu(is_admin=cb.from_user.id in admin_ids()))
    else:
        await cb.message.edit_text("Ваши сервера:", reply_markup=servers_kb(items))
    await cb.answer()

@router.callback_query(F.data == "create")
async def create(cb: CallbackQuery):
    try:
        s = await api.create_server(cb.from_user.id, name=f"server-{cb.from_user.id}", plan_code="small", image="nginx:alpine")
        await cb.message.edit_text("Сервер создан:\n\n" + fmt_server(s), reply_markup=server_actions(s["id"]))
    except Exception as e:
        await cb.message.edit_text(f"Ошибка создания: {e}", reply_markup=main_menu(is_admin=cb.from_user.id in admin_ids()))
    await cb.answer()

@router.callback_query(F.data.startswith("open:"))
async def open_server(cb: CallbackQuery):
    sid = int(cb.data.split(":", 1)[1])
    s = await api.get_server(sid)
    await cb.message.edit_text(fmt_server(s), reply_markup=server_actions(sid))
    await cb.answer()

@router.callback_query(F.data.startswith("act:"))
async def actions(cb: CallbackQuery):
    _, action, sid_s = cb.data.split(":", 2)
    sid = int(sid_s)
    try:
        if action in ("start", "stop", "restart"):
            await api.power(sid, action)
            s = await api.get_server(sid)
            await cb.message.edit_text("Готово.\n\n" + fmt_server(s), reply_markup=server_actions(sid))
        elif action == "logs":
            data = await api.logs(sid, tail=60)
            logs = (data.get("logs") or "").strip() or "(пусто)"
            if len(logs) > 3500:
                logs = logs[-3500:]
            s = await api.get_server(sid)
            await cb.message.edit_text(fmt_server(s) + "\n\nПоследние логи:\n" + logs, reply_markup=server_actions(sid))
        elif action == "delete":
            await api.delete(sid)
            await cb.message.edit_text("Удалено.", reply_markup=main_menu(is_admin=cb.from_user.id in admin_ids()))
        else:
            await cb.message.edit_text("Неизвестное действие.", reply_markup=main_menu(is_admin=cb.from_user.id in admin_ids()))
    except Exception as e:
        await cb.message.edit_text(f"Ошибка: {e}", reply_markup=main_menu(is_admin=cb.from_user.id in admin_ids()))
    await cb.answer()

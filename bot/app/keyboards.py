from aiogram.utils.keyboard import InlineKeyboardBuilder

def main_menu(is_admin: bool = False):
    kb = InlineKeyboardBuilder()
    kb.button(text="Баланс", callback_data="balance")
    kb.button(text="Тарифы", callback_data="plans")
    kb.button(text="Мои сервера", callback_data="servers")
    kb.button(text="Создать сервер", callback_data="create")
    if is_admin:
        kb.button(text="Админ: юзеры", callback_data="admin:users")
        kb.button(text="Админ: тех.работы", callback_data="admin:maint")
        kb.button(text="Админ: авария", callback_data="admin:outage")
    kb.adjust(2, 2, 2)
    return kb.as_markup()

def plans_kb(plans: list[dict]):
    kb = InlineKeyboardBuilder()
    for p in plans:
        kb.button(text=f"{p['name']} ({p['code']})", callback_data=f"plan:{p['code']}")
    kb.button(text="Назад", callback_data="menu")
    kb.adjust(1)
    return kb.as_markup()

def servers_kb(servers: list[dict]):
    kb = InlineKeyboardBuilder()
    for s in servers:
        kb.button(text=f"{s['name']} (#{s['id']})", callback_data=f"open:{s['id']}")
    kb.button(text="Назад", callback_data="menu")
    kb.adjust(1)
    return kb.as_markup()

def server_actions(server_id: int):
    kb = InlineKeyboardBuilder()
    kb.button(text="Старт", callback_data=f"act:start:{server_id}")
    kb.button(text="Стоп", callback_data=f"act:stop:{server_id}")
    kb.button(text="Рестарт", callback_data=f"act:restart:{server_id}")
    kb.button(text="Логи", callback_data=f"act:logs:{server_id}")
    kb.button(text="Удалить", callback_data=f"act:delete:{server_id}")
    kb.button(text="Назад", callback_data="servers")
    kb.adjust(3, 2, 1)
    return kb.as_markup()

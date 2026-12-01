from aiogram.fsm.state import State, StatesGroup

class DayOffForm(StatesGroup):
    waiting_for_type = State()    # Вибір: Day-off / Лікарняний
    waiting_for_dates = State()   # Дати (наприклад, 24.11 - 25.11)
    waiting_for_reason = State()  # Причина або коментар
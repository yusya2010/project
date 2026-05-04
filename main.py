# training_planner.py

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

# Глобальные переменные
data_file = "trainings.json"
trainings = []  # список словарей: {'date': '2025-01-15', 'type': 'Бег', 'duration': 30.0}
current_filter = ""  # фильтр по типу
current_date_filter = ""  # фильтр по дате


def load_data():
    """Загружает тренировки из JSON файла"""
    global trainings
    if os.path.exists(data_file):
        try:
            with open(data_file, 'r', encoding='utf-8') as f:
                trainings = json.load(f)
        except:
            trainings = []
    else:
        trainings = []


def save_data():
    """Сохраняет тренировки в JSON файл"""
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(trainings, f, ensure_ascii=False, indent=2)


def refresh_table():
    """Обновляет таблицу с учетом фильтров"""
    # Очищаем таблицу
    for row in table.get_children():
        table.delete(row)

    # Фильтруем тренировки
    filtered = trainings
    if current_filter:
        filtered = [t for t in filtered if t['type'] == current_filter]
    if current_date_filter:
        filtered = [t for t in filtered if t['date'] == current_date_filter]

    # Заполняем таблицу
    for t in filtered:
        table.insert('', 'end', values=(t['date'], t['type'], t['duration']))


def add_training():
    """Добавляет новую тренировку"""
    date_str = date_entry.get().strip()
    type_str = type_entry.get().strip()
    duration_str = duration_entry.get().strip()

    # Проверка даты
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
    except:
        messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД (например, 2025-01-15)")
        return

    # Проверка длительности
    try:
        duration = float(duration_str)
        if duration <= 0:
            messagebox.showerror("Ошибка", "Длительность должна быть положительным числом!")
            return
    except:
        messagebox.showerror("Ошибка", "Длительность должна быть числом!")
        return

    # Проверка типа
    if not type_str:
        messagebox.showerror("Ошибка", "Введите тип тренировки!")
        return

    # Добавляем
    trainings.append({
        'date': date_str,
        'type': type_str,
        'duration': duration
    })
    save_data()
    refresh_table()

    # Очищаем поля
    date_entry.delete(0, tk.END)
    type_entry.delete(0, tk.END)
    duration_entry.delete(0, tk.END)

    messagebox.showinfo("Успех", "Тренировка добавлена!")


def filter_by_type():
    """Фильтрует по выбранному типу"""
    global current_filter
    selected = filter_type_var.get()
    if selected == "Все":
        current_filter = ""
    else:
        current_filter = selected
    refresh_table()


def filter_by_date():
    """Фильтрует по введенной дате"""
    global current_date_filter
    date_str = date_filter_entry.get().strip()
    if not date_str:
        current_date_filter = ""
    else:
        # Проверяем дату
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            current_date_filter = date_str
        except:
            messagebox.showerror("Ошибка", "Неверный формат даты для фильтра! Используйте ГГГГ-ММ-ДД")
            return
    refresh_table()


def reset_filters():
    """Сбрасывает все фильтры"""
    global current_filter, current_date_filter
    current_filter = ""
    current_date_filter = ""
    filter_type_var.set("Все")
    date_filter_entry.delete(0, tk.END)
    refresh_table()


def delete_selected():
    """Удаляет выбранную тренировку"""
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Внимание", "Выберите тренировку для удаления!")
        return

    if messagebox.askyesno("Подтверждение", "Удалить выбранную тренировку?"):
        # Получаем значение первого столбца у выбранной строки
        values = table.item(selected[0])['values']

        # Ищем и удаляем из списка
        for i, t in enumerate(trainings):
            if t['date'] == values[0] and t['type'] == values[1] and t['duration'] == values[2]:
                trainings.pop(i)
                break

        save_data()
        refresh_table()
        messagebox.showinfo("Успех", "Тренировка удалена!")


# Создаем главное окно
root = tk.Tk()
root.title("Training Planner")
root.geometry("700x500")
root.resizable(True, True)

# ========== Верхняя панель: добавление тренировки ==========
add_frame = tk.LabelFrame(root, text="Добавить тренировку", padx=10, pady=10)
add_frame.pack(fill='x', padx=10, pady=5)

tk.Label(add_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky='w')
date_entry = tk.Entry(add_frame, width=15)
date_entry.grid(row=0, column=1, padx=5, pady=5)
date_entry.insert(0, "2025-01-15")

tk.Label(add_frame, text="Тип:").grid(row=0, column=2, sticky='w', padx=(10, 0))
type_entry = tk.Entry(add_frame, width=15)
type_entry.grid(row=0, column=3, padx=5, pady=5)

tk.Label(add_frame, text="Длительность (мин):").grid(row=0, column=4, sticky='w', padx=(10, 0))
duration_entry = tk.Entry(add_frame, width=10)
duration_entry.grid(row=0, column=5, padx=5, pady=5)

add_btn = tk.Button(add_frame, text="➕ Добавить", command=add_training, bg='lightgreen')
add_btn.grid(row=0, column=6, padx=10)

# ========== Панель фильтров ==========
filter_frame = tk.LabelFrame(root, text="Фильтры", padx=10, pady=10)
filter_frame.pack(fill='x', padx=10, pady=5)

# Фильтр по типу
tk.Label(filter_frame, text="Тип:").grid(row=0, column=0, sticky='w')
filter_type_var = tk.StringVar(value="Все")
# Получаем все уникальные типы из тренировок
type_options = ["Все"]
for t in trainings:
    if t['type'] not in type_options:
        type_options.append(t['type'])
type_combo = ttk.Combobox(filter_frame, textvariable=filter_type_var, values=type_options, width=15)
type_combo.grid(row=0, column=1, padx=5)
type_combo.bind('<<ComboboxSelected>>', lambda e: filter_by_type())

# Фильтр по дате
tk.Label(filter_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=2, sticky='w', padx=(10, 0))
date_filter_entry = tk.Entry(filter_frame, width=15)
date_filter_entry.grid(row=0, column=3, padx=5)
filter_date_btn = tk.Button(filter_frame, text="🔍 Фильтр", command=filter_by_date)
filter_date_btn.grid(row=0, column=4, padx=5)

reset_btn = tk.Button(filter_frame, text="❌ Сбросить фильтры", command=reset_filters, bg='lightcoral')
reset_btn.grid(row=0, column=5, padx=10)

# ========== Таблица с тренировками ==========
table_frame = tk.LabelFrame(root, text="Список тренировок", padx=10, pady=10)
table_frame.pack(fill='both', expand=True, padx=10, pady=5)

columns = ('date', 'type', 'duration')
table = ttk.Treeview(table_frame, columns=columns, show='headings', height=12)
table.heading('date', text='Дата')
table.heading('type', text='Тип тренировки')
table.heading('duration', text='Длительность (мин)')
table.column('date', width=120)
table.column('type', width=200)
table.column('duration', width=120)

scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=table.yview)
table.configure(yscrollcommand=scrollbar.set)
table.pack(side='left', fill='both', expand=True)
scrollbar.pack(side='right', fill='y')

# Кнопка удаления
del_btn = tk.Button(table_frame, text="🗑 Удалить выбранную", command=delete_selected, bg='lightcoral')
del_btn.pack(pady=5)

# ========== Загрузка данных и показ ==========
load_data()
refresh_table()


# Обновляем список типов в фильтре
def update_type_list():
    types = sorted(set([t['type'] for t in trainings]))
    type_combo['values'] = ["Все"] + types


# Переопределяем refresh_table, чтобы обновлять список типов
original_refresh = refresh_table


def new_refresh():
    original_refresh()
    update_type_list()


refresh_table = new_refresh

refresh_table()

# ========== Запуск ==========
root.mainloop()
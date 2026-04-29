import random
import json
import os
import datetime
import tkinter as tk
from tkinter import ttk, messagebox

class PasswordGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Password Generator")
        self.root.geometry("700x500")
        self.root.resizable(True, True)

        # Переменные для чекбоксов
        self.use_digits = tk.IntVar(value=1)
        self.use_letters = tk.IntVar(value=1)
        self.use_symbols = tk.IntVar(value=0)

        # Переменная длины пароля
        self.password_length = tk.IntVar(value=12)

        # Файл истории
        self.history_file = "history.json"
        self.history = []   # список словарей: {password, length, types, date}

        # Загрузка истории при старте
        self.load_history()

        # Создание интерфейса
        self.create_widgets()

        # Обновление таблицы при запуске
        self.update_table()

    def create_widgets(self):
        # Рамка для настроек
        settings_frame = ttk.LabelFrame(self.root, text="Настройки пароля", padding=10)
        settings_frame.pack(fill="x", padx=10, pady=5)

        # Ползунок длины пароля
        ttk.Label(settings_frame, text="Длина пароля:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.length_scale = ttk.Scale(settings_frame, from_=4, to=64, orient="horizontal",
                                      variable=self.password_length, command=self.update_length_label)
        self.length_scale.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.length_label = ttk.Label(settings_frame, text="12")
        self.length_label.grid(row=0, column=2, padx=5, pady=5)
        settings_frame.columnconfigure(1, weight=1)

        # Чекбоксы
        ttk.Checkbutton(settings_frame, text="Цифры (0-9)", variable=self.use_digits).grid(row=1, column=0, sticky="w", padx=5)
        ttk.Checkbutton(settings_frame, text="Буквы (A-Z, a-z)", variable=self.use_letters).grid(row=1, column=1, sticky="w", padx=5)
        ttk.Checkbutton(settings_frame, text="Спецсимволы (!@#$%^&*()_+-=[]{};:,.<>?/)", variable=self.use_symbols).grid(row=1, column=2, sticky="w", padx=5)

        # Кнопка генерации
        generate_btn = ttk.Button(settings_frame, text="Сгенерировать пароль", command=self.generate_password)
        generate_btn.grid(row=2, column=0, columnspan=3, pady=10)

        # Рамка для отображения пароля
        display_frame = ttk.LabelFrame(self.root, text="Сгенерированный пароль", padding=10)
        display_frame.pack(fill="x", padx=10, pady=5)

        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(display_frame, textvariable=self.password_var, font=("Courier", 12), state="readonly")
        self.password_entry.pack(fill="x", expand=True)

        # Таблица истории
        history_frame = ttk.LabelFrame(self.root, text="История паролей", padding=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Скроллы для таблицы
        scroll_y = ttk.Scrollbar(history_frame, orient="vertical")
        scroll_x = ttk.Scrollbar(history_frame, orient="horizontal")
        self.tree = ttk.Treeview(history_frame, columns=("password", "length", "types", "date"),
                                 show="headings", yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        # Определение колонок
        self.tree.heading("password", text="Пароль")
        self.tree.heading("length", text="Длина")
        self.tree.heading("types", text="Использованные символы")
        self.tree.heading("date", text="Дата/время")

        self.tree.column("password", width=200, minwidth=150)
        self.tree.column("length", width=60, anchor="center")
        self.tree.column("types", width=150)
        self.tree.column("date", width=150)

        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")

        # Кнопка очистки истории
        clear_btn = ttk.Button(self.root, text="Очистить историю", command=self.clear_history)
        clear_btn.pack(pady=5)

    def update_length_label(self, *args):
        self.length_label.config(text=str(int(self.password_length.get())))

    def generate_password(self):
        length = int(self.password_length.get())

        # Проверка длины
        if length < 4:
            messagebox.showerror("Ошибка", "Минимальная длина пароля: 4")
            return
        if length > 64:
            messagebox.showerror("Ошибка", "Максимальная длина пароля: 64")
            return

        # Формирование наборов символов
        char_pool = ""
        used_types = []
        if self.use_digits.get():
            char_pool += "0123456789"
            used_types.append("цифры")
        if self.use_letters.get():
            char_pool += "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
            used_types.append("буквы")
        if self.use_symbols.get():
            char_pool += "!@#$%^&*()_+-=[]{};:,.<>?/"
            used_types.append("спецсимволы")

        if not char_pool:
            messagebox.showerror("Ошибка", "Выберите хотя бы один тип символов")
            return

        # Гарантия: пароль содержит хотя бы один символ из каждого выбранного типа
        # Это улучшает качество генерации
        password_chars = []
        if self.use_digits.get():
            password_chars.append(random.choice("0123456789"))
        if self.use_letters.get():
            password_chars.append(random.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"))
        if self.use_symbols.get():
            password_chars.append(random.choice("!@#$%^&*()_+-=[]{};:,.<>?/"))

        # Заполняем остальные символы
        for _ in range(length - len(password_chars)):
            password_chars.append(random.choice(char_pool))

        # Перемешиваем массив, чтобы гарантийные символы не стояли только в начале
        random.shuffle(password_chars)
        password = "".join(password_chars)

        # Отображаем пароль
        self.password_var.set(password)

        # Сохраняем в историю
        self.add_to_history(password, length, used_types)

    def add_to_history(self, password, length, used_types):
        types_str = ", ".join(used_types)
        date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        record = {
            "password": password,
            "length": length,
            "types": types_str,
            "date": date_str
        }
        self.history.append(record)
        self.save_history()
        self.update_table()

    def update_table(self):
        # Очистить таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)
        # Заполнить заново
        for rec in self.history:
            self.tree.insert("", "end", values=(rec["password"], rec["length"], rec["types"], rec["date"]))

    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.history = []
        else:
            self.history = []

    def save_history(self):
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)

    def clear_history(self):
        if messagebox.askyesno("Подтверждение", "Вы действительно хотите очистить всю историю?"):
            self.history = []
            self.save_history()
            self.update_table()
            self.password_var.set("")

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()

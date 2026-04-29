import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import random
import string
from datetime import datetime


class RandomPasswordGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Password Generator - Генератор паролей")
        self.root.geometry("850x650")
        self.root.resizable(False, False)

        # Файл для хранения истории
        self.history_file = "password_history.json"
        self.history = self.load_history()

        # Настройки генерации
        self.password_length = tk.IntVar(value=12)
        self.use_uppercase = tk.BooleanVar(value=True)
        self.use_lowercase = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_special = tk.BooleanVar(value=True)

        # Создание интерфейса
        self.create_main_frame()
        self.create_settings_frame()
        self.create_password_display_frame()
        self.create_history_frame()

        # Обновление отображения истории
        self.refresh_history_display()

    def load_history(self):
        """Загрузка истории из JSON"""
        if os.path.exists(self.history_file):
            with open(self.history_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_history(self):
        """Сохранение истории в JSON"""
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=4, ensure_ascii=False)

    def create_main_frame(self):
        """Основной фрейм"""
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def create_settings_frame(self):
        """Фрейм с настройками генерации"""
        settings_frame = tk.LabelFrame(self.root, text="Настройки пароля", font=("Arial", 12, "bold"), padx=10, pady=10)
        settings_frame.pack(fill="x", padx=10, pady=5)

        # Ползунок длины пароля
        tk.Label(settings_frame, text="Длина пароля:", font=("Arial", 10)).grid(row=0, column=0, sticky="w", padx=5,
                                                                                pady=5)

        self.length_scale = tk.Scale(settings_frame, from_=4, to=32, orient="horizontal",
                                     variable=self.password_length, length=300,
                                     showvalue=True, tickinterval=4, resolution=1)
        self.length_scale.grid(row=0, column=1, padx=5, pady=5)

        self.length_label = tk.Label(settings_frame, text=f"{self.password_length.get()}", font=("Arial", 10, "bold"))
        self.length_label.grid(row=0, column=2, padx=5, pady=5)
        self.length_scale.configure(command=lambda x: self.length_label.config(text=str(int(float(x)))))

        # Чекбоксы
        checkbox_frame = tk.Frame(settings_frame)
        checkbox_frame.grid(row=1, column=0, columnspan=3, pady=10)

        tk.Checkbutton(checkbox_frame, text="Заглавные буквы (A-Z)", variable=self.use_uppercase,
                       font=("Arial", 10)).pack(side="left", padx=10)
        tk.Checkbutton(checkbox_frame, text="Строчные буквы (a-z)", variable=self.use_lowercase,
                       font=("Arial", 10)).pack(side="left", padx=10)
        tk.Checkbutton(checkbox_frame, text="Цифры (0-9)", variable=self.use_digits,
                       font=("Arial", 10)).pack(side="left", padx=10)
        tk.Checkbutton(checkbox_frame, text="Спецсимволы (!@#$%^&*)", variable=self.use_special,
                       font=("Arial", 10)).pack(side="left", padx=10)

        # Кнопка генерации
        self.generate_btn = tk.Button(settings_frame, text="🔐 Сгенерировать пароль",
                                      command=self.generate_password,
                                      bg="#2c3e50", fg="white", font=("Arial", 12, "bold"),
                                      width=25, height=1)
        self.generate_btn.grid(row=2, column=0, columnspan=3, pady=10)

    def create_password_display_frame(self):
        """Фрейм для отображения сгенерированного пароля"""
        display_frame = tk.LabelFrame(self.root, text="Сгенерированный пароль", font=("Arial", 12, "bold"), padx=10,
                                      pady=10)
        display_frame.pack(fill="x", padx=10, pady=5)

        self.password_var = tk.StringVar(value="Нажмите кнопку для генерации")
        self.password_entry = tk.Entry(display_frame, textvariable=self.password_var, font=("Courier", 14, "bold"),
                                       state="readonly", justify="center", readonlybackground="white")
        self.password_entry.pack(fill="x", padx=10, pady=10)

        # Кнопка копирования
        btn_frame = tk.Frame(display_frame)
        btn_frame.pack(pady=5)

        self.copy_btn = tk.Button(btn_frame, text="📋 Копировать в буфер обмена",
                                  command=self.copy_to_clipboard,
                                  bg="#3498db", fg="white", font=("Arial", 10))
        self.copy_btn.pack(side="left", padx=5)

    def create_history_frame(self):
        """Фрейм для отображения истории"""
        history_frame = tk.LabelFrame(self.root, text="История паролей", font=("Arial", 12, "bold"), padx=10, pady=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Создание таблицы
        columns = ("Время", "Пароль", "Длина", "Настройки")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=10)

        self.history_tree.heading("Время", text="Время создания")
        self.history_tree.heading("Пароль", text="Пароль")
        self.history_tree.heading("Длина", text="Длина")
        self.history_tree.heading("Настройки", text="Использованные символы")

        self.history_tree.column("Время", width=140)
        self.history_tree.column("Пароль", width=200)
        self.history_tree.column("Длина", width=60)
        self.history_tree.column("Настройки", width=200)

        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)

        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопки управления историей
        btn_frame = tk.Frame(history_frame)
        btn_frame.pack(fill="x", pady=5)

        self.clear_history_btn = tk.Button(btn_frame, text="🗑 Очистить историю",
                                           command=self.clear_history,
                                           bg="#e74c3c", fg="white", font=("Arial", 9))
        self.clear_history_btn.pack(side="left", padx=5)

        self.copy_selected_btn = tk.Button(btn_frame, text="📋 Копировать выбранный пароль",
                                           command=self.copy_selected_password,
                                           bg="#27ae60", fg="white", font=("Arial", 9))
        self.copy_selected_btn.pack(side="left", padx=5)

    def get_character_set(self):
        """Получение набора символов на основе выбранных опций"""
        characters = ""

        if self.use_uppercase.get():
            characters += string.ascii_uppercase
        if self.use_lowercase.get():
            characters += string.ascii_lowercase
        if self.use_digits.get():
            characters += string.digits
        if self.use_special.get():
            characters += "!@#$%^&*()_+-=[]{}|;:,.<>?"

        return characters

    def get_settings_summary(self):
        """Получение краткого описания настроек"""
        settings = []
        if self.use_uppercase.get():
            settings.append("A-Z")
        if self.use_lowercase.get():
            settings.append("a-z")
        if self.use_digits.get():
            settings.append("0-9")
        if self.use_special.get():
            settings.append("!@#$%")
        return "+".join(settings) if settings else "нет символов"

    def generate_password(self):
        """Генерация пароля"""
        length = self.password_length.get()
        characters = self.get_character_set()

        # Проверка корректности
        if not characters:
            messagebox.showerror("Ошибка", "Выберите хотя бы один тип символов!")
            return

        if length < 4:
            messagebox.showerror("Ошибка", "Минимальная длина пароля - 4 символа!")
            return

        if length > 32:
            messagebox.showerror("Ошибка", "Максимальная длина пароля - 32 символа!")
            return

        # Генерация пароля
        password = ''.join(random.choice(characters) for _ in range(length))

        # Отображение пароля
        self.password_var.set(password)

        # Сохранение в историю
        history_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "password": password,
            "length": length,
            "settings": self.get_settings_summary()
        }
        self.history.append(history_entry)
        self.save_history()

        # Обновление таблицы
        self.refresh_history_display()

        # Уведомление
        messagebox.showinfo("Успех", "Пароль сгенерирован и сохранён в истории!")

    def refresh_history_display(self):
        """Обновление отображения истории"""
        # Очистка таблицы
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        # Отображение записей (от новых к старым)
        for entry in reversed(self.history):
            # Скрываем пароль для безопасности (показываем только первые 4 символа и звёздочки)
            password_display = entry['password'][:4] + "*" * (len(entry['password']) - 4) if len(
                entry['password']) > 4 else "***"

            self.history_tree.insert("", "end", values=(
                entry['timestamp'],
                password_display,
                entry['length'],
                entry['settings']
            ))
            # Сохраняем полный пароль в тег для возможности копирования
            last_item = self.history_tree.get_children()[-1]
            self.history_tree.set(last_item, "Пароль", password_display)
            # Сохраняем полный пароль как атрибут
            self.history_tree.item(last_item, tags=(entry['password'],))

    def copy_to_clipboard(self):
        """Копирование текущего пароля в буфер обмена"""
        password = self.password_var.get()
        if password and password != "Нажмите кнопку для генерации":
            self.root.clipboard_clear()
            self.root.clipboard_append(password)
            messagebox.showinfo("Успех", "Пароль скопирован в буфер обмена!")
        else:
            messagebox.showerror("Ошибка", "Сначала сгенерируйте пароль!")

    def copy_selected_password(self):
        """Копирование выбранного из истории пароля"""
        selected = self.history_tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите пароль из истории!")
            return

        # Получаем полный пароль из тега
        full_password = self.history_tree.item(selected[0], "tags")[0]

        self.root.clipboard_clear()
        self.root.clipboard_append(full_password)
        messagebox.showinfo("Успех", "Пароль из истории скопирован в буфер обмена!")

    def clear_history(self):
        """Очистка истории"""
        if not self.history:
            messagebox.showinfo("Информация", "История уже пуста.")
            return

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю паролей?"):
            self.history = []
            self.save_history()
            self.refresh_history_display()
            messagebox.showinfo("Успех", "История очищена!")


if __name__ == "__main__":
    root = tk.Tk()
    app = RandomPasswordGenerator(root)
    root.mainloop()
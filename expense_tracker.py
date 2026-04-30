import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

DATA_FILE = "expenses.json"

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("900x650")
        self.root.resizable(True, True)

        # Данные
        self.expenses = []
        self.categories = ["Еда", "Транспорт", "Развлечения", "Здоровье", "Одежда", "Другое"]

        # Загрузка данных
        self.load_data()

        # Создание GUI
        self.create_widgets()

        # Отображение всех данных
        self.refresh_table()

    def create_widgets(self):
        # Фрейм ввода
        input_frame = ttk.LabelFrame(self.root, text="Добавить расход", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Сумма
        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.amount_entry = ttk.Entry(input_frame, width=15)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # Категория
        ttk.Label(input_frame, text="Категория:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.category_combo = ttk.Combobox(input_frame, values=self.categories, width=15, state="readonly")
        self.category_combo.set(self.categories[0])
        self.category_combo.grid(row=0, column=3, padx=5, pady=5, sticky="w")

        # Дата
        ttk.Label(input_frame, text="Дата (ДД.ММ.ГГГГ):").grid(row=0, column=4, padx=5, pady=5, sticky="e")
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.date_entry.insert(0, datetime.now().strftime("%d.%m.%Y"))
        self.date_entry.grid(row=0, column=5, padx=5, pady=5, sticky="w")

        # Кнопка Добавить
        add_button = ttk.Button(input_frame, text="Добавить расход", command=self.add_expense)
        add_button.grid(row=0, column=6, padx=10, pady=5)

        # Фрейм фильтров
        filter_frame = ttk.LabelFrame(self.root, text="Фильтры", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        # Фильтр по категории
        ttk.Label(filter_frame, text="Категория:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.filter_category = ttk.Combobox(filter_frame, values=["Все"] + self.categories, width=15, state="readonly")
        self.filter_category.set("Все")
        self.filter_category.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # Фильтр по дате С
        ttk.Label(filter_frame, text="Дата с:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.filter_date_from = ttk.Entry(filter_frame, width=15)
        self.filter_date_from.grid(row=0, column=3, padx=5, pady=5, sticky="w")

        # Фильтр по дате ПО
        ttk.Label(filter_frame, text="Дата по:").grid(row=0, column=4, padx=5, pady=5, sticky="e")
        self.filter_date_to = ttk.Entry(filter_frame, width=15)
        self.filter_date_to.insert(0, datetime.now().strftime("%d.%m.%Y"))
        self.filter_date_to.grid(row=0, column=5, padx=5, pady=5, sticky="w")

        # Кнопка Применить фильтр
        filter_button = ttk.Button(filter_frame, text="Применить фильтр", command=self.refresh_table)
        filter_button.grid(row=0, column=6, padx=10, pady=5)

        # Кнопка Сбросить фильтры
        reset_button = ttk.Button(filter_frame, text="Сбросить", command=self.reset_filters)
        reset_button.grid(row=0, column=7, padx=5, pady=5)

        # Таблица
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("id", "amount", "category", "date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("id", text="ID")
        self.tree.heading("amount", text="Сумма")
        self.tree.heading("category", text="Категория")
        self.tree.heading("date", text="Дата")
        
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("amount", width=100, anchor="center")
        self.tree.column("category", width=150, anchor="center")
        self.tree.column("date", width=150, anchor="center")

        # Скроллбар
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопка Удалить
        delete_button = ttk.Button(self.root, text="Удалить выбранный расход", command=self.delete_expense)
        delete_button.pack(pady=5)

        # Фрейм итогов
        summary_frame = ttk.Frame(self.root)
        summary_frame.pack(fill="x", padx=10, pady=5)

        self.summary_label = ttk.Label(summary_frame, text="Общая сумма: 0.00", font=("Arial", 12, "bold"))
        self.summary_label.pack()

    def validate_input(self, amount_str, date_str):
        """Проверка корректности ввода"""
        # Проверка суммы
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
                return False
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть числом!")
            return False

        # Проверка даты
        try:
            datetime.strptime(date_str, "%d.%m.%Y")
        except ValueError:
            messagebox.showerror("Ошибка", "Дата должна быть в формате ДД.ММ.ГГГГ!")
            return False

        return True

    def add_expense(self):
        """Добавление нового расхода"""
        amount_str = self.amount_entry.get().strip()
        category = self.category_combo.get()
        date_str = self.date_entry.get().strip()

        if not self.validate_input(amount_str, date_str):
            return

        amount = float(amount_str)

        # Создание записи
        expense = {
            "id": len(self.expenses) + 1,
            "amount": amount,
            "category": category,
            "date": date_str
        }

        self.expenses.append(expense)
        self.save_data()
        self.refresh_table()
        
        # Очистка поля суммы
        self.amount_entry.delete(0, tk.END)
        
        messagebox.showinfo("Успех", "Расход успешно добавлен!")

    def delete_expense(self):
        """Удаление выбранного расхода"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите расход для удаления!")
            return

        # Получение ID выбранного расхода
        item = self.tree.item(selected[0])
        expense_id = item['values'][0]

        # Удаление из списка
        self.expenses = [e for e in self.expenses if e['id'] != expense_id]
        
        # Пересчет ID
        for i, expense in enumerate(self.expenses):
            expense['id'] = i + 1

        self.save_data()
        self.refresh_table()
        messagebox.showinfo("Успех", "Расход удален!")

    def get_filtered_expenses(self):
        """Получение отфильтрованных расходов"""
        filtered = self.expenses.copy()

        # Фильтр по категории
        selected_category = self.filter_category.get()
        if selected_category != "Все":
            filtered = [e for e in filtered if e['category'] == selected_category]

        # Фильтр по дате
        date_from = self.filter_date_from.get().strip()
        date_to = self.filter_date_to.get().strip()

        if date_from:
            try:
                date_from_obj = datetime.strptime(date_from, "%d.%m.%Y")
                filtered = [e for e in filtered if datetime.strptime(e['date'], "%d.%m.%Y") >= date_from_obj]
            except ValueError:
                pass

        if date_to:
            try:
                date_to_obj = datetime.strptime(date_to, "%d.%m.%Y")
                filtered = [e for e in filtered if datetime.strptime(e['date'], "%d.%m.%Y") <= date_to_obj]
            except ValueError:
                pass

        return filtered

    def refresh_table(self):
        """Обновление таблицы"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Получение отфильтрованных данных
        filtered_expenses = self.get_filtered_expenses()

        # Заполнение таблицы
        total = 0
        for expense in filtered_expenses:
            self.tree.insert("", "end", values=(
                expense['id'],
                f"{expense['amount']:.2f}",
                expense['category'],
                expense['date']
            ))
            total += expense['amount']

        # Обновление суммы
        self.summary_label.config(text=f"Общая сумма (отфильтрованная): {total:.2f}")

    def reset_filters(self):
        """Сброс фильтров"""
        self.filter_category.set("Все")
        self.filter_date_from.delete(0, tk.END)
        self.filter_date_to.delete(0, tk.END)
        self.filter_date_to.insert(0, datetime.now().strftime("%d.%m.%Y"))
        self.refresh_table()

    def save_data(self):
        """Сохранение данных в JSON"""
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as file:
                json.dump(self.expenses, file, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить данные: {e}")

    def load_data(self):
        """Загрузка данных из JSON"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as file:
                    self.expenses = json.load(file)
            except Exception as e:
                messagebox.showerror("Ошибка загрузки", f"Не удалось загрузить данные: {e}")
                self.expenses = []

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()

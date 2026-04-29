import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
import requests


class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.geometry("600x400")

        # API ключ (зарегистрируйтесь на exchangerate-api.com чтобы получить свой)
        self.api_key = "YOUR_API_KEY"
        self.base_url = "https://v6.exchangerate-api.com/v6/"

        # История конвертаций
        self.history_file = "conversion_history.json"
        self.history = self.load_history()

        # Валюта по умолчанию
        self.currencies = ["USD", "EUR", "GBP", "JPY", "CAD", "AUD", "CNY", "RUB"]
        self.from_currency = tk.StringVar(value="USD")
        self.to_currency = tk.StringVar(value="EUR")
        self.amount = tk.StringVar()

        # Создание интерфейса
        self.create_widgets()

    def create_widgets(self):
        # Верхний фрейм для ввода данных
        input_frame = ttk.LabelFrame(self.root, text="Конвертер валют", padding=10)
        input_frame.pack(pady=10, padx=10, fill="x")

        # Выбор валюты "из"
        ttk.Label(input_frame, text="Из:").grid(row=0, column=0, padx=5, pady=5)
        from_combobox = ttk.Combobox(input_frame, textvariable=self.from_currency,
                                     values=self.currencies, state="readonly")
        from_combobox.grid(row=0, column=1, padx=5, pady=5)

        # Выбор валюты "в"
        ttk.Label(input_frame, text="В:").grid(row=0, column=2, padx=5, pady=5)
        to_combobox = ttk.Combobox(input_frame, textvariable=self.to_currency,
                                   values=self.currencies, state="readonly")
        to_combobox.grid(row=0, column=3, padx=5, pady=5)

        # Ввод суммы
        ttk.Label(input_frame, text="Сумма:").grid(row=1, column=0, padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.amount).grid(row=1, column=1, padx=5, pady=5)

        # Кнопка конвертации
        ttk.Button(input_frame, text="Конвертировать", command=self.convert).grid(row=1, column=2, columnspan=2, pady=5)

        # Результат
        self.result_label = ttk.Label(self.root, text="", font=('Arial', 12))
        self.result_label.pack(pady=10)

        # История конвертаций
        history_frame = ttk.LabelFrame(self.root, text="История конвертаций", padding=10)
        history_frame.pack(pady=10, padx=10, fill="both", expand=True)

        # Таблица истории
        self.history_tree = ttk.Treeview(history_frame, columns=("date", "from", "to", "amount", "result"),
                                         show="headings", height=5)
        self.history_tree.heading("date", text="Дата")
        self.history_tree.heading("from", text="Из")
        self.history_tree.heading("to", text="В")
        self.history_tree.heading("amount", text="Сумма")
        self.history_tree.heading("result", text="Результат")

        self.history_tree.column("date", width=100)
        self.history_tree.column("from", width=50)
        self.history_tree.column("to", width=50)
        self.history_tree.column("amount", width=100)
        self.history_tree.column("result", width=150)

        self.history_tree.pack(fill="both", expand=True)

        # Обновить историю при запуске
        self.update_history()

    def get_exchange_rate(self, from_curr, to_curr):
        url = f"{self.base_url}{self.api_key}/pair/{from_curr}/{to_curr}"
        try:
            response = requests.get(url)
            data = response.json()
            if data.get("result") == "success":
                return data.get("conversion_rate")
            else:
                messagebox.showerror("Ошибка", f"Не удалось получить курс: {data.get('error-type', 'Unknown error')}")
                return None
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка соединения: {str(e)}")
            return None

    def convert(self):
        try:
            amount = float(self.amount.get())
            if amount <= 0:
                raise ValueError("Сумма должна быть положительной")

            from_curr = self.from_currency.get()
            to_curr = self.to_currency.get()

            rate = self.get_exchange_rate(from_curr, to_curr)
            if rate is not None:
                result = round(amount * rate, 2)
                self.result_label.config(text=f"{amount} {from_curr} = {result} {to_curr} (курс: {rate})")

                # Добавить в историю
                self.add_to_history(from_curr, to_curr, amount, result)

        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))

    def add_to_history(self, from_curr, to_curr, amount, result):
        from datetime import datetime
        entry = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "from": from_curr,
            "to": to_curr,
            "amount": amount,
            "result": result
        }
        self.history.append(entry)
        self.save_history()
        self.update_history()

    def update_history(self):
        # Очистить текущее содержимое
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        # Добавить записи из истории
        for entry in self.history[-10:]:  # Показываем последние 10 записей
            self.history_tree.insert("", "end", values=(
                entry["date"],
                entry["from"],
                entry["to"],
                f"{entry['amount']} {entry['from']}",
                f"{entry['result']} {entry['to']}"
            ))

    def save_history(self):
        try:
            with open(self.history_file, "w") as f:
                json.dump(self.history, f)
        except Exception as e:
            print(f"Ошибка сохранения истории: {str(e)}")

    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r") as f:
                    return json.load(f)
            except Exception:
                return []
        return []


if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import csv

DATA_FILE = "devices.json"
EXPORT_FILE = "devices_export.csv"

DEMO_DATA = [
    {"name": "PC-01", "type": "Компьютер", "cabinet": "Кабинет 101", "status": "Работает", "responsible": "Иванов А.А."},
    {"name": "PC-02", "type": "Компьютер", "cabinet": "Кабинет 101", "status": "В ремонте", "responsible": "Иванов А.А."},
    {"name": "PC-03", "type": "Компьютер", "cabinet": "Кабинет 203", "status": "Работает", "responsible": "Петрова О.В."},
    {"name": "Printer-01", "type": "Принтер", "cabinet": "Учительская", "status": "Работает", "responsible": "Секретарь"},
    {"name": "Printer-02", "type": "Принтер", "cabinet": "Кабинет директора", "status": "Списано", "responsible": "Администрация"},
    {"name": "Laptop-01", "type": "Ноутбук", "cabinet": "Мобильный класс", "status": "Работает", "responsible": "Учитель информатики"}
]

class TechAccountingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Учёт компьютерной техники школы")
        self.root.geometry("950x560")
        self.root.resizable(False, False)

        self.devices = []
        self.load_data()
        self.create_ui()
        self.update_table()

    def create_ui(self):
        header = ttk.Label(self.root, text="Система учёта компьютерной техники", font=("Segoe UI", 14, "bold"))
        header.pack(pady=10)

        top = ttk.Frame(self.root)
        top.pack(fill="x", padx=15)

        ttk.Label(top, text="Поиск по кабинету:").pack(side="left")
        self.search_entry = ttk.Entry(top, width=30)
        self.search_entry.pack(side="left", padx=5)

        ttk.Button(top, text="Найти", command=self.search).pack(side="left")
        ttk.Button(top, text="Сброс", command=self.reset_search).pack(side="left", padx=5)
        ttk.Button(top, text="Выгрузить в Excel", command=self.export_excel).pack(side="right")

        columns = ("name", "type", "cabinet", "status", "responsible")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=18)
        headings = ["Название", "Тип", "Кабинет", "Статус", "Ответственный"]
        for col, head in zip(columns, headings):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=180, anchor="center")
        self.tree.pack(padx=15, pady=10)

        btns = ttk.Frame(self.root)
        btns.pack(pady=5)

        ttk.Button(btns, text="Добавить", command=self.add_device).pack(side="left", padx=5)
        ttk.Button(btns, text="Редактировать", command=self.edit_device).pack(side="left", padx=5)
        ttk.Button(btns, text="Удалить", command=self.delete_device).pack(side="left", padx=5)

    # Data handling
    def load_data(self):
        if not os.path.exists(DATA_FILE):
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(DEMO_DATA, f, ensure_ascii=False, indent=4)
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            self.devices = json.load(f)

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.devices, f, ensure_ascii=False, indent=4)

    # Table handling
    def update_table(self, data=None):
        self.tree.delete(*self.tree.get_children())
        data = data if data is not None else self.devices
        for d in data:
            self.tree.insert("", "end", values=(d["name"], d["type"], d["cabinet"], d["status"], d["responsible"]))

    # CRUD
    def add_device(self):
        DeviceWindow(self, "Добавить устройство")

    def edit_device(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите устройство")
            return
        index = self.tree.index(selected[0])
        DeviceWindow(self, "Редактировать устройство", index)

    def delete_device(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите устройство")
            return
        index = self.tree.index(selected[0])
        del self.devices[index]
        self.save_data()
        self.update_table()

    # Search
    def search(self):
        query = self.search_entry.get().lower()
        filtered = [d for d in self.devices if query in d["cabinet"].lower()]
        self.update_table(filtered)

    def reset_search(self):
        self.search_entry.delete(0, tk.END)
        self.update_table()

    # Export
    def export_excel(self):
        with open(EXPORT_FILE, "w", newline="", encoding="utf-8-sig") as f:  # <- utf-8-sig для Excel
            writer = csv.writer(f)
            writer.writerow(["Название", "Тип", "Кабинет", "Статус", "Ответственный"])
            for d in self.devices:
                writer.writerow(d.values())
        messagebox.showinfo("Готово", f"Данные выгружены в файл:\n{EXPORT_FILE}")


class DeviceWindow:
    def __init__(self, app, title, index=None):
        self.app = app
        self.index = index
        self.win = tk.Toplevel()
        self.win.title(title)
        self.win.geometry("420x300")
        self.win.resizable(False, False)

        fields = ["Название", "Тип", "Кабинет", "Статус", "Ответственный"]
        self.inputs = {}
        for i, field in enumerate(fields):
            ttk.Label(self.win, text=field).grid(row=i, column=0, padx=10, pady=6, sticky="w")
            if field == "Статус":
                cb = ttk.Combobox(self.win, values=["Работает", "В ремонте", "Списано"], state="readonly")
                cb.grid(row=i, column=1)
                self.inputs[field] = cb
            else:
                e = ttk.Entry(self.win)
                e.grid(row=i, column=1)
                self.inputs[field] = e

        if index is not None:
            d = self.app.devices[index]
            for k, v in zip(fields, d.values()):
                self.inputs[k].insert(0, v) if k != "Статус" else self.inputs[k].set(v)

        ttk.Button(self.win, text="Сохранить", command=self.save).grid(row=6, columnspan=2, pady=15)

    def save(self):
        device = {k: v.get() for k, v in self.inputs.items()}
        if "" in device.values():
            messagebox.showwarning("Ошибка", "Заполните все поля")
            return
        if self.index is None:
            self.app.devices.append(device)
        else:
            self.app.devices[self.index] = device
        self.app.save_data()
        self.app.update_table()
        self.win.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    TechAccountingApp(root)
    root.mainloop()

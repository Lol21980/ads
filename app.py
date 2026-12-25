from __future__ import annotations

import json
import os
import queue
import threading
import tkinter as tk
from tkinter import ttk

from .client import ApiClient, ApiError


class App(tk.Tk):
    def __init__(self, client: ApiClient | None = None):
        super().__init__()
        self.title("ЛР4 — Анализ населения")
        self.geometry("840x640")
        self.minsize(760, 560)
        self.client = client or ApiClient(os.getenv("API_URL", "http://127.0.0.1:8000"))
        self.results: queue.Queue = queue.Queue()
        self.buttons: list[ttk.Button] = []
        self._build()
        self.after(100, self.poll)

    def _build(self):
        style = ttk.Style(self)
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"))
        style.configure("Hint.TLabel", foreground="#4b5563")
        outer = ttk.Frame(self, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Population Analytics", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text=f"REST API: {self.client.base_url}", style="Hint.TLabel").pack(anchor="w", pady=(0, 12))

        form = ttk.LabelFrame(outer, text="Данные запроса", padding=12)
        form.pack(fill="x")
        fields = [
            ("Код страны", "country_code", "SWE"),
            ("Регион", "region", "Europe & Central Asia"),
            ("Год", "year", "2024"),
            ("Название страны", "country_name", "Sweden"),
            ("Описание", "description", "Northern Europe country"),
        ]
        self.entries = {}
        for row, (label, key, value) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=(0, 12), pady=4)
            entry = ttk.Entry(form)
            entry.insert(0, value)
            entry.grid(row=row, column=1, sticky="ew", pady=4)
            self.entries[key] = entry
        form.columnconfigure(1, weight=1)

        group_line = ttk.Frame(outer)
        group_line.pack(fill="x", pady=(12, 8))
        ttk.Label(group_line, text="Группа для статистики:").pack(side="left")
        self.group = ttk.Entry(group_line)
        self.group.insert(0, "Europe & Central Asia")
        self.group.pack(side="left", fill="x", expand=True, padx=8)

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=(0, 10))
        for text, command in [
            ("Проверить сервер", lambda: self.start(self.client.health)),
            ("Статистика группы", lambda: self.start(self.client.group_stats, self.group.get().strip())),
            ("Топ-5 признаков", lambda: self.start(self.client.top_features, 5)),
            ("Получить прогноз", self.on_predict),
        ]:
            button = ttk.Button(actions, text=text, command=command)
            button.pack(side="left", padx=(0, 8))
            self.buttons.append(button)

        result_box = ttk.LabelFrame(outer, text="Ответ сервиса", padding=8)
        result_box.pack(fill="both", expand=True)
        self.output = tk.Text(result_box, wrap="word", font=("Consolas", 10), bg="#f8fafc", relief="flat")
        self.output.pack(fill="both", expand=True)
        self.output.insert("1.0", "Нажмите кнопку, чтобы отправить запрос.")
        self.status = ttk.Label(outer, text="Готово", anchor="w")
        self.status.pack(fill="x", pady=(8, 0))

    def on_predict(self):
        try:
            year = int(self.entries["year"].get())
        except ValueError:
            self.show_error("Поле «Год» должно содержать целое число.")
            return
        data = {key: entry.get().strip() for key, entry in self.entries.items()}
        data["year"] = year
        self.start(self.client.predict, data)

    def start(self, call, *args):
        for button in self.buttons:
            button.state(["disabled"])
        self.status.config(text="Запрос отправлен…")
        threading.Thread(target=self.run, args=(call, args), daemon=True).start()

    def run(self, call, args):
        try:
            self.results.put(("ok", call(*args)))
        except ApiError as error:
            self.results.put(("error", str(error)))
        except Exception as error:
            self.results.put(("error", f"Неожиданная ошибка: {error}"))

    def poll(self):
        while not self.results.empty():
            kind, payload = self.results.get()
            for button in self.buttons:
                button.state(["!disabled"])
            if kind == "ok":
                self.output.delete("1.0", "end")
                self.output.insert("1.0", json.dumps(payload, ensure_ascii=False, indent=2))
                self.status.config(text="Ответ получен")
            else:
                self.show_error(payload)
        self.after(100, self.poll)

    def show_error(self, message: str):
        self.output.delete("1.0", "end")
        self.output.insert("1.0", message)
        self.status.config(text="Ошибка — проверьте сообщение выше")


def main():
    App().mainloop()


if __name__ == "__main__":
    main()

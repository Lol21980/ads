"""Small HTTP client. Start the API before opening this window."""
import json
import queue
import threading
import tkinter as tk
from tkinter import ttk
from urllib.request import Request, urlopen
from urllib.parse import quote

BASE = "http://127.0.0.1:8000"

def main():
    root = tk.Tk()
    root.title("Анализ населения")
    root.geometry("720x500")
    box = ttk.Frame(root, padding=16)
    box.pack(fill="both", expand=True)
    ttk.Label(box, text="Прогноз численности населения", font=("Arial", 16)).pack(anchor="w")
    fields = {}
    form = ttk.Frame(box)
    form.pack(fill="x", pady=12)
    for i, (label, key, default) in enumerate([
        ("Код страны", "code", "SWE"), ("Последний известный год", "origin", "2019"),
        ("Горизонт, лет", "horizon", "5"), ("Регион", "region", "Europe & Central Asia")]):
        ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", padx=8, pady=3)
        fields[key] = tk.StringVar(value=default)
        ttk.Entry(form, textvariable=fields[key]).grid(row=i, column=1, sticky="ew")
    form.columnconfigure(1, weight=1)
    output = tk.Text(box, height=12, wrap="word")
    output.pack(side="bottom", fill="both", expand=True, pady=8)
    output.insert("1.0", "Выберите действие. Для проверки Швеции используйте 2019 и 5 лет.")
    messages = queue.Queue()
    actions = ttk.Frame(box)
    actions.pack(fill="x")
    buttons = []

    def send(path, payload=None):
        for b in buttons:
            b.state(["disabled"])
        def worker():
            try:
                body = None if payload is None else json.dumps(payload).encode()
                req = Request(BASE+path, data=body, headers={"Content-Type": "application/json"})
                with urlopen(req, timeout=8) as response:
                    messages.put(json.dumps(json.load(response), ensure_ascii=False, indent=2))
            except Exception as exc:
                messages.put(f"Ошибка запроса: {exc}")
        threading.Thread(target=worker, daemon=True).start()

    def predict():
        try:
            payload = {"country_code": fields["code"].get().strip(),
                       "origin": int(fields["origin"].get()),
                       "horizon": int(fields["horizon"].get())}
        except ValueError:
            output.delete("1.0", "end")
            output.insert("1.0", "Год и горизонт должны быть целыми числами.")
            return
        send("/predict", payload)
    for label, fn in [
        ("Прогноз", predict), ("Сервер", lambda: send("/health")),
        ("Регион", lambda: send("/groups/"+quote(fields["region"].get(), safe="")+"/stats")),
        ("Входные данные", lambda: send("/features/inputs"))]:
        b = ttk.Button(actions, text=label, command=fn)
        b.pack(side="left", padx=3)
        buttons.append(b)

    def poll():
        try:
            message = messages.get_nowait()
            output.delete("1.0", "end")
            output.insert("1.0", message)
            for b in buttons:
                b.state(["!disabled"])
        except queue.Empty:
            pass
        root.after(100, poll)
    poll()
    root.mainloop()

if __name__ == "__main__":
    main()

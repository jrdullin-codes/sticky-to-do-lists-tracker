import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog

try:  # sharp text on Windows
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except (ImportError, AttributeError, OSError):
    pass

FILE = Path(__file__).with_name("tasks_default.json")
BG, CARD, TEXT, GREY, GREEN = "#151618", "#1f2023", "#ffffff", "#8b8d91", "#27b347"
FONT = "Segoe UI"


def load():
    if FILE.exists():
        return json.loads(FILE.read_text(encoding="utf-8"))
    return []


def save():
    FILE.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def px(number):
    return int(number * scale)


def button(x, y, text, command, anchor="w", size=10):
    item = canvas.create_text(x, y, text=text, anchor=anchor, fill=TEXT, font=(FONT, size))
    canvas.tag_bind(item, "<Button-1>", lambda e: command())


def draw(event=None):
    canvas.delete("all")
    width = canvas.winfo_width()
    button(px(18), px(22), "+ Task", add_task, size=12)
    button(width - px(165), px(22), ("☑" if mini else "☐") + " Mini", toggle_mini)
    button(width - px(20), px(22), ("☑" if on_top else "☐") + " Pin on top", toggle_top, "e")

    shown = list(enumerate(tasks))
    if mini:  # only the next unfinished task
        shown = [(i, t) for i, t in shown if not t["done"]][:1]

    y = px(48)
    for i, task in shown:
        done = task["done"]
        label = canvas.create_text(
            px(56), y + px(12), text=task["name"], anchor="nw", width=max(px(100), width - px(100)),
            fill=GREY if done else TEXT, font=(FONT, 11, "overstrike" if done else "bold"))
        bottom = canvas.bbox(label)[3] + px(12)
        card = canvas.create_rectangle(px(10), y, width - px(10), bottom, fill=CARD, outline="")
        canvas.tag_lower(card)

        middle = (y + bottom) // 2
        tag = f"box{i}"
        canvas.create_rectangle(px(22), middle - px(10), px(42), middle + px(10), width=2,
                                fill=GREEN if done else CARD,
                                outline=GREEN if done else GREY, tags=tag)
        if done:
            canvas.create_text(px(32), middle, text="✓", fill=TEXT, font=(FONT, 10, "bold"), tags=tag)
        canvas.tag_bind(tag, "<Button-1>", lambda e, n=i: toggle_done(n))
        button(width - px(24), middle, "✕", lambda n=i: delete_task(n), "e")
        y = bottom + px(8)

    canvas.config(scrollregion=(0, 0, width, max(y, canvas.winfo_height())))


def add_task():
    name = simpledialog.askstring("New task", "What do you need to do?", parent=window)
    if name and name.strip():
        tasks.append({"name": name.strip(), "done": False})
        save()
        draw()


def toggle_done(n):
    tasks[n]["done"] = not tasks[n]["done"]
    save()
    draw()


def delete_task(n):
    if messagebox.askyesno("Delete task", f"Delete '{tasks[n]['name']}'?", parent=window):
        del tasks[n]
        save()
        draw()


def toggle_mini():
    global mini, full_size
    mini = not mini
    if mini:
        full_size = window.geometry().split("+")[0]
        window.geometry(f"{window.winfo_width()}x{px(105)}")
        canvas.yview_moveto(0)
    else:
        window.geometry(full_size)
    draw()


def toggle_top():
    global on_top
    on_top = not on_top
    window.attributes("-topmost", on_top)
    draw()


window = tk.Tk()
window.title("To-Do List")
scale = window.winfo_fpixels("1i") / 96
window.geometry(f"{px(350)}x{px(360)}")
window.minsize(px(320), px(90))
tasks = load()
on_top, mini, full_size = False, False, ""
canvas = tk.Canvas(window, bg=BG, highlightthickness=0)
canvas.pack(fill="both", expand=True)
canvas.bind("<Configure>", draw)
canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-e.delta // 120, "units"))
window.mainloop()
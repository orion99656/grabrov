import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import calendar
import re

PASSWORD = "1234"
DATA_FILE = "teacher_data.json"
YEAR = 2026
GREEN_COLOR = "#4CAF50"
BLUE_COLOR = "#2196F3"
RED_COLOR = "#f44336"
BG_COLOR = "#ffffff"
FONT_TITLE = ("Arial", 22, "bold")
FONT_LARGE = ("Arial", 14)
FONT_SMALL = ("Arial", 12)

MONTH_NAMES_RU = [
    "", "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
    "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
]


class TeacherTimeTracker:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Учёт рабочего времени педагога")
        self.root.state('zoomed')
        self.root.minsize(1150, 780)
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(True, True)

        self.fio = None
        self.current_year = 2026
        self.current_month = 5
        self.user_data = {}
        self.all_data = {}
        self.selected_day = None

        self.load_all_data()

        self.login_frame = None
        self.menu_frame = None
        self.monthly_frame = None
        self.yearly_frame = None
        self.calendar_frame = None
        self.input_frame = None
        self.stats_frame = None
        self.day_buttons = {}

        self.main_entry = None
        self.paid_entry = None

        self.create_login_screen()

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def load_all_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.all_data = json.load(f)
            except Exception:
                self.all_data = {}
        else:
            self.all_data = {}

    def save_all_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.all_data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить файл:\n{e}")

    def get_current_month_key(self):
        return f"{self.current_year}-{self.current_month:02d}"

    def load_user_data(self):
        month_key = self.get_current_month_key()
        if self.fio not in self.all_data:
            self.all_data[self.fio] = {}
        if month_key not in self.all_data[self.fio]:
            self.all_data[self.fio][month_key] = {}
        self.user_data = self.all_data[self.fio][month_key]

    def add_hours(self, day: int, main_hours: float, paid_hours: float):
        if day not in self.user_data:
            self.user_data[day] = {"main": 0.0, "paid": 0.0}
        self.user_data[day]["main"] += main_hours
        self.user_data[day]["paid"] += paid_hours

        if day in self.day_buttons:
            self.update_day_button(day)

    def get_day_data(self, day: int):
        return self.user_data.get(day, {"main": 0.0, "paid": 0.0})

    def reset_user_data(self):
        month_key = self.get_current_month_key()
        if self.fio in self.all_data and month_key in self.all_data[self.fio]:
            del self.all_data[self.fio][month_key]
        self.user_data = {}
        self.selected_day = None

    def calculate_month_stats(self):
        total_main = 0.0
        total_paid = 0.0
        weekly_stats = []

        cal = calendar.monthcalendar(self.current_year, self.current_month)
        for week_idx, week in enumerate(cal, 1):
            week_main = 0.0
            week_paid = 0.0
            for day in week:
                if day == 0:
                    continue
                wd = calendar.weekday(self.current_year, self.current_month, day)
                if wd == 6:
                    continue
                data = self.user_data.get(day, {"main": 0.0, "paid": 0.0})
                week_main += data["main"]
                week_paid += data["paid"]
            if week_main > 0 or week_paid > 0:
                weekly_stats.append((week_idx, week_main, week_paid))
            total_main += week_main
            total_paid += week_paid

        return {"total_main": total_main, "total_paid": total_paid, "weekly": weekly_stats}

    def validate_fio(self, P):
        if not P:
            return True
        return bool(re.match(r'^[А-Яа-яЁё -\.]*$', P))

    # Экран авторизации
    def create_login_screen(self):
        self.login_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.login_frame.pack(fill="both", expand=True)

        center_frame = tk.Frame(self.login_frame, bg="#f8f9fa", relief="solid", bd=2)
        center_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(center_frame, text="Авторизация", font=FONT_TITLE, bg="#f8f9fa", fg="#333").pack(pady=40)

        tk.Label(center_frame, text="Имя пользователя:", font=FONT_LARGE, bg="#f8f9fa").pack(anchor="w", padx=50)
        vcmd = (self.root.register(self.validate_fio), '%P')
        self.fio_entry = tk.Entry(center_frame, font=FONT_LARGE, width=35, relief="solid", bd=1,
                                  justify="center", validate="key", validatecommand=vcmd)
        self.fio_entry.pack(pady=12, padx=50)

        tk.Label(center_frame, text="Пароль:", font=FONT_LARGE, bg="#f8f9fa").pack(anchor="w", padx=50)
        self.pass_entry = tk.Entry(center_frame, font=FONT_LARGE, width=35, show="*", relief="solid", bd=1, justify="center")
        self.pass_entry.pack(pady=12, padx=50)
        self.pass_entry.bind("<Return>", lambda e: self.login())

        btn_login = tk.Button(center_frame, text="Войти в систему", font=FONT_LARGE,
                              bg=GREEN_COLOR, fg="white", activebackground="#45a049",
                              relief="flat", padx=40, pady=12, command=self.login)
        btn_login.pack(pady=40)

    def login(self):
        fio = self.fio_entry.get().strip()
        pw = self.pass_entry.get().strip()

        if not fio:
            messagebox.showwarning("Внимание", "Введите ФИО")
            return
        if pw != PASSWORD:
            messagebox.showerror("Ошибка", "Неверный пароль!")
            return

        self.fio = fio
        self.load_user_data()

        self.login_frame.pack_forget()
        self.create_main_menu()

    # Главное меню
    def create_main_menu(self):
        self.menu_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.menu_frame.pack(fill="both", expand=True)

        tk.Label(self.menu_frame, text=f"Здравствуйте, {self.fio}!", font=FONT_TITLE,
                 bg=BG_COLOR, fg="#333").pack(pady=60)

        btn_frame = tk.Frame(self.menu_frame, bg=BG_COLOR)
        btn_frame.pack(pady=40)

        tk.Button(btn_frame, text="📅 Учёт рабочего времени\n(текущий месяц)", font=("Arial", 18, "bold"),
                  bg=GREEN_COLOR, fg="white", padx=60, pady=40, relief="flat",
                  command=self.switch_to_monthly_mode).pack(pady=15)

        tk.Button(btn_frame, text="📊 Статистика за год 2026", font=("Arial", 18, "bold"),
                  bg=GREEN_COLOR, fg="white", padx=60, pady=40, relief="flat",
                  command=self.switch_to_yearly_mode).pack(pady=15)

    def switch_to_monthly_mode(self, target_month=None):
        if target_month is not None:
            self.current_month = target_month

        if self.menu_frame:
            self.menu_frame.pack_forget()
        if self.yearly_frame:
            self.yearly_frame.pack_forget()
        if self.monthly_frame:
            self.monthly_frame.pack_forget()

        self.monthly_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.monthly_frame.pack(fill="both", expand=True)

        top_frame = tk.Frame(self.monthly_frame, bg=BG_COLOR)
        top_frame.pack(fill="x", padx=30, pady=20)

        month_name = f"{MONTH_NAMES_RU[self.current_month]} {self.current_year}"
        tk.Label(top_frame, text=month_name, font=FONT_TITLE, bg=BG_COLOR, fg="#333").pack(side="left")

        tk.Label(top_frame, text=f"Пользователь: {self.fio}", font=("Arial", 18, "bold"),
                 bg=BG_COLOR, fg="#1976d2").pack(side="left", padx=40)

        btn_reset = tk.Button(top_frame, text="Обнулить все данные", font=FONT_LARGE,
                              bg=RED_COLOR, fg="white", relief="flat", padx=25, pady=10,
                              command=self.confirm_reset)
        btn_reset.pack(side="right")

        ttk.Separator(self.monthly_frame, orient="horizontal").pack(fill="x", padx=30)

        content = tk.Frame(self.monthly_frame, bg=BG_COLOR)
        content.pack(fill="both", expand=True, padx=30, pady=15)

        left_panel = tk.Frame(content, bg=BG_COLOR)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 20))

        self.calendar_frame = tk.Frame(left_panel, bg=BG_COLOR, relief="solid", bd=2)
        self.calendar_frame.pack(fill="x", pady=(0, 25))
        self.create_calendar()

        self.input_frame = tk.Frame(left_panel, bg=BG_COLOR, relief="solid", bd=2)
        self.input_frame.pack(fill="both", expand=True)
        self.create_input_panel()

        self.stats_frame = tk.Frame(content, bg="#f8f9fa", relief="solid", bd=2, width=340)
        self.stats_frame.pack(side="right", fill="y", padx=(20, 0))
        self.stats_frame.pack_propagate(False)
        self.refresh_stats()

        btn_back = tk.Button(self.monthly_frame, text="← Вернуться в меню", font=FONT_LARGE,
                             bg=BLUE_COLOR, fg="white", relief="flat", padx=25, pady=10,
                             command=self.return_to_menu)
        btn_back.place(relx=0.98, rely=0.95, anchor="se")

        self.load_user_data()

    def switch_to_yearly_mode(self):
        if self.menu_frame:
            self.menu_frame.pack_forget()
        if self.monthly_frame:
            self.monthly_frame.pack_forget()

        self.yearly_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.yearly_frame.pack(fill="both", expand=True)

        tk.Label(self.yearly_frame, text=f"Статистика за {self.current_year} год", font=FONT_TITLE,
                 bg=BG_COLOR, fg="#333").pack(pady=30)

        table_frame = tk.Frame(self.yearly_frame, bg=BG_COLOR)
        table_frame.pack(padx=60, pady=10, fill="both", expand=True)

        headers = ["Месяц", "Основная ставка", "Платные услуги", "Итого"]
        for col, text in enumerate(headers):
            lbl = tk.Label(table_frame, text=text, font=("Arial", 14, "bold"),
                           bg="#f0f0f0", relief="solid", bd=1, padx=15, pady=10)
            lbl.grid(row=0, column=col, sticky="nsew", padx=1, pady=1)

        total_main_year = 0.0
        total_paid_year = 0.0

        for m in range(1, 13):
            month_key = f"{self.current_year}-{m:02d}"
            month_data = self.all_data.get(self.fio, {}).get(month_key, {})

            main = sum(d.get("main", 0) for d in month_data.values())
            paid = sum(d.get("paid", 0) for d in month_data.values())
            total = main + paid

            total_main_year += main
            total_paid_year += paid

            month_lbl = tk.Label(table_frame, text=MONTH_NAMES_RU[m], font=FONT_LARGE, bg=BG_COLOR,
                                 relief="solid", bd=1, padx=15, pady=8, cursor="hand2")
            month_lbl.grid(row=m, column=0, sticky="nsew", padx=1, pady=1)
            month_lbl.bind("<Button-1>", lambda e, month=m: self.switch_to_monthly_mode(month))

            tk.Label(table_frame, text=f"{main:.1f} ч", font=FONT_LARGE, bg=BG_COLOR,
                     relief="solid", bd=1, padx=15, pady=8).grid(row=m, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(table_frame, text=f"{paid:.1f} ч", font=FONT_LARGE, bg=BG_COLOR,
                     relief="solid", bd=1, padx=15, pady=8).grid(row=m, column=2, sticky="nsew", padx=1, pady=1)
            tk.Label(table_frame, text=f"{total:.1f} ч", font=FONT_LARGE, bg="#e8f5e9",
                     relief="solid", bd=1, padx=15, pady=8).grid(row=m, column=3, sticky="nsew", padx=1, pady=1)

        ttk.Separator(table_frame, orient="horizontal").grid(row=13, column=0, columnspan=4, sticky="ew", pady=10)
        tk.Label(table_frame, text="ИТОГО ЗА ГОД", font=("Arial", 16, "bold"), bg=BG_COLOR).grid(row=14, column=0, sticky="w", padx=15)
        tk.Label(table_frame, text=f"{total_main_year:.1f} ч", font=("Arial", 16, "bold"), bg=BG_COLOR).grid(row=14, column=1, padx=15)
        tk.Label(table_frame, text=f"{total_paid_year:.1f} ч", font=("Arial", 16, "bold"), bg=BG_COLOR).grid(row=14, column=2, padx=15)
        tk.Label(table_frame, text=f"{total_main_year + total_paid_year:.1f} ч", font=("Arial", 16, "bold"),
                 bg="#e8f5e9").grid(row=14, column=3, padx=15)

        btn_back = tk.Button(self.yearly_frame, text="← Вернуться в меню", font=FONT_LARGE,
                             bg=BLUE_COLOR, fg="white", relief="flat", padx=25, pady=10,
                             command=self.return_to_menu)
        btn_back.place(relx=0.98, rely=0.95, anchor="se")

    def return_to_menu(self):
        if self.monthly_frame:
            self.monthly_frame.pack_forget()
        if self.yearly_frame:
            self.yearly_frame.pack_forget()
        self.create_main_menu()

    # Календарь и форма ввода
    def create_calendar(self):
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
        self.day_buttons.clear()

        WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for col, day_name in enumerate(WEEKDAYS):
            lbl = tk.Label(self.calendar_frame, text=day_name, font=FONT_LARGE,
                           bg="#f0f0f0", fg="#555", relief="solid", bd=1,
                           width=8, height=3, padx=5, pady=12)
            lbl.grid(row=0, column=col, padx=2, pady=2, sticky="nsew")

        cal = calendar.monthcalendar(self.current_year, self.current_month)
        row_idx = 1

        for week in cal:
            for col, day in enumerate(week):
                if day == 0:
                    empty = tk.Label(self.calendar_frame, text="", bg=BG_COLOR,
                                     relief="solid", bd=1, width=8, height=5)
                    empty.grid(row=row_idx, column=col, padx=2, pady=2, sticky="nsew")
                    continue

                wd = calendar.weekday(self.current_year, self.current_month, day)
                data = self.user_data.get(day, {"main": 0.0, "paid": 0.0})
                total_day = data["main"] + data["paid"]
                btn_text = f"{day}\n{total_day:.1f}" if total_day > 0 else str(day)

                if wd == 6:
                    btn = tk.Button(self.calendar_frame, text=btn_text, font=FONT_LARGE,
                                    bg="#f0f0f0", fg="#aaaaaa", relief="solid", bd=1,
                                    state="disabled", padx=5, pady=12)
                else:
                    btn = tk.Button(self.calendar_frame, text=btn_text, font=FONT_LARGE,
                                    bg="#e8f5e9" if total_day > 0 else "#f8f9fa",
                                    fg="#333", relief="solid", bd=1, padx=5, pady=12,
                                    command=lambda d=day: self.select_day(d))
                    self.day_buttons[day] = btn

                btn.grid(row=row_idx, column=col, padx=2, pady=2, sticky="nsew")
            row_idx += 1

        for col in range(7):
            self.calendar_frame.columnconfigure(col, weight=1, uniform="col")
        self.calendar_frame.rowconfigure(0, weight=0, minsize=70)
        for r in range(1, row_idx):
            self.calendar_frame.rowconfigure(r, weight=1, minsize=90)

    def update_day_button(self, day: int):
        if day not in self.day_buttons:
            return
        data = self.user_data.get(day, {"main": 0.0, "paid": 0.0})
        total = data["main"] + data["paid"]
        btn_text = f"{day}\n{total:.1f}" if total > 0 else str(day)
        self.day_buttons[day].config(text=btn_text,
                                     bg="#e8f5e9" if total > 0 else "#f8f9fa")

    def select_day(self, day: int):
        self.selected_day = day
        self.update_input_panel()

    def create_input_panel(self):
        for widget in self.input_frame.winfo_children():
            widget.destroy()

        tk.Label(self.input_frame, text="Ввод данных за выбранный день", font=FONT_TITLE,
                 bg=BG_COLOR, fg="#333").pack(pady=15)

        self.day_label = tk.Label(self.input_frame, text="Выберите день в календаре", font=FONT_LARGE,
                                  bg=BG_COLOR, fg="#666")
        self.day_label.pack(pady=8)

        form = tk.Frame(self.input_frame, bg=BG_COLOR)
        form.pack(padx=50, pady=10, fill="x")

        tk.Label(form, text="Часы по основной ставке:", font=FONT_LARGE, bg=BG_COLOR, anchor="w").grid(row=0, column=0, sticky="w", pady=12)
        self.main_entry = tk.Entry(form, font=FONT_LARGE, width=15, justify="center")
        self.main_entry.grid(row=0, column=1, pady=12, padx=30)

        tk.Label(form, text="Часы платных услуг:", font=FONT_LARGE, bg=BG_COLOR, anchor="w").grid(row=1, column=0, sticky="w", pady=12)
        self.paid_entry = tk.Entry(form, font=FONT_LARGE, width=15, justify="center")
        self.paid_entry.grid(row=1, column=1, pady=12, padx=30)

        btn_frame = tk.Frame(self.input_frame, bg=BG_COLOR)
        btn_frame.pack(pady=25)

        tk.Button(btn_frame, text="Сохранить и добавить", font=FONT_LARGE,
                  bg=GREEN_COLOR, fg="white", padx=35, pady=14, relief="flat",
                  command=self.save_selected_day).pack(side="left", padx=8)

        tk.Button(btn_frame, text="→ Следующий день", font=FONT_LARGE,
                  bg=GREEN_COLOR, fg="white", padx=35, pady=14, relief="flat",
                  command=self.save_and_next_day).pack(side="left", padx=8)

        tk.Button(btn_frame, text="Очистить поля", font=FONT_LARGE,
                  bg="#e0e0e0", fg="#333", padx=35, pady=14, relief="flat",
                  command=self.clear_input_fields).pack(side="left", padx=8)

        tk.Label(self.input_frame, text="Виды платных услуг (примеры):\n• занятия по подготовке к школе\n• группа продлённого дня\n• кружки\n• подготовка к ЕГЭ и другие",
                 font=FONT_SMALL, bg=BG_COLOR, fg="#555", justify="left").pack(pady=15, anchor="w", padx=50)

    def update_input_panel(self):
        if self.selected_day is None:
            self.day_label.config(text="Выберите день в календаре")
            self.clear_input_fields()
            return

        self.day_label.config(text=f"Выбранный день: {self.selected_day:02d}.{self.current_month:02d}.{self.current_year}")

        current = self.get_day_data(self.selected_day)
        self.main_entry.delete(0, tk.END)
        self.main_entry.insert(0, str(current["main"]) if current["main"] > 0 else "")
        self.paid_entry.delete(0, tk.END)
        self.paid_entry.insert(0, str(current["paid"]) if current["paid"] > 0 else "")

    def clear_input_fields(self):
        if self.main_entry:
            self.main_entry.delete(0, tk.END)
        if self.paid_entry:
            self.paid_entry.delete(0, tk.END)

    def save_selected_day(self):
        if self.selected_day is None:
            messagebox.showwarning("Внимание", "Сначала выберите день в календаре")
            return

        try:
            main_h = float(self.main_entry.get() or 0)
            paid_h = float(self.paid_entry.get() or 0)

            if main_h == 0 and paid_h == 0:
                messagebox.showwarning("Внимание", "Введите количество часов (основная ставка или платные услуги)")
                return

            if main_h < 0 or paid_h < 0:
                raise ValueError

            self.add_hours(self.selected_day, main_h, paid_h)
            self.save_all_data()
            self.refresh_calendar_and_stats()
            self.update_input_panel()
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректные числа (часы ≥ 0)")

    def save_and_next_day(self):
        if self.selected_day is None:
            messagebox.showwarning("Внимание", "Сначала выберите день в календаре")
            return

        self.save_selected_day()

        next_day = self.get_next_working_day(self.selected_day)
        if next_day:
            self.select_day(next_day)
        else:
            if self.current_month < 12:
                self.current_month += 1
            else:
                self.current_month = 1
                self.current_year += 1
            self.reset_user_data()
            self.save_all_data()
            self.refresh_calendar_and_stats()
            messagebox.showinfo("Новый месяц", f"Переход на {MONTH_NAMES_RU[self.current_month]} {self.current_year}\nДанные за предыдущий месяц сохранены.")

    def get_next_working_day(self, current):
        day = current + 1
        while day <= 31:
            try:
                if calendar.weekday(self.current_year, self.current_month, day) != 6:
                    return day
            except ValueError:
                break
            day += 1
        return None

    def refresh_calendar_and_stats(self):
        self.create_calendar()
        self.refresh_stats()

    def refresh_stats(self):
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        stats = self.calculate_month_stats()

        tk.Label(self.stats_frame, text="Статистика за месяц", font=FONT_TITLE,
                 bg="#f8f9fa", fg="#333").pack(pady=20)

        tk.Label(self.stats_frame, text=f"Основная ставка:\n{stats['total_main']:.1f} ч",
                 font=FONT_LARGE, bg="#f8f9fa", fg="#2e7d32").pack(pady=10)
        tk.Label(self.stats_frame, text=f"Платные услуги:\n{stats['total_paid']:.1f} ч",
                 font=FONT_LARGE, bg="#f8f9fa", fg="#1976d2").pack(pady=10)

        ttk.Separator(self.stats_frame, orient="horizontal").pack(fill="x", padx=30, pady=15)

        tk.Label(self.stats_frame, text="По неделям (Пн–Сб):", font=FONT_LARGE, bg="#f8f9fa").pack(anchor="w", padx=30)

        for week_num, w_main, w_paid in stats["weekly"]:
            tk.Label(self.stats_frame, text=f"Неделя {week_num}:  {w_main:.1f} + {w_paid:.1f} ч",
                     font=FONT_SMALL, bg="#f8f9fa", anchor="w").pack(anchor="w", padx=40, pady=3)

        tk.Label(self.stats_frame, text=f"\nИтого за месяц: {stats['total_main'] + stats['total_paid']:.1f} ч",
                 font=FONT_LARGE, bg="#f8f9fa", fg="#d32f2f").pack(pady=20)

    def confirm_reset(self):
        if messagebox.askyesno("Подтверждение",
                               "ВНИМАНИЕ!\n\nВсе введённые данные за текущий месяц\nбудут удалены БЕЗ ВОЗМОЖНОСТИ ВОССТАНОВЛЕНИЯ.\n\nПродолжить?",
                               icon="warning"):
            self.reset_user_data()
            self.save_all_data()
            self.refresh_calendar_and_stats()
            messagebox.showinfo("Готово", "Данные успешно обнулены")

    def on_closing(self):
        response = messagebox.askyesnocancel(
            title="Выход из программы",
            message="Сохранить данные перед выходом?",
            icon="question"
        )
        if response is None:
            return
        if response:
            self.save_all_data()
        self.root.destroy()

if __name__ == "__main__":
    app = TeacherTimeTracker()
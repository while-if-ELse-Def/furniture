import tkinter as tk
from tkinter import ttk

from tkinter import messagebox

from auth import AuthError, Authenticator
from db import DB, DBError
from Forms.customers import CustomersForm
from Forms.prices import PricesForm
from Forms.orders import OrdersForm
from Forms.specifications import SpecificationsForm
from Forms.production import ProductionForm
from Forms.products import ProductsForm



FONT_MAIN = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 14, "bold")

COLOR_BG = "#F7F7F7"
COLOR_ACCENT = "#D32F2F"


class App(tk.Tk):
    def __init__(self, db: DB, full_name: str):
        super().__init__()

        self.db = db
        self.full_name = full_name

        self.title("Урал-Мебель — Учёт заказов и производства")
        self.geometry("1000x650")
        self.minsize(800, 500)
        self.configure(bg=COLOR_BG)

        self.configure_styles()
        self.create_widgets()
        self.check_database()

    def configure_styles(self):
        style = ttk.Style(self)

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Main.TFrame",
            background=COLOR_BG
        )

        style.configure(
            "Title.TLabel",
            background=COLOR_BG,
            font=FONT_TITLE
        )

        style.configure(
            "Status.TLabel",
            background=COLOR_BG,
            font=FONT_MAIN
        )

        style.configure(
            "Menu.TButton",
            font=FONT_MAIN,
            padding=(12, 10)
        )

    def create_widgets(self):
        main_frame = ttk.Frame(
            self,
            style="Main.TFrame"
        )
        main_frame.pack(
            fill="both",
            expand=True,
            padx=40,
            pady=35
        )

        title_label = ttk.Label(
            main_frame,
            text="Информационная система «Урал-Мебель»",
            style="Title.TLabel"
        )
        title_label.pack(pady=(0, 30))

        subtitle_label = ttk.Label(
            main_frame,
            text=f"Пользователь: {self.full_name}",
            style="Status.TLabel"
        )
        subtitle_label.pack(pady=(0, 15))

        menu_frame = ttk.Frame(
            main_frame,
            style="Main.TFrame"
        )
        menu_frame.pack(fill="x")

        menu_frame.columnconfigure(0, weight=1)
        menu_frame.columnconfigure(1, weight=1)

        forms = [
            "Товары",
            "Заказчики",
            "Цены",
            "Заказ покупателя",
            "Спецификация",
            "Производство"
        ]

        for index, form_name in enumerate(forms):
            button = ttk.Button(
                menu_frame,
                text=form_name,
                style="Menu.TButton",
                command=lambda name=form_name: self.open_form(name)
            )

            button.grid(
                row=index // 2,
                column=index % 2,
                padx=8,
                pady=8,
                sticky="ew"
            )

        self.status_label = ttk.Label(
            main_frame,
            text="Проверка подключения к базе данных...",
            style="Status.TLabel"
        )
        self.status_label.pack(pady=35)

    def check_database(self):
        try:
            database_name = self.db.test_connection()

            self.status_label.config(
                text=f"База данных подключена: {database_name}"
            )

        except DBError as error:
            self.status_label.config(
                text=f"Ошибка подключения:\n{error}"
            )

    def open_form(self, title):
        if title == "Товары":
            ProductsForm(self, self.db)
            return

        if title == "Заказчики":
            CustomersForm(self, self.db)
            return

        if title == "Цены":
            PricesForm(self, self.db)
            return

        if title == "Заказ покупателя":
            OrdersForm(self, self.db)
            return

        if title == "Спецификация":
            SpecificationsForm(self, self.db)
            return
        if title == "Производство":
            ProductionForm(self, self.db)
            return

        form_window = tk.Toplevel(self)
        form_window.title(title)
        form_window.geometry("800x550")
        form_window.configure(bg=COLOR_BG)

        label = ttk.Label(
            form_window,
            text=f"Форма «{title}»\nБудет реализована следующим шагом",
            style="Title.TLabel"
        )
        label.pack(expand=True)

class LoginWindow(tk.Tk):
    def __init__(self, db: DB):
        super().__init__()
        self.db = db
        self.auth = Authenticator(db)

        self.title("Вход — Урал-Мебель")
        self.geometry("420x280")
        self.configure(bg=COLOR_BG)
        self.resizable(False, False)

        frame = ttk.Frame(self)
        frame.pack(expand=True)

        ttk.Label(frame, text="Вход в систему", font=FONT_TITLE).grid(
            row=0, column=0, columnspan=2, pady=(0, 16)
        )
        ttk.Label(frame, text="Логин").grid(row=1, column=0, sticky="w", pady=4)
        self.login_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.login_var, width=28).grid(
            row=1, column=1, pady=4
        )
        ttk.Label(frame, text="Пароль").grid(row=2, column=0, sticky="w", pady=4)
        self.password_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.password_var, show="*", width=28).grid(
            row=2, column=1, pady=4
        )

        buttons = ttk.Frame(frame)
        buttons.grid(row=3, column=0, columnspan=2, pady=16)
        ttk.Button(buttons, text="Войти", command=self.sign_in).pack(side="left", padx=6)
        ttk.Button(buttons, text="Гость", command=self.enter_as_guest).pack(side="left", padx=6)

    def sign_in(self):
        try:
            full_name = self.auth.login(self.login_var.get(), self.password_var.get())
        except (AuthError, DBError) as error:
            messagebox.showerror("Ошибка входа", str(error), parent=self)
            return
        self.open_app(full_name)

    def enter_as_guest(self):
        self.open_app("Гость")

    def open_app(self, full_name: str):
        database = self.db
        self.destroy()
        app = App(database, full_name)
        app.mainloop()


def main():
    login = LoginWindow(DB())
    login.mainloop()

if __name__ == "__main__":
    main()

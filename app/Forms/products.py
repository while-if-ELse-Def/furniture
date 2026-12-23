import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox

import psycopg

from db import DB, DBError


APP_DIR = Path(__file__).resolve().parent[1]
PLACEHOLDER_COLOR = "#BDBDBD"
DISCOUNT_COLOR = "#E53935"
OUT_OF_STOCK_COLOR = "#9E9E9E"


class ProductsForm(tk.Toplevel):
    def __init__(self, parent, db: DB):
        super().__init__(parent)
        self.db = db
        self.images = []
        self.placeholder = tk.PhotoImage(width=72, height=72)
        self.placeholder.put(PLACEHOLDER_COLOR, to=(0, 0, 72, 72))

        self.title("Товары")
        self.geometry("980x640")
        self.minsize(760, 480)
        self.create_widgets()
        self.load_products()

    def create_widgets(self):
        filters = ttk.Frame(self)
        filters.pack(fill="x", padx=16, pady=(16, 8))

        ttk.Label(filters, text="Поиск").grid(row=0, column=0, padx=(0, 6))
        self.search_var = tk.StringVar()
        search = ttk.Entry(filters, textvariable=self.search_var, width=28)
        search.grid(row=0, column=1, padx=(0, 12))
        search.bind("<Return>", lambda _event: self.load_products())

        ttk.Label(filters, text="Наличие").grid(row=0, column=2, padx=(0, 6))
        self.stock_var = tk.StringVar(value="Все")
        stock = ttk.Combobox(
            filters,
            textvariable=self.stock_var,
            values=("Все", "В наличии", "Нет в наличии"),
            state="readonly",
            width=16,
        )
        stock.grid(row=0, column=3, padx=(0, 12))

        ttk.Label(filters, text="Сортировка").grid(row=0, column=4, padx=(0, 6))
        self.sort_var = tk.StringVar(value="Название")
        sort = ttk.Combobox(
            filters,
            textvariable=self.sort_var,
            values=("Название", "Цена по возрастанию", "Цена по убыванию"),
            state="readonly",
            width=22,
        )
        sort.grid(row=0, column=5, padx=(0, 12))

        ttk.Button(filters, text="Применить", command=self.load_products).grid(
            row=0, column=6
        )

        self.canvas = tk.Canvas(self, background="#F7F7F7", highlightthickness=0)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scroll.set)
        self.canvas.pack(side="left", fill="both", expand=True, padx=(16, 0), pady=8)
        scroll.pack(side="right", fill="y", padx=(0, 16), pady=8)

        self.list_frame = ttk.Frame(self.canvas)
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.list_frame, anchor="nw"
        )
        self.list_frame.bind(
            "<Configure>",
            lambda _event: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(self.canvas_window, width=event.width),
        )

        self.total_label = ttk.Label(self, text="")
        self.total_label.pack(side="bottom", anchor="w", padx=16, pady=(0, 12))

    def load_products(self):
        for child in self.list_frame.winfo_children():
            child.destroy()
        self.images = [self.placeholder]

        stock = self.stock_var.get()
        stock_clause = ""
        params = [f"%{self.search_var.get().strip()}%"]
        if stock == "В наличии":
            stock_clause = "AND in_stock"
        elif stock == "Нет в наличии":
            stock_clause = "AND NOT in_stock"

        sort_sql = {
            "Название": "name",
            "Цена по возрастанию": "price",
            "Цена по убыванию": "price DESC",
        }[self.sort_var.get()]

        try:
            with self.db.connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        f"""
                        SELECT code, name, price, discount, in_stock, photo_path
                        FROM product
                        WHERE name ILIKE %s
                        {stock_clause}
                        ORDER BY {sort_sql}, name
                        """,
                        params,
                    )
                    rows = cursor.fetchall()
        except (DBError, psycopg.Error) as error:
            messagebox.showerror("Ошибка загрузки", str(error), parent=self)
            return

        total = 0
        for row_index, (code, name, price, discount, in_stock, photo_path) in enumerate(rows):
            price = float(price)
            discount = float(discount)
            card = tk.Frame(
                self.list_frame,
                background="#EEEEEE" if not in_stock else "white",
                highlightbackground="#E0E0E0",
                highlightthickness=1,
            )
            card.grid(row=row_index, column=0, sticky="ew", pady=4, padx=4)
            self.list_frame.columnconfigure(0, weight=1)

            image = self.load_image(photo_path)
            tk.Label(card, image=image, background=card["background"]).grid(
                row=0, column=0, rowspan=3, padx=8, pady=8
            )

            name_color = OUT_OF_STOCK_COLOR if not in_stock else "black"
            tk.Label(
                card,
                text=f"{name} ({code})",
                background=card["background"],
                foreground=name_color,
                font=("Segoe UI", 12, "bold"),
            ).grid(row=0, column=1, sticky="w", padx=8, pady=(8, 0))

            effective = price
            if discount > 15:
                effective = round(price * (1 - discount / 100), 2)
                tk.Label(
                    card,
                    text=f"{price:.2f} руб.",
                    background=card["background"],
                    foreground=DISCOUNT_COLOR,
                    font=("Segoe UI", 11, "overstrike"),
                ).grid(row=1, column=1, sticky="w", padx=8)
                tk.Label(
                    card,
                    text=f"со скидкой {discount:.0f}%: {effective:.2f} руб.",
                    background=card["background"],
                    foreground=DISCOUNT_COLOR,
                ).grid(row=2, column=1, sticky="w", padx=8, pady=(0, 8))
            else:
                tk.Label(
                    card,
                    text=f"{price:.2f} руб.",
                    background=card["background"],
                    foreground=name_color,
                ).grid(row=1, column=1, sticky="w", padx=8, pady=(0, 8))

            if not in_stock:
                tk.Label(
                    card,
                    text="нет в наличии",
                    background=card["background"],
                    foreground=OUT_OF_STOCK_COLOR,
                ).grid(row=0, column=2, padx=12)

            total += effective

        self.total_label.config(
            text=f"Показано: {len(rows)}. Сумма цен на экране: {total:.2f} руб."
        )

    def load_image(self, photo_path):
        if not photo_path:
            return self.placeholder
        path = APP_DIR / photo_path
        if not path.is_file():
            return self.placeholder
        try:
            image = tk.PhotoImage(file=str(path))
        except tk.TclError:
            try:
                from PIL import Image, ImageTk
                image = ImageTk.PhotoImage(Image.open(path))
            except (OSError, tk.TclError):
                return self.placeholder
        self.images.append(image)
        return image

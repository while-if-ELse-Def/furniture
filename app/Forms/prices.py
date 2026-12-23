import tkinter as tk
from tkinter import ttk, messagebox

import psycopg

from db import DB, DBError


class PricesForm(tk.Toplevel):
    def __init__(self, parent, db: DB):
        super().__init__(parent)

        self.db = db

        self.title("Цены")
        self.geometry("850x550")
        self.minsize(700, 400)

        self.create_widgets()
        self.load_prices()

    def create_widgets(self):
        title_label = ttk.Label(
            self,
            text="Цены товаров и материалов",
            font=("Segoe UI", 14, "bold")
        )
        title_label.pack(pady=(20, 10))

        table_frame = ttk.Frame(self)
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        columns = (
            "item_type",
            "code",
            "name",
            "price",
            "unit"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "item_type": "Тип",
            "code": "Код",
            "name": "Название",
            "price": "Цена",
            "unit": "Единица"
        }

        widths = {
            "item_type": 130,
            "code": 150,
            "name": 300,
            "price": 120,
            "unit": 130
        }

        for column in columns:
            self.tree.heading(
                column,
                text=headings[column]
            )
            self.tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(pady=(0, 20))

        refresh_button = ttk.Button(
            buttons_frame,
            text="Обновить",
            command=self.load_prices
        )
        refresh_button.pack(side="left", padx=5)

        self.status_label = ttk.Label(
            buttons_frame,
            text=""
        )
        self.status_label.pack(side="left", padx=15)

    def load_prices(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            with self.db.connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            item_type,
                            code,
                            name,
                            price,
                            unit_name
                        FROM (
                            SELECT
                                'Товар' AS item_type,
                                p.code,
                                p.name,
                                p.price,
                                u.name AS unit_name
                            FROM public.product p
                            LEFT JOIN public.unit u
                                ON u.id = p.unit_id

                            UNION ALL

                            SELECT
                                'Материал' AS item_type,
                                m.code,
                                m.name,
                                m.price,
                                u.name AS unit_name
                            FROM public.material m
                            LEFT JOIN public.unit u
                                ON u.id = m.unit_id
                        ) AS prices
                        ORDER BY item_type, name;
                        """
                    )

                    rows = cursor.fetchall()

            for row in rows:
                self.tree.insert(
                    "",
                    "end",
                    values=row
                )

            self.status_label.config(
                text=f"Записей: {len(rows)}"
            )

        except (DBError, psycopg.Error) as error:
            messagebox.showerror(
                "Ошибка загрузки",
                str(error),
                parent=self
            )

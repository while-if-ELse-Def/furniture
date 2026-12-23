import tkinter as tk
from tkinter import ttk, messagebox

import psycopg

from db import DB, DBError


class ProductionForm(tk.Toplevel):
    def __init__(self, parent, db: DB):
        super().__init__(parent)

        self.db = db

        self.title("Производство")
        self.geometry("1000x550")
        self.minsize(800, 400)

        self.create_widgets()
        self.load_production()

    def create_widgets(self):
        title_label = ttk.Label(
            self,
            text="Производство продукции",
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
            "id",
            "production_date",
            "product_code",
            "product_name",
            "quantity",
            "order_item_id",
            "specification_id"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "№",
            "production_date": "Дата",
            "product_code": "Код товара",
            "product_name": "Товар",
            "quantity": "Количество",
            "order_item_id": "Строка заказа",
            "specification_id": "Спецификация"
        }

        widths = {
            "id": 70,
            "production_date": 130,
            "product_code": 150,
            "product_name": 260,
            "quantity": 120,
            "order_item_id": 130,
            "specification_id": 150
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

        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical_scrollbar.grid(row=0, column=1, sticky="ns")
        horizontal_scrollbar.grid(row=1, column=0, sticky="ew")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(pady=(0, 20))

        refresh_button = ttk.Button(
            buttons_frame,
            text="Обновить",
            command=self.load_production
        )
        refresh_button.pack(side="left", padx=5)

        self.status_label = ttk.Label(
            buttons_frame,
            text=""
        )
        self.status_label.pack(side="left", padx=15)

    def load_production(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            with self.db.connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            pr.id,
                            pr.production_date,
                            p.code AS product_code,
                            p.name AS product_name,
                            pr.quantity,
                            pr.order_item_id,
                            pr.specification_id
                        FROM public.production pr
                        LEFT JOIN public.product p
                            ON p.id = pr.product_id
                        ORDER BY
                            pr.production_date DESC,
                            pr.id DESC;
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

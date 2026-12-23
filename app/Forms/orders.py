import tkinter as tk
from tkinter import ttk, messagebox

import psycopg

from db import DB, DBError


class OrdersForm(tk.Toplevel):
    def __init__(self, parent, db: DB):
        super().__init__(parent)

        self.db = db

        self.title("Заказ покупателя")
        self.geometry("850x550")
        self.minsize(700, 400)

        self.create_widgets()
        self.load_orders()

    def create_widgets(self):
        title_label = ttk.Label(
            self,
            text="Заказы покупателей",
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
            "order_date",
            "customer",
            "total",
            "total_cost"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "Номер",
            "order_date": "Дата",
            "customer": "Заказчик",
            "total": "Сумма",
            "total_cost": "Себестоимость"
        }

        widths = {
            "id": 90,
            "order_date": 130,
            "customer": 300,
            "total": 130,
            "total_cost": 150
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
            command=self.load_orders
        )
        refresh_button.pack(side="left", padx=5)

        self.status_label = ttk.Label(
            buttons_frame,
            text=""
        )
        self.status_label.pack(side="left", padx=15)

    def load_orders(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            with self.db.connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            o.id,
                            o.order_date,
                            c.name AS customer_name,
                            o.total,
                            o.total_cost
                        FROM public.customer_order o
                        LEFT JOIN public.customer c
                            ON c.id = o.customer_id
                        ORDER BY o.order_date DESC, o.id DESC;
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
                text=f"Заказов: {len(rows)}"
            )

        except (DBError, psycopg.Error) as error:
            messagebox.showerror(
                "Ошибка загрузки",
                str(error),
                parent=self
            )

import tkinter as tk
from tkinter import ttk, messagebox

import psycopg

from db import DB, DBError


class SpecificationsForm(tk.Toplevel):
    def __init__(self, parent, db: DB):
        super().__init__(parent)

        self.db = db

        self.title("Спецификация")
        self.geometry("1050x550")
        self.minsize(800, 400)

        self.create_widgets()
        self.load_specifications()

    def create_widgets(self):
        title_label = ttk.Label(
            self,
            text="Спецификация продукции",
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
            "specification_id",
            "product_code",
            "product_name",
            "material_code",
            "material_name",
            "quantity",
            "unit"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "specification_id": "№ спецификации",
            "product_code": "Код товара",
            "product_name": "Товар",
            "material_code": "Код материала",
            "material_name": "Материал",
            "quantity": "Количество",
            "unit": "Единица"
        }

        widths = {
            "specification_id": 130,
            "product_code": 130,
            "product_name": 230,
            "material_code": 150,
            "material_name": 220,
            "quantity": 110,
            "unit": 110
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
            command=self.load_specifications
        )
        refresh_button.pack(side="left", padx=5)

        self.status_label = ttk.Label(
            buttons_frame,
            text=""
        )
        self.status_label.pack(side="left", padx=15)

    def load_specifications(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            with self.db.connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            s.id,
                            p.code AS product_code,
                            p.name AS product_name,
                            m.code AS material_code,
                            m.name AS material_name,
                            si.quantity,
                            u.name AS unit_name
                        FROM public.specification s
                        JOIN public.product p
                            ON p.id = s.product_id
                        JOIN public.specification_item si
                            ON si.specification_id = s.id
                        JOIN public.material m
                            ON m.id = si.material_id
                        LEFT JOIN public.unit u
                            ON u.id = m.unit_id
                        ORDER BY s.id, m.name;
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
                text=f"Позиций: {len(rows)}"
            )

        except (DBError, psycopg.Error) as error:
            messagebox.showerror(
                "Ошибка загрузки",
                str(error),
                parent=self
            )

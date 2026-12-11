"""
Bookstore Inventory Management - Tkinter frontend for the `bookstoreinventory` MySQL database.

Setup
-----
1. Import the dump into MySQL (once):
       mysql -u root -p -e "CREATE DATABASE bookstoreinventory"
       mysql -u root -p bookstoreinventory < bookstore_inventory.sql
2. Install the driver:   pip install mysql-connector-python
3. Run:                  python bookstore_frontend.py

Tabs: Books (search, category filter, low-stock filter, add / edit / delete, quick stock
update, click a header to sort) and Authors / Categories / Publishers / Suppliers.
Rows are only highlighted when you click them.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

import mysql.connector
from mysql.connector import Error

DEFAULTS = {"host": "localhost", "port": "3306", "user": "root",
            "password": "", "database": "bookstoreinventory"}

FONT = "Segoe UI"
C = {
    "bg": "#F5F2EB", "card": "#FFFFFF", "ink": "#2B2622", "muted": "#7A7168",
    "line": "#E4DED2", "header": "#24413A", "header_sub": "#B9CFC8",
    "primary": "#2F5D50", "primary_hover": "#264C41",
    "soft": "#DCEBE4",                      
    "btn": "#EFEAE0", "btn_hover": "#E3DCCD",
    "danger": "#B4442F", "danger_hover": "#973725",
    "heading": "#EFEBE0",
}


def apply_theme(root):
    """Style every ttk widget once. Returns the screen-scale factor."""
    scale = max(1.0, root.winfo_fpixels("1i") / 96.0)
    style = ttk.Style(root)
    style.theme_use("clam" if "clam" in style.theme_names() else "default")
    root.configure(bg=C["bg"])

    root.option_add("*TCombobox*Listbox.background", C["card"])
    root.option_add("*TCombobox*Listbox.foreground", C["ink"])
    root.option_add("*TCombobox*Listbox.selectBackground", C["soft"])
    root.option_add("*TCombobox*Listbox.selectForeground", C["ink"])
    root.option_add("*TCombobox*Listbox.font", (FONT, 10))

    style.configure(".", background=C["bg"], foreground=C["ink"], font=(FONT, 10),
                    bordercolor=C["line"], lightcolor=C["line"], darkcolor=C["line"],
                    focuscolor=C["bg"])

    style.configure("Card.TFrame", background=C["card"])
    style.configure("Header.TFrame", background=C["header"])
    style.configure("Card.TLabel", background=C["card"])
    style.configure("Muted.TLabel", background=C["card"], foreground=C["muted"], font=(FONT, 9))
    style.configure("Title.TLabel", background=C["header"], foreground="white",
                    font=(FONT, 16, "bold"))
    style.configure("Subtitle.TLabel", background=C["header"], foreground=C["header_sub"],
                    font=(FONT, 9))
    style.configure("Login.TLabel", background=C["card"], foreground=C["header"],
                    font=(FONT, 20, "bold"))
    style.configure("Status.TLabel", background=C["bg"], foreground=C["muted"],
                    font=(FONT, 9), padding=(16, 6))

    for name in ("TEntry", "TCombobox", "TSpinbox"):
        style.configure(name, fieldbackground=C["card"], background=C["card"],
                        padding=6, arrowcolor=C["muted"], insertcolor=C["ink"],
                        selectbackground=C["soft"], selectforeground=C["ink"])
        style.map(name, bordercolor=[("focus", C["primary"])],
                  lightcolor=[("focus", C["primary"])], darkcolor=[("focus", C["primary"])],
                  fieldbackground=[("readonly", C["card"])],
                  selectbackground=[("readonly", C["card"])],
                  selectforeground=[("readonly", C["ink"])])

    style.configure("Card.TCheckbutton", background=C["card"], indicatorcolor=C["card"])
    style.map("Card.TCheckbutton", background=[("active", C["card"])],
              indicatorcolor=[("selected", C["primary"])])

    def button(name, bg, hover, fg, weight):
        style.configure(name, background=bg, foreground=fg, bordercolor=bg, lightcolor=bg,
                        darkcolor=bg, relief="flat", padding=(14, 7), font=(FONT, 10, weight))
        style.map(name, background=[("active", hover)], bordercolor=[("active", hover)],
                  lightcolor=[("active", hover)], darkcolor=[("active", hover)])

    button("TButton", C["btn"], C["btn_hover"], C["ink"], "normal")
    button("Primary.TButton", C["primary"], C["primary_hover"], "white", "bold")
    button("Danger.TButton", C["danger"], C["danger_hover"], "white", "bold")

    style.configure("Treeview", background=C["card"], fieldbackground=C["card"],
                    foreground=C["ink"], rowheight=int(32 * scale), borderwidth=0)
    style.map("Treeview", background=[("selected", C["soft"])],
              foreground=[("selected", C["ink"])])
    style.configure("Treeview.Heading", background=C["heading"], foreground=C["ink"],
                    font=(FONT, 10, "bold"), relief="flat", padding=(8, 8))
    style.map("Treeview.Heading", background=[("active", C["line"])])
    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    for name in ("Vertical.TScrollbar", "Horizontal.TScrollbar"):
        style.configure(name, background="#D5CEBF", troughcolor=C["bg"], bordercolor=C["bg"],
                        lightcolor="#D5CEBF", darkcolor="#D5CEBF", arrowcolor=C["muted"],
                        relief="flat")

    style.configure("TNotebook", background=C["bg"], borderwidth=0, tabmargins=(16, 10, 16, 0))
    style.configure("TNotebook.Tab", background="#E9E3D6", foreground=C["muted"],
                    padding=(22, 9), font=(FONT, 10, "bold"), borderwidth=0)
    style.map("TNotebook.Tab", background=[("selected", C["bg"]), ("active", "#DFD8C8")],
              foreground=[("selected", C["primary"])])
    return scale


class Card(tk.Frame):
    """White panel with a thin border."""

    def __init__(self, parent, padx=14, pady=10):
        super().__init__(parent, bg=C["card"], highlightthickness=1,
                         highlightbackground=C["line"], highlightcolor=C["line"],
                         padx=padx, pady=pady)


class Database:
    def __init__(self):
        self.conn = None

    def connect(self, host, port, user, password, database):
        self.conn = mysql.connector.connect(host=host, port=int(port), user=user,
                                            password=password, database=database,
                                            charset="utf8mb4")

    def _ensure(self):
        self.conn.ping(reconnect=True, attempts=2, delay=1)

    def query(self, sql, params=()):
        self._ensure()
        cur = self.conn.cursor()
        try:
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            cur.close()

    def execute(self, sql, params=()):
        """Run one write statement, commit, and return lastrowid."""
        self._ensure()
        cur = self.conn.cursor()
        try:
            cur.execute(sql, params)
            self.conn.commit()
            return cur.lastrowid
        except Error:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def lookup(self, table, id_col, name_col):
        """Return {name: id} for a lookup table."""
        rows = self.query(f"SELECT {id_col}, {name_col} FROM `{table}` ORDER BY {name_col}")
        return {(name or ""): _id for _id, name in rows}


def show_db_error(exc, action="complete that action"):
    msg = str(exc)
    if getattr(exc, "errno", None) == 1451:
        msg = ("This record is still used by other records (for example, books "
               "reference it), so it can't be deleted.\n\n" + msg)
    messagebox.showerror("Database error", f"Could not {action}.\n\n{msg}")

def make_tree(parent, columns, widths, numeric=()):
    frame = tk.Frame(parent, bg=C["card"], highlightthickness=1,
                     highlightbackground=C["line"], highlightcolor=C["line"])
    tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
    vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    state = {"col": None, "reverse": False}
    scale = max(1.0, tree.winfo_fpixels("1i") / 96.0)

    def sort_by(col):
        reverse = state["reverse"] if state["col"] == col else False
        items = [(tree.set(i, col), i) for i in tree.get_children("")]
        if col in numeric:
            def key(x):
                try:
                    return float(x[0])
                except ValueError:
                    return 0.0
        else:
            def key(x):
                return x[0].lower()
        items.sort(key=key, reverse=reverse)
        for idx, (_, iid) in enumerate(items):
            tree.move(iid, "", idx)
        state["col"], state["reverse"] = col, not reverse
        for c in columns:
            arrow = (" ▼" if reverse else " ▲") if c == col else ""
            tree.heading(c, text=c + arrow)

    for col, w in zip(columns, widths):
        tree.heading(col, text=col, command=lambda c=col: sort_by(c))
        tree.column(col, width=int(w * scale), anchor="e" if col in numeric else "w",
                    stretch=False)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)
    return frame, tree


def center_over(win, parent):
    win.update_idletasks()
    p = parent.winfo_toplevel()
    x = p.winfo_rootx() + (p.winfo_width() - win.winfo_width()) // 2
    y = p.winfo_rooty() + (p.winfo_height() - win.winfo_height()) // 3
    win.geometry(f"+{max(x, 0)}+{max(y, 0)}")

class BookDialog(tk.Toplevel):
    def __init__(self, parent, db, on_saved, book_id=None):
        super().__init__(parent)
        self.db, self.on_saved, self.book_id = db, on_saved, book_id
        self.title("Edit Book" if book_id else "Add Book")
        self.configure(bg=C["bg"])
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())

        self.authors = db.lookup("authors", "author_id", "author_name")
        self.categories = db.lookup("categories", "category_id", "category_name")
        self.publishers = db.lookup("publisher", "publisher_id", "publisher_name")
        self.suppliers = db.lookup("supplier", "supplier_id", "supplier_name")

        self.v_name = tk.StringVar()
        self.v_author = tk.StringVar()
        self.v_category = tk.StringVar()
        self.v_publisher = tk.StringVar()
        self.v_supplier = tk.StringVar()
        self.v_price = tk.StringVar()
        self.v_qty = tk.StringVar()
        self.v_isbn = tk.StringVar()

        head = ttk.Frame(self, style="Header.TFrame", padding=(20, 14))
        head.pack(fill="x")
        ttk.Label(head, text="Edit Book" if book_id else "Add a New Book",
                  style="Title.TLabel", font=(FONT, 14, "bold")).pack(anchor="w")

        outer = ttk.Frame(self, padding=16)
        outer.pack(fill="both", expand=True)
        card = Card(outer, padx=20, pady=16)
        card.pack(fill="both", expand=True)
        body = ttk.Frame(card, style="Card.TFrame")
        body.pack(fill="both", expand=True)
        body.columnconfigure(1, weight=1)

        def row(r, label, widget):
            ttk.Label(body, text=label, style="Card.TLabel").grid(
                row=r, column=0, sticky="w", pady=6, padx=(0, 16))
            widget.grid(row=r, column=1, sticky="ew", pady=6)

        row(0, "Title", ttk.Entry(body, textvariable=self.v_name, width=48))
        row(1, "Author", ttk.Combobox(body, textvariable=self.v_author,
                                      values=sorted(self.authors), width=45))
        row(2, "Category", ttk.Combobox(body, textvariable=self.v_category, state="readonly",
                                        values=sorted(self.categories), width=45))
        row(3, "Publisher", ttk.Combobox(body, textvariable=self.v_publisher, state="readonly",
                                         values=sorted(self.publishers), width=45))
        row(4, "Supplier", ttk.Combobox(body, textvariable=self.v_supplier, state="readonly",
                                        values=sorted(self.suppliers), width=45))
        row(5, "Price", ttk.Entry(body, textvariable=self.v_price, width=20))
        row(6, "Quantity", ttk.Entry(body, textvariable=self.v_qty, width=20))
        row(7, "ISBN", ttk.Entry(body, textvariable=self.v_isbn, width=30))

        ttk.Label(body, text="Tip: type a new author name to create the author automatically.",
                  style="Muted.TLabel").grid(row=8, column=0, columnspan=2, sticky="w",
                                             pady=(6, 10))

        btns = ttk.Frame(body, style="Card.TFrame")
        btns.grid(row=9, column=0, columnspan=2, sticky="e")
        ttk.Button(btns, text="Save", style="Primary.TButton", command=self.save).pack(side="right")
        ttk.Button(btns, text="Cancel", command=self.destroy).pack(side="right", padx=(0, 8))

        if book_id:
            self._load()

        self.bind("<Return>", lambda e: self.save())
        self.bind("<Escape>", lambda e: self.destroy())
        center_over(self, parent)
        self.grab_set()

    def _load(self):
        rows = self.db.query(
            "SELECT book_name, author_id, category_id, publisher_id, price, quantity, isbn, supplier_id "
            "FROM books WHERE book_id=%s", (self.book_id,))
        if not rows:
            messagebox.showerror("Not found", "That book no longer exists.", parent=self)
            self.destroy()
            return
        name, aid, cid, pid, price, qty, isbn, sid = rows[0]

        def rev(mapping, value):
            return next((k for k, v in mapping.items() if v == value), "")

        self.v_name.set(name)
        self.v_author.set(rev(self.authors, aid))
        self.v_category.set(rev(self.categories, cid))
        self.v_publisher.set(rev(self.publishers, pid))
        self.v_supplier.set(rev(self.suppliers, sid))
        self.v_price.set(str(price))
        self.v_qty.set(str(qty))
        self.v_isbn.set(isbn)

    def save(self):
        name = self.v_name.get().strip()
        author = self.v_author.get().strip()
        isbn = self.v_isbn.get().strip()

        if not name or not author or not isbn:
            return messagebox.showwarning("Missing data", "Title, author and ISBN are required.", parent=self)
        for label, var, mapping in (("category", self.v_category, self.categories),
                                    ("publisher", self.v_publisher, self.publishers),
                                    ("supplier", self.v_supplier, self.suppliers)):
            if var.get() not in mapping:
                return messagebox.showwarning("Missing data", f"Please choose a {label}.", parent=self)
        try:
            price = int(self.v_price.get())
            qty = int(self.v_qty.get())
            if price < 0 or qty < 0:
                raise ValueError
        except ValueError:
            return messagebox.showwarning("Invalid number",
                                          "Price and quantity must be whole numbers (0 or more).", parent=self)

        dup = self.db.query("SELECT book_id, book_name FROM books WHERE isbn=%s AND book_id<>%s",
                            (isbn, self.book_id or 0))
        if dup and not messagebox.askyesno(
                "Duplicate ISBN",
                f"ISBN {isbn} is already used by \"{dup[0][1]}\" (ID {dup[0][0]}).\n\nSave anyway?",
                parent=self):
            return

        try:
            author_id = next((v for k, v in self.authors.items() if k.lower() == author.lower()), None)
            if author_id is None:
                if not messagebox.askyesno("New author",
                                           f"\"{author}\" is not in the authors list.\nCreate this author?",
                                           parent=self):
                    return
                author_id = self.db.execute("INSERT INTO authors (author_name) VALUES (%s)", (author,))

            values = (name, author_id, self.categories[self.v_category.get()],
                      self.publishers[self.v_publisher.get()], price, qty, isbn,
                      self.suppliers[self.v_supplier.get()])
            if self.book_id:
                self.db.execute(
                    "UPDATE books SET book_name=%s, author_id=%s, category_id=%s, publisher_id=%s, "
                    "price=%s, quantity=%s, isbn=%s, supplier_id=%s WHERE book_id=%s",
                    values + (self.book_id,))
            else:
                self.db.execute(
                    "INSERT INTO books (book_name, author_id, category_id, publisher_id, price, "
                    "quantity, isbn, supplier_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", values)
        except Error as e:
            return show_db_error(e, "save the book")

        self.on_saved()
        self.destroy()

class BooksTab(ttk.Frame):
    COLUMNS = ("ID", "Title", "Author", "Category", "Publisher", "Price", "Qty", "ISBN",
               "Supplier", "Contact")
    WIDTHS = (50, 300, 160, 100, 150, 70, 55, 120, 190, 120)

    def __init__(self, parent, db, set_status):
        super().__init__(parent, padding=(16, 12))
        self.db, self.set_status = db, set_status

        self.v_search = tk.StringVar()
        self.v_category = tk.StringVar(value="All categories")
        self.v_low = tk.BooleanVar(value=False)
        self.v_threshold = tk.StringVar(value="10")

        bar_card = Card(self, padx=12, pady=10)
        bar_card.pack(fill="x", pady=(0, 10))
        bar = ttk.Frame(bar_card, style="Card.TFrame")
        bar.pack(fill="x")

        ttk.Label(bar, text="Search", style="Card.TLabel").pack(side="left")
        entry = ttk.Entry(bar, textvariable=self.v_search, width=26)
        entry.pack(side="left", padx=(8, 12))
        entry.bind("<Return>", lambda e: self.refresh())
        self._after = None
        entry.bind("<KeyRelease>", self._debounced_refresh)

        self.cat_combo = ttk.Combobox(bar, textvariable=self.v_category, state="readonly", width=18)
        self.cat_combo.pack(side="left", padx=(0, 12))
        self.cat_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        ttk.Checkbutton(bar, text="Low stock (qty ≤", variable=self.v_low,
                        style="Card.TCheckbutton", command=self.refresh).pack(side="left")
        ttk.Spinbox(bar, from_=0, to=9999, width=5, textvariable=self.v_threshold,
                    command=self.refresh).pack(side="left", padx=4)
        ttk.Label(bar, text=")", style="Card.TLabel").pack(side="left")
        ttk.Button(bar, text="Clear", command=self.clear_filters).pack(side="left", padx=(12, 0))

        ttk.Button(bar, text="Delete", style="Danger.TButton", command=self.delete_book).pack(side="right")
        ttk.Button(bar, text="Update Stock", command=self.update_stock).pack(side="right", padx=6)
        ttk.Button(bar, text="Edit", command=self.edit_book).pack(side="right")
        ttk.Button(bar, text="+ Add Book", style="Primary.TButton", command=self.add_book
                   ).pack(side="right", padx=6)

        frame, self.tree = make_tree(self, self.COLUMNS, self.WIDTHS, numeric=("ID", "Price", "Qty"))
        frame.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self.edit_book())

        self.reload_categories()
        self.refresh()

    def reload_categories(self):
        cats = [r[0] for r in self.db.query("SELECT category_name FROM categories ORDER BY category_name")]
        self.cat_combo["values"] = ["All categories"] + cats
        if self.v_category.get() not in self.cat_combo["values"]:
            self.v_category.set("All categories")

    def _debounced_refresh(self, _event=None):
        if self._after:
            self.after_cancel(self._after)
        self._after = self.after(300, self.refresh)

    def clear_filters(self):
        self.v_search.set("")
        self.v_category.set("All categories")
        self.v_low.set(False)
        self.refresh()

    def selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select a book", "Please select a book in the table first.")
            return None
        return int(self.tree.set(sel[0], "ID"))

    def refresh(self):
        where, params = [], []
        text = self.v_search.get().strip()
        if text:
            like = f"%{text}%"
            where.append("(book_name LIKE %s OR author_name LIKE %s OR isbn LIKE %s)")
            params += [like, like, like]
        if self.v_category.get() != "All categories":
            where.append("category_name = %s")
            params.append(self.v_category.get())
        if self.v_low.get():
            try:
                where.append("quantity <= %s")
                params.append(int(self.v_threshold.get()))
            except ValueError:
                pass

        sql = ("SELECT book_id, book_name, author_name, category_name, publisher_name, price, "
               "quantity, isbn, supplier_name, contact_number FROM `bookstoreinventory`")
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY book_id"

        try:
            rows = self.db.query(sql, params)
        except Error as e:
            return show_db_error(e, "load books")

        keep = self.tree.selection()
        keep_id = self.tree.set(keep[0], "ID") if keep else None
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            iid = self.tree.insert("", "end", values=["" if v is None else v for v in r])
            if keep_id is not None and str(r[0]) == keep_id:
                self.tree.selection_set(iid)

        units = sum(r[6] for r in rows)
        value = sum(r[5] * r[6] for r in rows)
        self.set_status(f"{len(rows):,} books shown   •   {units:,} units in stock   •   "
                        f"stock value: {value:,}")

    def add_book(self):
        BookDialog(self, self.db, self.refresh)

    def edit_book(self):
        bid = self.selected_id()
        if bid is not None:
            BookDialog(self, self.db, self.refresh, book_id=bid)

    def update_stock(self):
        bid = self.selected_id()
        if bid is None:
            return
        sel = self.tree.selection()[0]
        title, current = self.tree.set(sel, "Title"), int(self.tree.set(sel, "Qty"))
        new_qty = simpledialog.askinteger("Update stock", f"New quantity for:\n{title}",
                                          initialvalue=current, minvalue=0, parent=self)
        if new_qty is None:
            return
        try:
            self.db.execute("UPDATE books SET quantity=%s WHERE book_id=%s", (new_qty, bid))
        except Error as e:
            return show_db_error(e, "update the stock")
        self.refresh()

    def delete_book(self):
        bid = self.selected_id()
        if bid is None:
            return
        title = self.tree.set(self.tree.selection()[0], "Title")
        if not messagebox.askyesno("Delete book", f"Delete \"{title}\" (ID {bid})?\nThis cannot be undone."):
            return
        try:
            self.db.execute("DELETE FROM books WHERE book_id=%s", (bid,))
        except Error as e:
            return show_db_error(e, "delete the book")
        self.refresh()


class LookupTab(ttk.Frame):
    def __init__(self, parent, db, set_status, table, id_col, fields, on_changed=None):
        """fields = [(column_name, label, width), ...]"""
        super().__init__(parent, padding=(16, 12))
        self.db, self.set_status = db, set_status
        self.table, self.id_col, self.fields = table, id_col, fields
        self.on_changed = on_changed

        self.vars = {col: tk.StringVar() for col, _, _ in fields}
        self.v_search = tk.StringVar()

        bar_card = Card(self, padx=12, pady=10)
        bar_card.pack(fill="x", pady=(0, 10))
        bar = ttk.Frame(bar_card, style="Card.TFrame")
        bar.pack(fill="x")
        ttk.Label(bar, text="Search", style="Card.TLabel").pack(side="left")
        e = ttk.Entry(bar, textvariable=self.v_search, width=30)
        e.pack(side="left", padx=8)
        e.bind("<KeyRelease>", lambda ev: self.refresh())
        ttk.Button(bar, text="Clear", command=lambda: (self.v_search.set(""), self.refresh())
                   ).pack(side="left", padx=4)

        cols = ["ID"] + [label for _, label, _ in fields]
        widths = [60] + [w for _, _, w in fields]
        frame, self.tree = make_tree(self, cols, widths, numeric=("ID",))
        frame.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        form_card = Card(self, padx=16, pady=12)
        form_card.pack(fill="x", pady=(10, 0))
        form = ttk.Frame(form_card, style="Card.TFrame")
        form.pack(fill="x")
        for i, (col, label, _) in enumerate(fields):
            ttk.Label(form, text=label, style="Card.TLabel").grid(row=0, column=i * 2,
                                                                   sticky="w", padx=(0, 8))
            ttk.Entry(form, textvariable=self.vars[col], width=34).grid(row=0, column=i * 2 + 1,
                                                                         padx=(0, 16))
        btns = ttk.Frame(form, style="Card.TFrame")
        btns.grid(row=1, column=0, columnspan=len(fields) * 2, sticky="w", pady=(12, 0))
        ttk.Button(btns, text="Add New", style="Primary.TButton", command=self.add).pack(side="left")
        ttk.Button(btns, text="Update Selected", command=self.update).pack(side="left", padx=8)
        ttk.Button(btns, text="Clear Form", command=self.clear_form).pack(side="left")
        ttk.Button(btns, text="Delete Selected", style="Danger.TButton", command=self.delete
                   ).pack(side="left", padx=8)

        self.refresh()

    def refresh(self):
        cols = ", ".join([self.id_col] + [c for c, _, _ in self.fields])
        sql, params = f"SELECT {cols} FROM `{self.table}`", []
        text = self.v_search.get().strip()
        if text:
            sql += " WHERE " + " OR ".join(f"{c} LIKE %s" for c, _, _ in self.fields)
            params = [f"%{text}%"] * len(self.fields)
        sql += f" ORDER BY {self.id_col}"
        try:
            rows = self.db.query(sql, params)
        except Error as e:
            return show_db_error(e, f"load {self.table}")
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert("", "end", values=["" if v is None else v for v in r])
        self.set_status(f"{len(rows):,} {self.table} record(s) shown")

    def on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        for (col, _, _), val in zip(self.fields, values[1:]):
            self.vars[col].set(val)

    def clear_form(self):
        for v in self.vars.values():
            v.set("")
        self.tree.selection_remove(self.tree.selection())

    def _form_values(self):
        vals = [self.vars[c].get().strip() for c, _, _ in self.fields]
        if not vals[0]:
            messagebox.showwarning("Missing data", f"{self.fields[0][1]} is required.")
            return None
        if any(c == "contact_number" for c, _, _ in self.fields) and not self.vars["contact_number"].get().strip():
            messagebox.showwarning("Missing data", "Contact number is required.")
            return None
        return vals

    def _after_change(self):
        self.refresh()
        if self.on_changed:
            self.on_changed()

    def add(self):
        vals = self._form_values()
        if vals is None:
            return
        cols = ", ".join(c for c, _, _ in self.fields)
        ph = ", ".join(["%s"] * len(vals))
        try:
            self.db.execute(f"INSERT INTO `{self.table}` ({cols}) VALUES ({ph})", vals)
        except Error as e:
            return show_db_error(e, "add the record")
        self.clear_form()
        self._after_change()

    def update(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showinfo("Select a record", "Select a row to update first.")
        vals = self._form_values()
        if vals is None:
            return
        rec_id = self.tree.set(sel[0], "ID")
        sets = ", ".join(f"{c}=%s" for c, _, _ in self.fields)
        try:
            self.db.execute(f"UPDATE `{self.table}` SET {sets} WHERE {self.id_col}=%s", vals + [rec_id])
        except Error as e:
            return show_db_error(e, "update the record")
        self._after_change()

    def delete(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showinfo("Select a record", "Select a row to delete first.")
        rec_id = self.tree.set(sel[0], "ID")
        name = self.tree.item(sel[0], "values")[1]
        if not messagebox.askyesno("Delete", f"Delete \"{name}\" (ID {rec_id})?"):
            return
        try:
            self.db.execute(f"DELETE FROM `{self.table}` WHERE {self.id_col}=%s", (rec_id,))
        except Error as e:
            return show_db_error(e, "delete the record")
        self.clear_form()
        self._after_change()

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bookstore Inventory Management")
        self.db = Database()
        self.scale = apply_theme(self)
        self.geometry(f"{int(1200 * self.scale)}x{int(700 * self.scale)}")
        self.minsize(int(960 * self.scale), int(540 * self.scale))
        self.show_login()

    def show_login(self):
        self.login = Card(self, padx=40, pady=32)
        self.login.place(relx=0.5, rely=0.5, anchor="center")
        form = ttk.Frame(self.login, style="Card.TFrame")
        form.pack()

        ttk.Label(form, text="📚  Bookstore Inventory", style="Login.TLabel"
                  ).grid(row=0, column=0, columnspan=2, pady=(0, 4))
        ttk.Label(form, text="Connect to your MySQL server", style="Muted.TLabel"
                  ).grid(row=1, column=0, columnspan=2, pady=(0, 20))

        self.conn_vars = {}
        for i, (key, label) in enumerate([("host", "Host"), ("port", "Port"), ("user", "User"),
                                          ("password", "Password"), ("database", "Database")]):
            ttk.Label(form, text=label, style="Card.TLabel").grid(
                row=i + 2, column=0, sticky="w", pady=6, padx=(0, 16))
            var = tk.StringVar(value=DEFAULTS[key])
            ttk.Entry(form, textvariable=var, width=28,
                      show="*" if key == "password" else "").grid(row=i + 2, column=1, pady=6)
            self.conn_vars[key] = var

        ttk.Button(form, text="Connect", style="Primary.TButton", command=self.connect).grid(
            row=8, column=0, columnspan=2, pady=(20, 0), sticky="ew")
        self.bind("<Return>", lambda e: self.connect())

    def connect(self):
        try:
            self.db.connect(**{k: v.get().strip() if k != "password" else v.get()
                               for k, v in self.conn_vars.items()})
            self.db.query("SELECT 1 FROM `bookstoreinventory` LIMIT 1")
        except (Error, ValueError) as e:
            return messagebox.showerror(
                "Connection failed",
                f"{e}\n\nCheck that MySQL is running, the credentials are correct, and that you have "
                "imported bookstore_inventory.sql into the selected database.")
        self.unbind("<Return>")
        self.login.destroy()
        self.build_main()

    def build_main(self):
        head = ttk.Frame(self, style="Header.TFrame", padding=(24, 14))
        head.pack(side="top", fill="x")
        ttk.Label(head, text="📚  Bookstore Inventory", style="Title.TLabel").pack(anchor="w")
        ttk.Label(head, text="Books, authors, categories, publishers and suppliers",
                  style="Subtitle.TLabel").pack(anchor="w")

        self.status = tk.StringVar()
        ttk.Label(self, textvariable=self.status, style="Status.TLabel", anchor="w"
                  ).pack(side="bottom", fill="x")

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True)

        self.books_tab = BooksTab(nb, self.db, self.status.set)
        nb.add(self.books_tab, text="Books")

        def lookups_changed():
            self.books_tab.reload_categories()
            self.books_tab.refresh()

        tabs = [
            ("Authors", "authors", "author_id", [("author_name", "Author name", 400)]),
            ("Categories", "categories", "category_id", [("category_name", "Category name", 300)]),
            ("Publishers", "publisher", "publisher_id", [("publisher_name", "Publisher name", 350)]),
            ("Suppliers", "supplier", "supplier_id",
             [("supplier_name", "Supplier name", 300), ("contact_number", "Contact number", 180)]),
        ]
        for text, table, id_col, fields in tabs:
            nb.add(LookupTab(nb, self.db, self.status.set, table, id_col, fields, lookups_changed),
                   text=text)

        nb.bind("<<NotebookTabChanged>>", self._on_tab_change)
        self.nb = nb

    def _on_tab_change(self, _event=None):
        self.nb.nametowidget(self.nb.select()).refresh()


if __name__ == "__main__":
    try: 
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    App().mainloop()

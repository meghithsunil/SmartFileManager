import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil
import json
from datetime import datetime

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ============================================================
# SMART FILE ORGANIZER - PROFESSIONAL BLUE UI
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")
HISTORY_FILE = os.path.join(BASE_DIR, "history.json")

# Reference-inspired palette:
# blue / white / soft grey, with clean cards and rounded-looking spacing.
WHITE = "#FFFFFF"
BLUE = "#2457F5"
BLUE_DARK = "#1839B8"
BLUE_LIGHT = "#EEF3FF"
BLUE_SOFT = "#F5F7FF"
TEXT = "#111827"
MUTED = "#667085"
BORDER = "#E4E8F0"
GREEN = "#20C997"
RED = "#D92D20"
BLACK = "#111111"
GREY_BG = "#F7F9FC"


# ============================================================
# ROOT
# ============================================================

root = tk.Tk()
root.title("Smart File Organizer")
root.geometry("1320x820")
root.minsize(1100, 700)
root.configure(bg=WHITE)

root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(1, weight=1)


# ============================================================
# DATA
# ============================================================

def load_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except FileNotFoundError:
        messagebox.showerror(
            "Configuration Missing",
            "config.json was not found beside gui.py."
        )
        return {}
    except json.JSONDecodeError:
        messagebox.showerror(
            "Configuration Error",
            "config.json contains invalid JSON."
        )
        return {}
    except Exception as e:
        messagebox.showerror("Configuration Error", str(e))
        return {}


def load_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except FileNotFoundError:
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump([], f, indent=4)
        except Exception:
            pass
        return []
    except Exception:
        return []


categories = load_config()
history = load_history()


def save_history():
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=4)
        return True
    except Exception as e:
        messagebox.showerror("History Error", str(e))
        return False


# ============================================================
# HELPERS
# ============================================================

def human_size(size):
    if size < 1024:
        return f"{size} B"
    if size < 1024 ** 2:
        return f"{size / 1024:.1f} KB"
    if size < 1024 ** 3:
        return f"{size / (1024 ** 2):.1f} MB"
    return f"{size / (1024 ** 3):.2f} GB"


def format_date(timestamp):
    return datetime.fromtimestamp(timestamp).strftime("%d %b %Y, %H:%M")


def selected_folder():
    return folder_entry.get().strip()


def folder_is_valid():
    folder = selected_folder()
    if not os.path.isdir(folder):
        messagebox.showwarning(
            "Folder Required",
            "Please select a valid folder first."
        )
        return False
    return True


def get_category(filename):
    extension = os.path.splitext(filename)[1].lower()

    for category_name, extensions in categories.items():
        if extension in extensions:
            return category_name

    return "Others"


def collect_files(folder):
    result = []

    for current_root, folders, files in os.walk(folder):
        for filename in files:
            result.append(os.path.join(current_root, filename))

    return result


# ============================================================
# STYLES
# ============================================================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Premium.Treeview",
    background=WHITE,
    foreground=TEXT,
    fieldbackground=WHITE,
    borderwidth=0,
    rowheight=40,
    font=("Segoe UI", 10)
)

style.map(
    "Premium.Treeview",
    background=[("selected", "#E8EEFF")],
    foreground=[("selected", TEXT)]
)

style.configure(
    "Premium.Treeview.Heading",
    background="#F4F6FA",
    foreground=TEXT,
    font=("Segoe UI Semibold", 10),
    relief="flat",
    borderwidth=0,
    padding=(12, 11)
)

style.map(
    "Premium.Treeview.Heading",
    background=[("active", "#E9EDF5")]
)

style.configure(
    "Premium.TCombobox",
    padding=8,
    font=("Segoe UI", 10)
)

style.configure(
    "Premium.Vertical.TScrollbar",
    background="#C8D0DC",
    troughcolor=GREY_BG,
    borderwidth=0,
    arrowsize=12
)


# ============================================================
# HEADER
# ============================================================

header = tk.Frame(root, bg=WHITE, height=88)
header.grid(row=0, column=0, columnspan=2, sticky="ew")
header.grid_propagate(False)
header.grid_columnconfigure(0, weight=1)

header_left = tk.Frame(header, bg=WHITE)
header_left.grid(row=0, column=0, sticky="w", padx=34)

tk.Label(
    header_left,
    text="SMART FILE ORGANIZER",
    bg=WHITE,
    fg=TEXT,
    font=("Segoe UI Semibold", 20)
).pack(anchor="w")

tk.Label(
    header_left,
    text="Professional file management utility",
    bg=WHITE,
    fg=MUTED,
    font=("Segoe UI", 9)
).pack(anchor="w", pady=(3, 0))


header_right = tk.Frame(header, bg=WHITE)
header_right.grid(row=0, column=1, sticky="e", padx=34)

header_dot = tk.Label(
    header_right,
    text="●",
    bg=WHITE,
    fg=GREEN,
    font=("Segoe UI", 9)
)
header_dot.pack(side="left", padx=(0, 7))

header_status = tk.Label(
    header_right,
    text="Ready",
    bg=WHITE,
    fg=MUTED,
    font=("Segoe UI", 9)
)
header_status.pack(side="left")


def update_status(text, kind="normal"):
    header_status.config(text=text)

    if kind == "success":
        header_dot.config(fg=GREEN)
    elif kind == "error":
        header_dot.config(fg=RED)
    elif kind == "warning":
        header_dot.config(fg="#B54708")
    else:
        header_dot.config(fg=BLUE)


tk.Frame(
    root,
    bg=BORDER,
    height=1
).grid(
    row=0,
    column=0,
    columnspan=2,
    sticky="sew"
)


# ============================================================
# SIDEBAR
# ============================================================

sidebar = tk.Frame(
    root,
    bg=BLUE_DARK,
    width=238
)

sidebar.grid(
    row=1,
    column=0,
    sticky="nsew"
)

sidebar.grid_propagate(False)


# Brand
brand = tk.Frame(sidebar, bg=BLUE_DARK)
brand.pack(fill="x", padx=24, pady=(30, 25))

tk.Label(
    brand,
    text="SFO",
    bg=WHITE,
    fg=BLUE_DARK,
    font=("Segoe UI Semibold", 14),
    width=4,
    height=1
).pack(side="left")

tk.Label(
    brand,
    text="SMART FILE\nORGANIZER",
    bg=BLUE_DARK,
    fg=WHITE,
    justify="left",
    font=("Segoe UI Semibold", 9)
).pack(side="left", padx=10)


tk.Label(
    sidebar,
    text="WORKSPACE",
    bg=BLUE_DARK,
    fg="#B9C8FF",
    font=("Segoe UI Semibold", 8)
).pack(
    anchor="w",
    padx=25,
    pady=(0, 12)
)


nav_buttons = []


def set_active(button):
    for b in nav_buttons:
        b.config(
            bg=BLUE_DARK,
            fg=WHITE
        )

    button.config(
        bg="#304DB9",
        fg=WHITE
    )


def make_nav(text, command):
    b = tk.Button(
        sidebar,
        text=text,
        command=command,
        bg=BLUE_DARK,
        fg=WHITE,
        activebackground="#304DB9",
        activeforeground=WHITE,
        font=("Segoe UI", 10),
        relief="flat",
        bd=0,
        anchor="w",
        padx=25,
        pady=13,
        cursor="hand2"
    )

    b.pack(
        fill="x",
        padx=10,
        pady=2
    )

    nav_buttons.append(b)
    return b


# ============================================================
# SIDEBAR FOOTER
# ============================================================

sidebar_footer = tk.Frame(
    sidebar,
    bg=BLUE_DARK
)

sidebar_footer.pack(
    side="bottom",
    fill="x",
    padx=25,
    pady=22
)

tk.Frame(
    sidebar_footer,
    bg="#3D58C2",
    height=1
).pack(
    fill="x",
    pady=(0, 14)
)

tk.Label(
    sidebar_footer,
    text="SMART FILE ORGANIZER",
    bg=BLUE_DARK,
    fg="#C9D3FF",
    font=("Segoe UI Semibold", 8)
).pack(anchor="w")

tk.Label(
    sidebar_footer,
    text="Professional Edition  •  v1.0",
    bg=BLUE_DARK,
    fg="#91A2E9",
    font=("Segoe UI", 8)
).pack(anchor="w", pady=(3, 0))


# ============================================================
# MAIN
# ============================================================

main = tk.Frame(
    root,
    bg=GREY_BG
)

main.grid(
    row=1,
    column=1,
    sticky="nsew"
)

main.grid_columnconfigure(0, weight=1)
main.grid_rowconfigure(1, weight=1)


# ============================================================
# FOLDER CARD
# ============================================================

folder_card = tk.Frame(
    main,
    bg=WHITE,
    highlightbackground=BORDER,
    highlightthickness=1
)

folder_card.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=30,
    pady=(24, 20)
)

folder_card.grid_columnconfigure(0, weight=1)


tk.Label(
    folder_card,
    text="Selected Folder",
    bg=WHITE,
    fg=TEXT,
    font=("Segoe UI Semibold", 10)
).grid(
    row=0,
    column=0,
    columnspan=2,
    sticky="w",
    padx=20,
    pady=(16, 8)
)


folder_entry = tk.Entry(
    folder_card,
    bg=WHITE,
    fg=TEXT,
    insertbackground=BLUE,
    relief="solid",
    bd=1,
    font=("Segoe UI", 10)
)

folder_entry.grid(
    row=1,
    column=0,
    sticky="ew",
    padx=(20, 12),
    pady=(0, 18),
    ipady=8
)


def browse_folder():
    folder = filedialog.askdirectory(
        title="Select Folder"
    )

    if folder:
        folder_entry.delete(0, tk.END)
        folder_entry.insert(0, folder)

        update_status(
            "Folder selected",
            "success"
        )

        show_dashboard()


browse_button = tk.Button(
    folder_card,
    text="Browse",
    command=browse_folder,
    bg=BLUE,
    fg=WHITE,
    activebackground=BLUE_DARK,
    activeforeground=WHITE,
    font=("Segoe UI Semibold", 10),
    relief="flat",
    bd=0,
    padx=30,
    pady=9,
    cursor="hand2"
)

browse_button.grid(
    row=1,
    column=1,
    padx=(0, 20),
    pady=(0, 18)
)


# ============================================================
# CONTENT
# ============================================================

content = tk.Frame(
    main,
    bg=GREY_BG
)

content.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=30,
    pady=(0, 24)
)

content.grid_columnconfigure(0, weight=1)
content.grid_rowconfigure(1, weight=1)


def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


def section_header(title, description=""):
    frame = tk.Frame(content, bg=GREY_BG)
    frame.grid(
        row=0,
        column=0,
        sticky="ew",
        pady=(0, 18)
    )

    tk.Label(
        frame,
        text=title,
        bg=GREY_BG,
        fg=TEXT,
        font=("Segoe UI Semibold", 22)
    ).pack(anchor="w")

    if description:
        tk.Label(
            frame,
            text=description,
            bg=GREY_BG,
            fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(
            anchor="w",
            pady=(5, 0)
        )


def make_card(parent):
    return tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground=BORDER,
        highlightthickness=1
    )


def primary_button(parent, text, command):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=BLUE,
        fg=WHITE,
        activebackground=BLUE_DARK,
        activeforeground=WHITE,
        font=("Segoe UI Semibold", 10),
        relief="flat",
        bd=0,
        padx=27,
        pady=9,
        cursor="hand2"
    )


# ============================================================
# ORGANIZE
# ============================================================

def organize_files():
    folder = selected_folder()

    if not os.path.isdir(folder):
        messagebox.showwarning(
            "Folder Required",
            "Please select a valid folder first."
        )
        return

    organized = []
    errors = []

    try:
        files = os.listdir(folder)
    except OSError as e:
        messagebox.showerror("Folder Error", str(e))
        return

    for filename in files:
        source = os.path.join(folder, filename)

        if not os.path.isfile(source):
            continue

        category = get_category(filename)
        category_path = os.path.join(folder, category)

        try:
            os.makedirs(category_path, exist_ok=True)

            destination = os.path.join(
                category_path,
                filename
            )

            if os.path.exists(destination):
                name, ext = os.path.splitext(filename)
                count = 1

                while os.path.exists(destination):
                    destination = os.path.join(
                        category_path,
                        f"{name}_{count}{ext}"
                    )
                    count += 1

            shutil.move(source, destination)

            organized.append(
                (
                    filename,
                    os.path.basename(destination),
                    category
                )
            )

            history.append(
                [source, destination]
            )

        except Exception as e:
            errors.append(
                (filename, str(e))
            )

    save_history()

    show_organization_results(
        organized,
        errors
    )

    if organized:
        update_status(
            f"{len(organized)} file(s) organized",
            "success"
        )
    elif errors:
        update_status(
            "Organization completed with errors",
            "error"
        )
    else:
        update_status(
            "No files to organize",
            "warning"
        )


def show_organization_results(organized, errors):
    clear_content()

    section_header(
        "Organization Results",
        "Files have been categorized using your JSON configuration."
    )

    summary = tk.Frame(
        content,
        bg=GREY_BG
    )

    summary.grid(
        row=1,
        column=0,
        sticky="ew",
        pady=(0, 18)
    )

    summary.grid_columnconfigure(0, weight=1)
    summary.grid_columnconfigure(1, weight=1)

    data = [
        ("FILES ORGANIZED", len(organized), GREEN),
        (
            "ERRORS",
            len(errors),
            RED if errors else GREEN
        )
    ]

    for i, (title, value, color) in enumerate(data):
        c = make_card(summary)

        c.grid(
            row=0,
            column=i,
            sticky="ew",
            padx=(
                0 if i == 0 else 6,
                6 if i == 0 else 0
            )
        )

        tk.Label(
            c,
            text=title,
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI Semibold", 8)
        ).pack(
            anchor="w",
            padx=18,
            pady=(13, 3)
        )

        tk.Label(
            c,
            text=str(value),
            bg=WHITE,
            fg=color,
            font=("Segoe UI Semibold", 21)
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 13)
        )

    table = make_card(content)

    table.grid(
        row=2,
        column=0,
        sticky="nsew"
    )

    content.grid_rowconfigure(
        2,
        weight=1
    )

    table.grid_rowconfigure(0, weight=1)
    table.grid_columnconfigure(0, weight=1)

    tree = ttk.Treeview(
        table,
        columns=("original", "final", "category"),
        show="headings",
        style="Premium.Treeview"
    )

    for col, title, width in [
        ("original", "Original Name", 360),
        ("final", "Final Name", 360),
        ("category", "Category", 180)
    ]:
        tree.heading(col, text=title)
        tree.column(
            col,
            width=width,
            anchor="w"
        )

    scrollbar = ttk.Scrollbar(
        table,
        orient="vertical",
        command=tree.yview,
        style="Premium.Vertical.TScrollbar"
    )

    tree.configure(
        yscrollcommand=scrollbar.set
    )

    tree.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    scrollbar.grid(
        row=0,
        column=1,
        sticky="ns"
    )

    for row in organized:
        tree.insert(
            "",
            tk.END,
            values=row
        )


# ============================================================
# SEARCH
# ============================================================

def search_files():
    clear_content()

    section_header(
        "Search Files",
        "Search for files by name anywhere inside the selected folder."
    )

    # Fixed-height control card prevents the entry/button from
    # being vertically clipped on smaller window sizes.
    search_card = make_card(content)
    # Give the controls their own fixed-height row.
    # This prevents Tkinter from compressing/clipping the input
    # and button when the results table expands.
    content.grid_rowconfigure(1, minsize=78, weight=0)

    search_card.grid(
        row=1,
        column=0,
        sticky="ew",
        pady=(0, 16)
    )
    search_card.configure(height=62)
    search_card.grid_propagate(False)
    search_card.grid_columnconfigure(0, weight=1)
    search_card.grid_columnconfigure(1, weight=0)

    search_entry = tk.Entry(
        search_card,
        bg=WHITE,
        fg=TEXT,
        insertbackground=BLUE,
        relief="solid",
        bd=1,
        font=("Segoe UI", 11)
    )
    search_entry.grid(
        row=0,
        column=0,
        sticky="ew",
        padx=(16, 10),
        pady=11,
        ipady=8
    )

    search_button = tk.Button(
        search_card,
        text="Search",
        command=lambda: perform_search(),
        bg=BLUE,
        fg=WHITE,
        activebackground=BLUE_DARK,
        activeforeground=WHITE,
        font=("Segoe UI Semibold", 10),
        relief="flat",
        bd=0,
        width=12,
        cursor="hand2"
    )
    search_button.grid(
        row=0,
        column=1,
        padx=(0, 16),
        pady=11,
        ipadx=4,
        ipady=7
    )

    table = make_card(content)
    table.grid(
        row=2,
        column=0,
        sticky="nsew"
    )

    content.grid_rowconfigure(2, weight=1)
    table.grid_rowconfigure(0, weight=1)
    table.grid_columnconfigure(0, weight=1)

    tree = ttk.Treeview(
        table,
        columns=("name", "type", "size", "modified", "location"),
        show="headings",
        style="Premium.Treeview"
    )

    columns = [
        ("name", "File Name", 240, "w"),
        ("type", "Type", 90, "center"),
        ("size", "Size", 110, "e"),
        ("modified", "Modified", 165, "center"),
        ("location", "Location", 520, "w")
    ]

    for col, title, width, anchor in columns:
        tree.heading(col, text=title)
        tree.column(col, width=width, anchor=anchor, stretch=True)

    scrollbar = ttk.Scrollbar(
        table,
        orient="vertical",
        command=tree.yview,
        style="Premium.Vertical.TScrollbar"
    )
    tree.configure(yscrollcommand=scrollbar.set)

    tree.grid(row=0, column=0, sticky="nsew")
    scrollbar.grid(row=0, column=1, sticky="ns")

    def perform_search():
        folder = selected_folder()
        query = search_entry.get().strip().lower()

        if not os.path.isdir(folder):
            messagebox.showwarning(
                "Folder Required",
                "Please select a valid folder first."
            )
            return

        if not query:
            messagebox.showwarning(
                "Search",
                "Please enter a file name."
            )
            search_entry.focus()
            return

        for item in tree.get_children():
            tree.delete(item)

        found = 0

        for current_root, folders, files in os.walk(folder):
            for filename in files:
                if query in filename.lower():
                    path = os.path.join(current_root, filename)

                    try:
                        size = os.path.getsize(path)
                        modified = format_date(os.path.getmtime(path))
                        extension = os.path.splitext(filename)[1].lower()

                        tree.insert(
                            "",
                            tk.END,
                            values=(
                                filename,
                                extension if extension else "File",
                                human_size(size),
                                modified,
                                path
                            )
                        )
                        found += 1
                    except OSError:
                        pass

        if found:
            update_status(f"{found} file(s) found", "success")
        else:
            update_status("No matching files", "warning")

    search_entry.bind(
        "<Return>",
        lambda event: perform_search()
    )

    search_entry.focus()


# ============================================================
# SORT
# ============================================================

def sort_files():
    clear_content()

    section_header(
        "Sort Files",
        "View files ordered by name, size or modification date."
    )

    controls = make_card(content)
    # Fixed-height controls card prevents the dropdown/button
    # from being vertically clipped by the results table.
    content.grid_rowconfigure(1, minsize=78, weight=0)

    controls.grid(
        row=1,
        column=0,
        sticky="ew",
        pady=(0, 16)
    )
    controls.configure(height=62)
    controls.grid_propagate(False)

    tk.Label(
        controls,
        text="Sort by",
        bg=WHITE,
        fg=TEXT,
        font=("Segoe UI Semibold", 10)
    ).grid(
        row=0,
        column=0,
        padx=(18, 10),
        pady=10,
        sticky="w"
    )

    option = ttk.Combobox(
        controls,
        values=["Name", "Size", "Date"],
        state="readonly",
        width=18,
        style="Premium.TCombobox"
    )
    option.current(0)
    option.grid(
        row=0,
        column=1,
        padx=(0, 12),
        pady=10
    )

    sort_button = tk.Button(
        controls,
        text="Apply Sort",
        command=lambda: perform_sort(),
        bg=BLUE,
        fg=WHITE,
        activebackground=BLUE_DARK,
        activeforeground=WHITE,
        font=("Segoe UI Semibold", 10),
        relief="flat",
        bd=0,
        width=13,
        cursor="hand2"
    )
    sort_button.grid(
        row=0,
        column=2,
        padx=(0, 18),
        pady=10,
        ipadx=4,
        ipady=7
    )

    table = make_card(content)
    table.grid(
        row=2,
        column=0,
        sticky="nsew"
    )

    content.grid_rowconfigure(2, weight=1)
    table.grid_rowconfigure(0, weight=1)
    table.grid_columnconfigure(0, weight=1)

    tree = ttk.Treeview(
        table,
        columns=("name", "size", "modified", "location"),
        show="headings",
        style="Premium.Treeview"
    )

    columns = [
        ("name", "File Name", 280, "w"),
        ("size", "Size", 120, "e"),
        ("modified", "Modified", 175, "center"),
        ("location", "Location", 550, "w")
    ]

    for col, title, width, anchor in columns:
        tree.heading(col, text=title)
        tree.column(col, width=width, anchor=anchor, stretch=True)

    scrollbar = ttk.Scrollbar(
        table,
        orient="vertical",
        command=tree.yview,
        style="Premium.Vertical.TScrollbar"
    )
    tree.configure(yscrollcommand=scrollbar.set)

    tree.grid(row=0, column=0, sticky="nsew")
    scrollbar.grid(row=0, column=1, sticky="ns")

    def perform_sort():
        folder = selected_folder()

        if not os.path.isdir(folder):
            messagebox.showwarning(
                "Folder Required",
                "Please select a valid folder first."
            )
            return

        files = collect_files(folder)
        selected = option.get()

        if selected == "Name":
            files.sort(
                key=lambda p: os.path.basename(p).lower()
            )
        elif selected == "Size":
            files.sort(key=os.path.getsize)
        else:
            files.sort(key=os.path.getmtime)

        for item in tree.get_children():
            tree.delete(item)

        for path in files:
            try:
                tree.insert(
                    "",
                    tk.END,
                    values=(
                        os.path.basename(path),
                        human_size(os.path.getsize(path)),
                        format_date(os.path.getmtime(path)),
                        path
                    )
                )
            except OSError:
                pass

        update_status(
            f"{len(files)} file(s) sorted by {selected.lower()}",
            "success"
        )


# ============================================================
# ANALYTICS - DETAILED PROFESSIONAL DONUT
# ============================================================

def analytics():
    clear_content()

    section_header(
        "Folder Analytics",
        "Visual overview of the files inside the selected folder."
    )

    folder = selected_folder()

    if not os.path.isdir(folder):
        messagebox.showwarning(
            "Folder Required",
            "Please select a valid folder first."
        )
        return

    # --------------------------------------------------------
    # COLLECT CATEGORY DATA
    # --------------------------------------------------------

    category_data = {}

    for current_root, folders, files in os.walk(folder):
        for filename in files:
            category = get_category(filename)
            path = os.path.join(current_root, filename)

            try:
                size = os.path.getsize(path)
            except OSError:
                size = 0

            if category not in category_data:
                category_data[category] = {
                    "files": 0,
                    "size": 0
                }

            category_data[category]["files"] += 1
            category_data[category]["size"] += size

    total_files = sum(
        item["files"] for item in category_data.values()
    )

    total_size = sum(
        item["size"] for item in category_data.values()
    )

    # Keep the JSON/category order, but put Others last.
    ordered_categories = [
        c for c in categories.keys()
        if c in category_data
    ]

    for c in category_data:
        if c not in ordered_categories and c != "Others":
            ordered_categories.append(c)

    if "Others" in category_data:
        ordered_categories.append("Others")

    # --------------------------------------------------------
    # PROFESSIONAL MULTI-COLOR PALETTE
    # --------------------------------------------------------

    chart_colors = [
        "#2F6BFF",  # blue
        "#34B759",  # green
        "#FFB81C",  # yellow
        "#FF5A5F",  # coral/red
        "#9254DE",  # purple
        "#16A9C5",  # teal
        "#F45B9A",  # pink
        "#64748B",  # slate
        "#F97316",  # orange
        "#14B8A6"   # turquoise
    ]

    color_map = {}

    for i, category in enumerate(ordered_categories):
        color_map[category] = chart_colors[
            i % len(chart_colors)
        ]

    # --------------------------------------------------------
    # SUMMARY CARDS
    # --------------------------------------------------------

    summary = tk.Frame(
        content,
        bg=GREY_BG
    )

    summary.grid(
        row=1,
        column=0,
        sticky="ew",
        pady=(0, 18)
    )

    summary.grid_columnconfigure(0, weight=1)
    summary.grid_columnconfigure(1, weight=1)

    summary_cards = [
        ("TOTAL FILES", str(total_files), "Files detected"),
        ("TOTAL SIZE", human_size(total_size), "Storage used")
    ]

    for i, (title, value, subtitle) in enumerate(summary_cards):
        card = make_card(summary)

        card.grid(
            row=0,
            column=i,
            sticky="ew",
            padx=(
                0 if i == 0 else 6,
                6 if i == 0 else 0
            )
        )

        tk.Label(
            card,
            text=title,
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI Semibold", 8)
        ).pack(
            anchor="w",
            padx=18,
            pady=(13, 2)
        )

        tk.Label(
            card,
            text=value,
            bg=WHITE,
            fg=BLUE,
            font=("Segoe UI Semibold", 22)
        ).pack(
            anchor="w",
            padx=18
        )

        tk.Label(
            card,
            text=subtitle,
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI", 8)
        ).pack(
            anchor="w",
            padx=18,
            pady=(1, 13)
        )

    # --------------------------------------------------------
    # MAIN ANALYTICS CARD
    # --------------------------------------------------------

    analytics_card = make_card(content)

    analytics_card.grid(
        row=2,
        column=0,
        sticky="nsew"
    )

    content.grid_rowconfigure(
        2,
        weight=1
    )

    analytics_card.grid_columnconfigure(
        0,
        weight=1
    )
    analytics_card.grid_columnconfigure(
        1,
        weight=1
    )
    analytics_card.grid_rowconfigure(
        1,
        weight=1
    )

    # Header
    heading = tk.Frame(
        analytics_card,
        bg=WHITE
    )

    heading.grid(
        row=0,
        column=0,
        columnspan=2,
        sticky="ew",
        padx=22,
        pady=(18, 8)
    )

    icon_box = tk.Label(
        heading,
        text="◔",
        bg=BLUE,
        fg=WHITE,
        font=("Segoe UI Semibold", 17),
        width=3,
        height=1
    )

    icon_box.pack(
        side="left",
        padx=(0, 12)
    )

    heading_text = tk.Frame(
        heading,
        bg=WHITE
    )

    heading_text.pack(
        side="left"
    )

    tk.Label(
        heading_text,
        text="File Distribution",
        bg=WHITE,
        fg=TEXT,
        font=("Segoe UI Semibold", 15)
    ).pack(anchor="w")

    tk.Label(
        heading_text,
        text="Files grouped by category",
        bg=WHITE,
        fg=MUTED,
        font=("Segoe UI", 9)
    ).pack(
        anchor="w",
        pady=(2, 0)
    )

    if total_files == 0:
        tk.Label(
            analytics_card,
            text="No files found in the selected folder.",
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI", 11)
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            pady=80
        )

        update_status(
            "No files available for analytics",
            "warning"
        )
        return

    # --------------------------------------------------------
    # LEFT: DONUT CHART
    # --------------------------------------------------------

    chart_frame = tk.Frame(
        analytics_card,
        bg=WHITE
    )

    chart_frame.grid(
        row=1,
        column=0,
        sticky="nsew",
        padx=(15, 5),
        pady=(0, 15)
    )

    figure = Figure(
        figsize=(5.7, 4.8),
        dpi=100
    )

    figure.patch.set_facecolor(WHITE)

    ax = figure.add_subplot(111)
    ax.set_facecolor(WHITE)

    values = [
        category_data[c]["files"]
        for c in ordered_categories
    ]

    labels = ordered_categories

    colors = [
        color_map[c]
        for c in ordered_categories
    ]

    # Large, clean donut similar to the supplied reference.
    wedges, texts, autotexts = ax.pie(
        values,
        labels=None,
        colors=colors,
        startangle=90,
        counterclock=False,
        autopct=lambda pct: (
            f"{pct:.1f}%"
            if pct >= 3
            else ""
        ),
        pctdistance=0.78,
        wedgeprops={
            "width": 0.42,
            "edgecolor": WHITE,
            "linewidth": 2.5
        },
        textprops={
            "color": WHITE,
            "fontsize": 10,
            "fontweight": "bold"
        }
    )

    for text in autotexts:
        text.set_fontsize(10)
        text.set_fontweight("bold")

    # Center KPI
    ax.text(
        0,
        0.07,
        str(total_files),
        ha="center",
        va="center",
        fontsize=25,
        fontweight="bold",
        color=TEXT
    )

    ax.text(
        0,
        -0.13,
        "TOTAL FILES",
        ha="center",
        va="center",
        fontsize=8.5,
        fontweight="bold",
        color=MUTED
    )

    ax.axis("equal")

    figure.subplots_adjust(
        left=0.02,
        right=0.98,
        top=0.98,
        bottom=0.02
    )

    canvas = FigureCanvasTkAgg(
        figure,
        master=chart_frame
    )

    canvas.draw()

    canvas.get_tk_widget().pack(
        fill="both",
        expand=True
    )

    # --------------------------------------------------------
    # RIGHT: DETAILED CATEGORY TABLE
    # --------------------------------------------------------

    details = tk.Frame(
        analytics_card,
        bg=WHITE,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    details.grid(
        row=1,
        column=1,
        sticky="nsew",
        padx=(5, 20),
        pady=(0, 15)
    )

    details.grid_columnconfigure(
        2,
        weight=1
    )

    # Table header
    header_row = tk.Frame(
        details,
        bg="#F5F7FB"
    )

    header_row.grid(
        row=0,
        column=0,
        columnspan=4,
        sticky="ew"
    )

    header_row.grid_columnconfigure(
        2,
        weight=1
    )

    for column, title, width in [
        (0, "Category", 155),
        (1, "Files", 60),
        (2, "Percentage", 155),
        (3, "Size", 85)
    ]:
        tk.Label(
            header_row,
            text=title,
            bg="#F5F7FB",
            fg=MUTED,
            font=("Segoe UI Semibold", 8),
            anchor="w",
            width=width // 9
        ).grid(
            row=0,
            column=column,
            sticky="w",
            padx=8,
            pady=10
        )

    # Category rows
    max_count = max(values) if values else 1

    for row_index, category in enumerate(
        ordered_categories,
        start=1
    ):
        info = category_data[category]

        count = info["files"]
        size = info["size"]
        percentage = (
            count / total_files * 100
        )

        row = tk.Frame(
            details,
            bg=WHITE
        )

        row.grid(
            row=row_index,
            column=0,
            columnspan=4,
            sticky="ew"
        )

        row.grid_columnconfigure(
            2,
            weight=1
        )

        # Separator
        if row_index > 1:
            tk.Frame(
                row,
                bg="#EEF1F5",
                height=1
            ).grid(
                row=0,
                column=0,
                columnspan=4,
                sticky="ew"
            )

        # Category colored marker
        marker = tk.Canvas(
            row,
            width=18,
            height=18,
            bg=WHITE,
            highlightthickness=0
        )

        marker.grid(
            row=1,
            column=0,
            padx=(10, 5),
            pady=7
        )

        marker.create_oval(
            4, 4, 14, 14,
            fill=color_map[category],
            outline=color_map[category]
        )

        tk.Label(
            row,
            text=category,
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 9),
            anchor="w"
        ).grid(
            row=1,
            column=0,
            padx=(31, 5),
            sticky="w"
        )

        # File count
        tk.Label(
            row,
            text=str(count),
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI Semibold", 9),
            anchor="w"
        ).grid(
            row=1,
            column=1,
            padx=8,
            sticky="w"
        )

        # Percentage + progress bar
        percent_area = tk.Frame(
            row,
            bg=WHITE
        )

        percent_area.grid(
            row=1,
            column=2,
            sticky="ew",
            padx=8,
            pady=7
        )

        percent_area.grid_columnconfigure(
            1,
            weight=1
        )

        tk.Label(
            percent_area,
            text=f"{percentage:.1f}%",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 9),
            width=7,
            anchor="w"
        ).grid(
            row=0,
            column=0,
            sticky="w"
        )

        # Progress bar made with Canvas for precise styling.
        bar = tk.Canvas(
            percent_area,
            height=10,
            bg="#EEF1F6",
            highlightthickness=0
        )

        bar.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(2, 5)
        )

        def draw_bar(event, canvas=bar, value=count,
                     maximum=max_count,
                     color=color_map[category]):
            canvas.delete("all")

            width = max(
                2,
                int(
                    event.width
                    * value
                    / maximum
                )
            )

            canvas.create_rectangle(
                0,
                0,
                width,
                10,
                fill=color,
                outline=""
            )

        bar.bind(
            "<Configure>",
            draw_bar
        )

        # Size
        tk.Label(
            row,
            text=human_size(size),
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 9),
            anchor="e"
        ).grid(
            row=1,
            column=3,
            padx=(5, 12),
            sticky="e"
        )

    # --------------------------------------------------------
    # TIP
    # --------------------------------------------------------

    tip = tk.Frame(
        analytics_card,
        bg="#EEF5FF",
        highlightbackground="#D8E7FF",
        highlightthickness=1
    )

    tip.grid(
        row=2,
        column=0,
        columnspan=2,
        sticky="ew",
        padx=20,
        pady=(0, 18)
    )

    tk.Label(
        tip,
        text="i",
        bg="#DCEBFF",
        fg=BLUE,
        font=("Segoe UI Semibold", 11),
        width=3,
        height=1
    ).pack(
        side="left",
        padx=(10, 8),
        pady=9
    )

    tk.Label(
        tip,
        text="Tip: Use Analytics to quickly understand how files are distributed across categories.",
        bg="#EEF5FF",
        fg="#3867A8",
        font=("Segoe UI", 9),
        anchor="w"
    ).pack(
        side="left",
        padx=(0, 12),
        pady=10
    )

    update_status(
        f"Analytics generated for {total_files} file(s)",
        "success"
    )


# ============================================================
# UNDO
# ============================================================

def undo_files():
    clear_content()

    section_header(
        "Undo Organization",
        "Restore files moved during previous organization operations."
    )

    c = make_card(content)

    c.grid(
        row=1,
        column=0,
        sticky="ew"
    )

    if not history:
        tk.Label(
            c,
            text="No organization history available.",
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI", 10)
        ).pack(
            anchor="w",
            padx=20,
            pady=22
        )

        update_status(
            "Nothing to undo",
            "warning"
        )

        return

    tk.Label(
        c,
        text=f"{len(history)} file(s) available for restoration.",
        bg=WHITE,
        fg=TEXT,
        font=("Segoe UI", 10)
    ).pack(
        side="left",
        padx=20,
        pady=20
    )

    def perform_undo():
        if not messagebox.askyesno(
            "Confirm Undo",
            f"Restore {len(history)} file(s) to their original locations?"
        ):
            return

        restored = 0
        failed = 0

        for source, destination in reversed(history):
            try:
                if not os.path.exists(destination):
                    failed += 1
                    continue

                original_folder = os.path.dirname(source)
                os.makedirs(
                    original_folder,
                    exist_ok=True
                )

                if not os.path.exists(source):
                    shutil.move(
                        destination,
                        source
                    )
                else:
                    name, ext = os.path.splitext(
                        os.path.basename(source)
                    )

                    count = 1
                    new_source = source

                    while os.path.exists(new_source):
                        new_source = os.path.join(
                            original_folder,
                            f"{name}_restored_{count}{ext}"
                        )
                        count += 1

                    shutil.move(
                        destination,
                        new_source
                    )

                restored += 1

            except Exception:
                failed += 1

        history.clear()
        save_history()

        if failed:
            update_status(
                f"{restored} restored, {failed} failed",
                "warning"
            )

            messagebox.showwarning(
                "Undo Complete",
                f"{restored} file(s) restored.\n"
                f"{failed} file(s) could not be restored."
            )
        else:
            update_status(
                f"{restored} file(s) restored",
                "success"
            )

            messagebox.showinfo(
                "Undo Complete",
                f"{restored} file(s) restored successfully."
            )

        show_dashboard()

    primary_button(
        c,
        "Undo Organization",
        perform_undo
    ).pack(
        side="right",
        padx=18,
        pady=12
    )


# ============================================================
# DASHBOARD
# ============================================================

def show_dashboard():
    clear_content()

    section_header(
        "Dashboard",
        "Overview of the selected folder and available operations."
    )

    folder = selected_folder()

    total_files = 0
    total_size = 0

    if os.path.isdir(folder):
        try:
            for current_root, folders, files in os.walk(folder):
                for filename in files:
                    path = os.path.join(
                        current_root,
                        filename
                    )

                    try:
                        total_files += 1
                        total_size += os.path.getsize(path)
                    except OSError:
                        pass
        except OSError:
            pass

    summary = tk.Frame(
        content,
        bg=GREY_BG
    )

    summary.grid(
        row=1,
        column=0,
        sticky="ew",
        pady=(0, 22)
    )

    for i in range(3):
        summary.grid_columnconfigure(
            i,
            weight=1
        )

    stats = [
        (
            "FILES",
            total_files,
            "Total files detected"
        ),
        (
            "STORAGE",
            human_size(total_size),
            "Total storage used"
        ),
        (
            "UNDO HISTORY",
            len(history),
            "Available restorations"
        )
    ]

    for i, (title, value, subtitle) in enumerate(stats):
        c = make_card(summary)

        c.grid(
            row=0,
            column=i,
            sticky="ew",
            padx=(
                0 if i == 0 else 6,
                6 if i < 2 else 0
            )
        )

        tk.Label(
            c,
            text=title,
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI Semibold", 8)
        ).pack(
            anchor="w",
            padx=18,
            pady=(16, 4)
        )

        tk.Label(
            c,
            text=str(value),
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI Semibold", 22)
        ).pack(
            anchor="w",
            padx=18
        )

        tk.Label(
            c,
            text=subtitle,
            bg=WHITE,
            fg=MUTED,
            font=("Segoe UI", 8)
        ).pack(
            anchor="w",
            padx=18,
            pady=(2, 15)
        )

    quick = make_card(content)

    quick.grid(
        row=2,
        column=0,
        sticky="nsew"
    )

    content.grid_rowconfigure(
        2,
        weight=1
    )

    tk.Label(
        quick,
        text="Quick Actions",
        bg=WHITE,
        fg=TEXT,
        font=("Segoe UI Semibold", 14)
    ).pack(
        anchor="w",
        padx=22,
        pady=(22, 4)
    )

    tk.Label(
        quick,
        text="Choose an operation to manage your selected folder.",
        bg=WHITE,
        fg=MUTED,
        font=("Segoe UI", 9)
    ).pack(
        anchor="w",
        padx=22,
        pady=(0, 22)
    )

    action_row = tk.Frame(
        quick,
        bg=WHITE
    )

    action_row.pack(
        fill="x",
        padx=22
    )

    def quick_action(text, command):
        primary_button(
            action_row,
            text,
            command
        ).pack(
            side="left",
            padx=(0, 10)
        )

    quick_action(
        "Organize Files",
        organize_files
    )

    quick_action(
        "Search Files",
        search_files
    )

    quick_action(
        "Analytics",
        analytics
    )

    quick_action(
        "Undo",
        undo_files
    )


# ============================================================
# NAVIGATION BUTTONS
# ============================================================

dashboard_nav = make_nav(
    "Dashboard",
    lambda: [
        set_active(dashboard_nav),
        show_dashboard()
    ]
)

organize_nav = make_nav(
    "Organize Files",
    lambda: [
        set_active(organize_nav),
        organize_files()
    ]
)

search_nav = make_nav(
    "Search Files",
    lambda: [
        set_active(search_nav),
        search_files()
    ]
)

sort_nav = make_nav(
    "Sort Files",
    lambda: [
        set_active(sort_nav),
        sort_files()
    ]
)

analytics_nav = make_nav(
    "Analytics",
    lambda: [
        set_active(analytics_nav),
        analytics()
    ]
)

undo_nav = make_nav(
    "Undo Organization",
    lambda: [
        set_active(undo_nav),
        undo_files()
    ]
)


# ============================================================
# START
# ============================================================

show_dashboard()
set_active(dashboard_nav)

root.mainloop()

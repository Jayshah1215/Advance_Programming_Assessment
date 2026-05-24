import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
import datetime


# ── Classes ────────────────────────────────────────────────────────────────────

class User:
    def __init__(self, name: str):
        self.name = name.strip()

    def is_valid(self) -> bool:
        return len(self.name) > 0

    def __str__(self):
        return self.name


class Post:
    def __init__(self, user: User, title: str, content: str):
        self.user = user
        self.title = title.strip()
        self.content = content.strip()
        self.timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def is_valid(self) -> bool:
        return bool(self.title) and bool(self.content) and self.user.is_valid()

    def filename(self) -> str:
        safe_name  = "".join(c for c in self.user.name  if c.isalnum() or c in "-_")
        safe_title = "".join(c for c in self.title       if c.isalnum() or c in "-_ ")
        safe_title = safe_title.replace(" ", "_")
        return f"{safe_name}_{safe_title}.txt"

    def to_text(self) -> str:
        divider = "─" * 50
        return (
            f"Author : {self.user}\n"
            f"Title  : {self.title}\n"
            f"Date   : {self.timestamp}\n"
            f"{divider}\n\n"
            f"{self.content}\n"
        )


# ── File helpers ────────────────────────────────────────────────────────────────

POSTS_DIR = "miniblog_posts"

def ensure_posts_dir():
    os.makedirs(POSTS_DIR, exist_ok=True)

def save_post(post: Post) -> str:
    ensure_posts_dir()
    path = os.path.join(POSTS_DIR, post.filename())
    with open(path, "w", encoding="utf-8") as f:
        f.write(post.to_text())
    return path

def list_saved_posts() -> list[str]:
    ensure_posts_dir()
    return sorted(
        f for f in os.listdir(POSTS_DIR) if f.endswith(".txt")
    )

def read_post(filename: str) -> str:
    path = os.path.join(POSTS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


# ── GUI ────────────────────────────────────────────────────────────────────────

DARK_BG    = "#1a1a2e"
PANEL_BG   = "#16213e"
ACCENT     = "#e94560"
ACCENT2    = "#0f3460"
TEXT_LIGHT = "#eaeaea"
TEXT_MUTED = "#a0a0b0"
ENTRY_BG   = "#0d1b2a"
ENTRY_FG   = "#eaeaea"
BTN_ACTIVE = "#c73652"
FONT_TITLE = ("Georgia", 22, "bold")
FONT_LABEL = ("Segoe UI", 10)
FONT_ENTRY = ("Consolas", 11)
FONT_SMALL = ("Segoe UI", 9)


class MiniBlogApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MiniBlog")
        self.geometry("860x640")
        self.resizable(True, True)
        self.configure(bg=DARK_BG)
        self._build_ui()
        self._refresh_post_list()

    # ── Layout ─────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header bar ──
        header = tk.Frame(self, bg=ACCENT2, pady=14)
        header.pack(fill="x")

        tk.Label(
            header, text="✍  MiniBlog",
            font=FONT_TITLE, fg=ACCENT, bg=ACCENT2
        ).pack(side="left", padx=24)

        tk.Label(
            header, text="Create · Save · Read",
            font=("Segoe UI", 10, "italic"), fg=TEXT_MUTED, bg=ACCENT2
        ).pack(side="left", padx=4)

        # ── Two-column body ──
        body = tk.Frame(self, bg=DARK_BG)
        body.pack(fill="both", expand=True, padx=18, pady=14)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        self._build_left(body)
        self._build_right(body)

    def _build_left(self, parent):
        left = tk.Frame(parent, bg=PANEL_BG, bd=0, relief="flat")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(
            left, text="New Post",
            font=("Segoe UI", 13, "bold"), fg=ACCENT, bg=PANEL_BG
        ).pack(anchor="w", padx=18, pady=(14, 4))

        self._sep(left)

        # Author
        self._field_label(left, "Author Name")
        self.entry_name = self._entry(left)

        # Title
        self._field_label(left, "Post Title")
        self.entry_title = self._entry(left)

        # Content
        self._field_label(left, "Post Content")
        self.text_content = scrolledtext.ScrolledText(
            left, height=10, wrap="word",
            bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=ACCENT,
            font=FONT_ENTRY, bd=0, relief="flat",
            selectbackground=ACCENT, selectforeground="#fff",
        )
        self.text_content.pack(fill="both", expand=True, padx=18, pady=(0, 10))

        # Buttons
        btn_row = tk.Frame(left, bg=PANEL_BG)
        btn_row.pack(fill="x", padx=18, pady=(0, 14))

        self._btn(btn_row, "💾  Save Post",   self._save_post).pack(side="left", padx=(0, 8))
        self._btn(btn_row, "🗑  Clear",       self._clear_form, secondary=True).pack(side="left")

    def _build_right(self, parent):
        right = tk.Frame(parent, bg=PANEL_BG, bd=0, relief="flat")
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.rowconfigure(3, weight=2)

        tk.Label(
            right, text="Saved Posts",
            font=("Segoe UI", 13, "bold"), fg=ACCENT, bg=PANEL_BG
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(14, 4))

        self._sep(right, grid=True, row=0, col=0, after=True)

        # Listbox
        lb_frame = tk.Frame(right, bg=PANEL_BG)
        lb_frame.grid(row=1, column=0, sticky="nsew", padx=16, pady=(6, 6))

        scrollbar = tk.Scrollbar(lb_frame)
        scrollbar.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            lb_frame, yscrollcommand=scrollbar.set,
            bg=ENTRY_BG, fg=TEXT_LIGHT,
            selectbackground=ACCENT, selectforeground="#fff",
            font=FONT_ENTRY, bd=0, relief="flat",
            activestyle="none", cursor="hand2",
            highlightthickness=1, highlightcolor=ACCENT2,
        )
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)
        self.listbox.bind("<<ListboxSelect>>", self._on_select)

        # Refresh button
        ref_row = tk.Frame(right, bg=PANEL_BG)
        ref_row.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 6))
        self._btn(ref_row, "🔄  Refresh List", self._refresh_post_list, secondary=True).pack(anchor="w")

        # Preview
        tk.Label(
            right, text="Preview",
            font=("Segoe UI", 11, "bold"), fg=TEXT_MUTED, bg=PANEL_BG
        ).grid(row=3, column=0, sticky="nw", padx=16, pady=(4, 2))

        self.preview = scrolledtext.ScrolledText(
            right, height=10, wrap="word",
            bg=ENTRY_BG, fg=TEXT_MUTED,
            font=("Consolas", 10), bd=0, relief="flat",
            state="disabled",
        )
        self.preview.grid(row=4, column=0, sticky="nsew", padx=16, pady=(0, 14))
        right.rowconfigure(4, weight=2)
        right.columnconfigure(0, weight=1)

    # ── Widget helpers ──────────────────────────────────────────────────────────

    def _sep(self, parent, grid=False, row=0, col=0, after=False):
        sep = tk.Frame(parent, bg=ACCENT2, height=1)
        if grid:
            sep.grid(row=row + (1 if after else 0), column=col, sticky="ew", padx=16, pady=2)
        else:
            sep.pack(fill="x", padx=18, pady=4)

    def _field_label(self, parent, text):
        tk.Label(
            parent, text=text,
            font=FONT_LABEL, fg=TEXT_MUTED, bg=PANEL_BG
        ).pack(anchor="w", padx=18, pady=(8, 2))

    def _entry(self, parent) -> tk.Entry:
        e = tk.Entry(
            parent, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=ACCENT,
            font=FONT_ENTRY, bd=0, relief="flat",
            selectbackground=ACCENT, selectforeground="#fff",
        )
        e.pack(fill="x", padx=18, pady=(0, 4), ipady=5)
        return e

    def _btn(self, parent, text, command, secondary=False) -> tk.Button:
        bg = ACCENT2 if secondary else ACCENT
        hover_bg = "#1a3a6e" if secondary else BTN_ACTIVE

        btn = tk.Button(
            parent, text=text, command=command,
            bg=bg, fg=TEXT_LIGHT, activebackground=hover_bg,
            activeforeground="#fff", font=("Segoe UI", 10, "bold"),
            bd=0, relief="flat", padx=14, pady=7, cursor="hand2",
        )
        btn.bind("<Enter>", lambda e: btn.config(bg=hover_bg))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
        return btn

    # ── Actions ─────────────────────────────────────────────────────────────────

    def _save_post(self):
        try:
            user = User(self.entry_name.get())
            title = self.entry_title.get().strip()
            content = self.text_content.get("1.0", "end").strip()

            if not user.is_valid():
                messagebox.showwarning("Missing Field", "Please enter an author name.")
                return
            if not title:
                messagebox.showwarning("Missing Field", "Please enter a post title.")
                return
            if not content:
                messagebox.showwarning("Missing Field", "Please enter some post content.")
                return

            post = Post(user, title, content)
            path = save_post(post)
            self._refresh_post_list()
            messagebox.showinfo("Saved", f"Post saved!\n\n{os.path.basename(path)}")
            self._clear_form()

        except OSError as e:
            messagebox.showerror("File Error", f"Could not save post:\n{e}")
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error:\n{e}")

    def _clear_form(self):
        self.entry_name.delete(0, "end")
        self.entry_title.delete(0, "end")
        self.text_content.delete("1.0", "end")

    def _refresh_post_list(self):
        self.listbox.delete(0, "end")
        try:
            posts = list_saved_posts()
            for p in posts:
                self.listbox.insert("end", p)
            self._set_preview("" if posts else "No saved posts yet.")
        except OSError as e:
            messagebox.showerror("File Error", f"Could not list posts:\n{e}")

    def _on_select(self, _event=None):
        sel = self.listbox.curselection()
        if not sel:
            return
        filename = self.listbox.get(sel[0])
        try:
            content = read_post(filename)
            self._set_preview(content)
        except FileNotFoundError:
            messagebox.showerror("File Not Found", f"'{filename}' could not be found.")
            self._refresh_post_list()
        except OSError as e:
            messagebox.showerror("Read Error", f"Could not read post:\n{e}")

    def _set_preview(self, text: str):
        self.preview.config(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", text)
        self.preview.config(state="disabled")


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = MiniBlogApp()
    app.mainloop()
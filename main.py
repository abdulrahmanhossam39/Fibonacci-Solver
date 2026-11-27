"""
Fibonacci Sequence Solver
-------------------------
A modern, dark-themed, single-page Tkinter application that calculates the
Nth Fibonacci number and shows the sequence from F(0) to F(N).

Definition:
    F(0) = 0
    F(1) = 1
    F(N) = F(N-1) + F(N-2)

Only Python's standard library is used. Run with:  python main.py
"""

import sys
import tkinter as tk
from tkinter import font as tkfont

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

# Python 3.11+ limits int -> str conversion to 4300 digits by default.
# Fibonacci numbers grow quickly, so lift that limit to display big results.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

MAX_N = 50_000            # Upper bound that keeps the UI fast and memory-safe
FULL_SEQUENCE_LIMIT = 500  # Show every term up to this N; summarise beyond it
PREVIEW_HEAD = 30         # Terms shown at the start for a summarised sequence
PREVIEW_TAIL = 5          # Terms shown at the end for a summarised sequence
SHORT_RESULT_DIGITS = 24  # Results longer than this are abbreviated in the big box

# Dark theme palette
COLORS = {
    "bg": "#0d0d12",         # window background
    "card": "#17171f",       # card / panel background
    "card_border": "#2a2a38",
    "input_bg": "#0f0f16",
    "text": "#e8e8f0",
    "muted": "#8b8ba0",
    "accent": "#7c5cff",     # purple accent
    "accent_hover": "#9478ff",
    "accent_alt": "#3b82f6", # blue accent
    "secondary": "#262633",
    "secondary_hover": "#33334a",
    "error": "#ff6b81",
    "success": "#4ade80",
}


# --------------------------------------------------------------------------
# Fibonacci logic (no GUI code in this section)
# --------------------------------------------------------------------------

def fibonacci(n: int) -> int:
    """Return the Nth Fibonacci number using an efficient iterative loop.

    Runs in O(n) time and O(1) extra space. Python integers have arbitrary
    precision, so very large results never overflow.
    """
    a, b = 0, 1  # F(0), F(1)
    for _ in range(n):
        a, b = b, a + b
    return a


def fibonacci_preview(n: int):
    """Return (terms, truncated) describing the sequence F(0)..F(N).

    For small N every term is returned. For large N, storing every term would
    use a lot of memory, so only the first PREVIEW_HEAD and last PREVIEW_TAIL
    terms are kept and `truncated` is True.

    `terms` is a list of (index, value) tuples. A (None, None) entry marks
    the gap between the head and tail of a truncated sequence.
    """
    keep_all = n <= FULL_SEQUENCE_LIMIT
    head, tail = [], []

    a, b = 0, 1
    for i in range(n + 1):
        if keep_all or i < PREVIEW_HEAD:
            head.append((i, a))
        elif i > n - PREVIEW_TAIL:
            tail.append((i, a))
        a, b = b, a + b

    if keep_all:
        return head, False
    return head + [(None, None)] + tail, True


def validate_input(raw: str):
    """Validate the user's text. Returns (n, error_message).

    On success, error_message is None. On failure, n is None.
    """
    text = raw.strip()

    if not text:
        return None, "Please enter a number before calculating."

    # Negative whole number, e.g. "-5"
    if text.startswith("-") and text[1:].isascii() and text[1:].isdigit():
        return None, "Negative numbers are not allowed. Enter 0 or a positive integer."

    # Decimal number, e.g. "3.5"
    if text.count(".") == 1 and text.replace(".", "", 1).isascii() \
            and text.replace(".", "", 1).isdigit():
        return None, "Decimals are not allowed. Please enter a whole number."

    # Anything else that is not plain digits (letters, symbols, spaces inside)
    if not (text.isascii() and text.isdigit()):
        return None, "Invalid input. Use digits only (0-9) - no letters or special characters."

    n = int(text)
    if n > MAX_N:
        return None, f"That number is too large. Please enter a value up to {MAX_N:,}."

    return n, None


def format_big_number(value: int) -> str:
    """Shorten very long numbers for the large result display."""
    digits = str(value)
    if len(digits) <= SHORT_RESULT_DIGITS:
        return digits
    return f"{digits[:10]} ... {digits[-10:]}"


# --------------------------------------------------------------------------
# GUI
# --------------------------------------------------------------------------

class HoverButton(tk.Label):
    """A flat label-based button with hover effects.

    Label-based buttons render identically on Windows, macOS and Linux
    (native tk.Button ignores background colours on macOS).
    """

    def __init__(self, parent, text, command, bg, hover_bg, fg="#ffffff", **kwargs):
        super().__init__(
            parent, text=text, bg=bg, fg=fg, cursor="hand2",
            padx=22, pady=10, **kwargs,
        )
        self._bg, self._hover_bg, self._command = bg, hover_bg, command
        self.bind("<Enter>", lambda _e: self.config(bg=self._hover_bg))
        self.bind("<Leave>", lambda _e: self.config(bg=self._bg))
        self.bind("<Button-1>", lambda _e: self._command())


class FibonacciApp:
    """Main application window."""

    WIDTH, HEIGHT = 720, 800

    def __init__(self, root: tk.Tk):
        self.root = root
        self._setup_window()
        self._setup_fonts()
        self._build_ui()

    # ---- window setup ----------------------------------------------------

    def _setup_window(self):
        self.root.title("Fibonacci Sequence Solver")
        self.root.configure(bg=COLORS["bg"])
        self.root.minsize(560, 680)

        # Centre the window on the screen
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - self.WIDTH) // 2
        y = (self.root.winfo_screenheight() - self.HEIGHT) // 2
        self.root.geometry(f"{self.WIDTH}x{self.HEIGHT}+{max(x, 0)}+{max(y - 30, 0)}")

        # Pressing Enter anywhere triggers the calculation
        self.root.bind("<Return>", lambda _e: self.on_calculate())
        self.root.bind("<KP_Enter>", lambda _e: self.on_calculate())

    def _setup_fonts(self):
        family = "Segoe UI"
        available = set(tkfont.families())
        if family not in available:
            family = "Helvetica Neue" if "Helvetica Neue" in available else "Helvetica"
        self.f_title = (family, 26, "bold")
        self.f_desc = (family, 11)
        self.f_label = (family, 11, "bold")
        self.f_input = (family, 16)
        self.f_button = (family, 11, "bold")
        self.f_result = (family, 38, "bold")
        self.f_small = (family, 10)
        self.f_mono = ("Consolas" if "Consolas" in available else "Courier", 11)

    # ---- layout ------------------------------------------------------------

    def _build_ui(self):
        c = COLORS
        outer = tk.Frame(self.root, bg=c["bg"])
        outer.pack(fill="both", expand=True, padx=32, pady=(28, 12))

        # Header
        tk.Label(outer, text="Fibonacci Sequence Solver", font=self.f_title,
                 bg=c["bg"], fg=c["text"]).pack(anchor="w")
        tk.Frame(outer, bg=c["accent"], height=3, width=70).pack(anchor="w", pady=(6, 10))
        tk.Label(
            outer,
            text=("Enter a non-negative integer N to calculate the Nth Fibonacci "
                  "number and see the full sequence from F(0) to F(N)."),
            font=self.f_desc, bg=c["bg"], fg=c["muted"],
            justify="left", wraplength=640,
        ).pack(anchor="w", pady=(0, 18))

        # Input card
        input_card = self._card(outer)
        input_card.pack(fill="x")
        tk.Label(input_card, text="Enter a Number (N)", font=self.f_label,
                 bg=c["card"], fg=c["text"]).pack(anchor="w")

        # Entry with a border that lights up on focus
        self.entry_wrap = tk.Frame(input_card, bg=c["card_border"], padx=2, pady=2)
        self.entry_wrap.pack(fill="x", pady=(8, 6))
        self.entry = tk.Entry(
            self.entry_wrap, font=self.f_input, bg=c["input_bg"], fg=c["text"],
            insertbackground=c["accent_hover"], relief="flat", bd=0,
            highlightthickness=0,
        )
        self.entry.pack(fill="x", ipady=9, padx=1, pady=1)
        self.entry.bind("<FocusIn>", lambda _e: self.entry_wrap.config(bg=c["accent"]))
        self.entry.bind("<FocusOut>", lambda _e: self.entry_wrap.config(bg=c["card_border"]))
        self.entry.focus_set()

        # Validation / status message
        self.message_var = tk.StringVar(value="")
        self.message_label = tk.Label(
            input_card, textvariable=self.message_var, font=self.f_small,
            bg=c["card"], fg=c["error"], anchor="w", justify="left", wraplength=600,
        )
        self.message_label.pack(fill="x", pady=(2, 8))

        # Buttons
        btn_row = tk.Frame(input_card, bg=c["card"])
        btn_row.pack(fill="x")
        HoverButton(
            btn_row, "Calculate Result", self.on_calculate,
            bg=c["accent"], hover_bg=c["accent_hover"], font=self.f_button,
        ).pack(side="left")
        HoverButton(
            btn_row, "Clear", self.on_clear,
            bg=c["secondary"], hover_bg=c["secondary_hover"],
            fg=c["text"], font=self.f_button,
        ).pack(side="left", padx=(12, 0))

        # Output card
        output_card = self._card(outer)
        output_card.pack(fill="both", expand=True, pady=(16, 0))

        tk.Label(output_card, text="Result", font=self.f_label,
                 bg=c["card"], fg=c["text"]).pack(anchor="w")

        self.result_var = tk.StringVar(value="-")
        tk.Label(
            output_card, textvariable=self.result_var, font=self.f_result,
            bg=c["card"], fg=c["accent_alt"], wraplength=620, justify="left",
        ).pack(anchor="w", pady=(4, 0))

        self.result_info_var = tk.StringVar(value="")
        tk.Label(
            output_card, textvariable=self.result_info_var, font=self.f_small,
            bg=c["card"], fg=c["muted"], anchor="w", justify="left", wraplength=620,
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(output_card, text="Fibonacci Sequence  F(0) to F(N)",
                 font=self.f_label, bg=c["card"], fg=c["text"]).pack(anchor="w")

        # Scrollable, read-only text area for the sequence
        text_wrap = tk.Frame(output_card, bg=c["card_border"], padx=1, pady=1)
        text_wrap.pack(fill="both", expand=True, pady=(8, 0))
        self.sequence_text = tk.Text(
            text_wrap, font=self.f_mono, bg=c["input_bg"], fg=c["text"],
            relief="flat", bd=0, wrap="word", height=8, padx=10, pady=8,
            state="disabled", highlightthickness=0, cursor="arrow",
        )
        scrollbar = tk.Scrollbar(text_wrap, command=self.sequence_text.yview)
        self.sequence_text.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.sequence_text.pack(side="left", fill="both", expand=True)
        self.sequence_text.tag_configure("index", foreground=COLORS["accent_hover"])
        self.sequence_text.tag_configure("note", foreground=COLORS["muted"])
        self.sequence_text.tag_configure("last", foreground=COLORS["success"])

        # Footer
        tk.Label(
            self.root, text="Fibonacci Sequence Calculator | Python Project",
            font=self.f_small, bg=c["bg"], fg=c["muted"],
        ).pack(side="bottom", pady=(0, 14))

    def _card(self, parent) -> tk.Frame:
        """Create a rounded-look card (border + padded inner frame)."""
        border = tk.Frame(parent, bg=COLORS["card_border"], padx=1, pady=1)
        inner = tk.Frame(border, bg=COLORS["card"], padx=22, pady=18)
        inner.pack(fill="both", expand=True)
        # Return the inner frame but keep pack/grid calls applying to the border
        inner.pack_info_target = border
        inner.pack = lambda **kw: border.pack(**kw)  # type: ignore[method-assign]
        return inner

    # ---- event handlers ----------------------------------------------------

    def on_calculate(self):
        """Validate input, calculate F(N), and update the output section."""
        n, error = validate_input(self.entry.get())
        if error:
            self._show_error(error)
            return

        self._set_message("Calculating...", COLORS["muted"])
        self.root.update_idletasks()

        try:
            value = fibonacci(n)
            terms, truncated = fibonacci_preview(n)
        except MemoryError:
            self._show_error("Not enough memory for that value. Try a smaller N.")
            return

        digits = len(str(value))
        self._set_message(f"Calculated F({n}) successfully.", COLORS["success"])
        self.result_var.set(format_big_number(value))
        self.result_info_var.set(
            f"F({n}) has {digits:,} digit{'s' if digits != 1 else ''}."
            + ("  Shown abbreviated - the full value appears in the sequence below."
               if digits > SHORT_RESULT_DIGITS else "")
        )
        self._render_sequence(terms, truncated, n)

    def on_clear(self):
        """Reset the input and all output areas."""
        self.entry.delete(0, "end")
        self._set_message("", COLORS["error"])
        self.result_var.set("-")
        self.result_info_var.set("")
        self._write_sequence([])
        self.entry.focus_set()

    # ---- helpers -----------------------------------------------------------

    def _set_message(self, text: str, color: str):
        self.message_var.set(text)
        self.message_label.config(fg=color)

    def _show_error(self, text: str):
        self._set_message(text, COLORS["error"])
        self.result_var.set("-")
        self.result_info_var.set("")
        self._write_sequence([])

    def _render_sequence(self, terms, truncated, n):
        """Build the (text, tag) chunks for the sequence area."""
        chunks = []
        if truncated:
            chunks.append((f"Showing the first {PREVIEW_HEAD} and last {PREVIEW_TAIL} "
                           f"terms (N is large).\n\n", "note"))
        for index, value in terms:
            if index is None:
                chunks.append(("   ...\n", "note"))
                continue
            tag = "last" if index == n else None
            chunks.append((f"F({index}) = ", "index"))
            chunks.append((f"{value}\n", tag))
        self._write_sequence(chunks)

    def _write_sequence(self, chunks):
        """Replace the contents of the read-only sequence box."""
        self.sequence_text.config(state="normal")
        self.sequence_text.delete("1.0", "end")
        for text, tag in chunks:
            if tag:
                self.sequence_text.insert("end", text, tag)
            else:
                self.sequence_text.insert("end", text)
        self.sequence_text.config(state="disabled")
        self.sequence_text.yview_moveto(0)


def main():
    root = tk.Tk()
    FibonacciApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

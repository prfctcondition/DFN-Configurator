import os
import sys
import json
import re
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

SETTINGS_FILE = "config.json"
DEFAULT_HKS_PATH = r"D:\SteamLibrary\steamapps\common\ELDEN RING\Game\mod\action\script\c0000.hks"


class ConfigVar:
    def __init__(self, name, value, value_type, comments, line_index, modes=None):
        self.name = name
        self.value = value
        self.value_type = value_type
        self.comments = comments
        self.line_index = line_index
        self.original_value = value
        self.section = ""
        self.modes = modes or []

    @property
    def tooltip(self):
        return "\n".join(self.comments) if self.comments else ""

    @property
    def is_bool_like(self):
        return self.value_type == "bool"

    @property
    def is_mode_selector(self):
        return self.value_type == "mode"

    @property
    def is_numeric(self):
        return self.value_type == "number"


NON_SECTION_NAMES = {"MODIFY ALL OPTIONS HERE"}


def _extract_modes(comments):
    modes = []
    for c in comments:
        m = re.match(r"^(?:Mode\s+)?(\d+)\s*:\s*(.+)", c)
        if m:
            raw = m.group(2).rstrip(".").strip()
            label = f"[{m.group(1)}] {raw}"
            modes.append((int(m.group(1)), label))
    if len(modes) >= 2:
        return modes
    return []


def parse_hks(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    variables = []
    pending_comments = []
    current_section = ""
    skip_table = False

    for i, raw in enumerate(lines):
        line = raw.rstrip("\n").rstrip("\r")

        if skip_table:
            if re.match(r"^\}--\s*TABLE-END", line):
                skip_table = False
            continue

        if re.match(r"^DMN_\w+\s*=\s*\{", line):
            skip_table = True
            pending_comments = []
            continue

        section_match = re.match(r"^-{3,}\s+([A-Z].+?)\s+-{3,}$", line)
        if section_match:
            name = section_match.group(1).strip()
            if name.upper() == name and name not in NON_SECTION_NAMES:
                current_section = name
            pending_comments = []
            continue

        if re.match(r"^-{3,}\s*$", line):
            pending_comments = []
            continue

        if line.startswith("--"):
            text = line[2:].strip()
            if text:
                pending_comments.append(text)
            continue

        match = re.match(r"^(DMN_\w+)\s*=\s*(-?\d+(?:\.\d+)?)\s*$", line)
        if match:
            name = match.group(1)
            value_str = match.group(2)
            try:
                value = int(value_str)
            except ValueError:
                value = float(value_str)

            modes = _extract_modes(pending_comments)
            if modes:
                mode_values = {m[0] for m in modes}
                if len(modes) == 2 and mode_values == {0, 1}:
                    data_type = "bool"
                else:
                    data_type = "mode"
            elif value_str in ("0", "1") and (
                name.endswith("_Mode")
                or name.endswith("_VFX")
                or ("Mode 0: Disable" in " ".join(pending_comments) and "Mode 1: Enable" in " ".join(pending_comments))
            ):
                data_type = "bool"
            else:
                data_type = "number"

            var = ConfigVar(name, value, data_type, pending_comments.copy(), i, modes)
            var.section = current_section
            variables.append(var)
            pending_comments = []
            continue

        pending_comments = []

    return variables, lines


def save_hks(filepath, original_lines, variables):
    lines = original_lines.copy()

    for v in variables:
        if v.value != v.original_value:
            old_line = lines[v.line_index]
            if v.is_bool_like:
                new_val = "1" if v.value else "0"
            elif isinstance(v.value, int):
                new_val = str(v.value)
            else:
                new_val = str(v.value)
            new_line = re.sub(
                r"(DMN_\w+\s*=\s*)(-?\d+(?:\.\d+)?)",
                r"\g<1>" + new_val,
                old_line,
                count=1,
            )
            lines[v.line_index] = new_line

    with open(filepath, "w", encoding="utf-8") as f:
        f.writelines(lines)


class ConfiguratorApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Deflect Me Not Configurator")
        self.root.geometry("1050x660")
        self.root.minsize(680, 440)
        self.root.resizable(True, True)
        self.root.configure(bg="#0d0a06")

        self._setup_theme()

        self.hks_path = tk.StringVar()
        self.variables = []
        self.original_lines = []
        self.widgets = {}
        self.load_settings()

        self._build_ui()
        self.root.update_idletasks()

        path = self.hks_path.get()
        if not (path and os.path.isfile(path)):
            for candidate in (
                DEFAULT_HKS_PATH,
                os.path.join(os.path.expanduser("~"), "Desktop", "c0000.hks"),
                os.path.join(os.path.expanduser("~"), "Desktop", "c0000.txt"),
            ):
                if os.path.isfile(candidate):
                    self.hks_path.set(candidate)
                    self.save_settings()
                    break

        if self.hks_path.get() and os.path.isfile(self.hks_path.get()):
            self._load_file()
        else:
            self._set_status("Выберите файл c0000.hks для начала работы.", "info")

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _setup_theme(self):
        style = ttk.Style()

        BG = "#0d0a06"
        SURFACE = "#1a1510"
        SURFACE_LIGHT = "#2a2318"
        SURFACE_FIELD = "#1f1a12"
        GOLD = "#c7a44d"
        GOLD_DIM = "#7a6540"
        TEXT = "#f0e6d0"
        TEXT_MUTED = "#8a7a65"
        RED_ERR = "#b04040"
        GREEN_OK = "#7a9a4a"

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(".", background=BG, foreground=TEXT)
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("TButton",
            background=SURFACE_LIGHT, foreground=TEXT,
            bordercolor=GOLD_DIM, borderwidth=1,
            focusthickness=0, relief=tk.FLAT,
            padding=(14, 5),
        )
        style.map("TButton",
            background=[("active", GOLD_DIM), ("disabled", SURFACE)],
            foreground=[("active", "#ffffff"), ("disabled", TEXT_MUTED)],
            bordercolor=[("active", GOLD)],
        )
        style.configure("TEntry",
            fieldbackground=SURFACE_FIELD, foreground=TEXT,
            bordercolor=GOLD_DIM, borderwidth=1,
            insertcolor=TEXT,
        )
        style.map("TEntry",
            fieldbackground=[("readonly", SURFACE), ("disabled", BG)],
            foreground=[("readonly", TEXT_MUTED), ("disabled", TEXT_MUTED)],
        )
        style.configure("TSpinbox",
            fieldbackground=SURFACE_FIELD, foreground=TEXT,
            bordercolor=GOLD_DIM, borderwidth=1,
            arrowcolor=TEXT, insertcolor=TEXT,
        )
        style.configure("TCheckbutton",
            background=BG, foreground=TEXT,
            indicatorcolor=GOLD_DIM,
            indicatorbackground=SURFACE_LIGHT,
            indicatormargin=(0, 2, 4, 2),
        )
        style.map("TCheckbutton",
            background=[("active", BG)],
            indicatorcolor=[("selected", "#ffffff")],
            indicatorbackground=[("selected", GREEN_OK)],
        )
        style.configure("TCombobox",
            fieldbackground=SURFACE_FIELD, foreground=TEXT,
            background=SURFACE_FIELD,
            bordercolor=GOLD_DIM, borderwidth=1,
            arrowcolor=GOLD, insertcolor=TEXT,
        )
        style.map("TCombobox",
            fieldbackground=[("readonly", SURFACE_FIELD), ("!readonly", SURFACE_FIELD)],
            foreground=[("readonly", TEXT), ("!readonly", TEXT)],
            bordercolor=[("active", GOLD)],
        )
        self.root.option_add("*TCombobox*Listbox.background", SURFACE_LIGHT)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", GOLD_DIM)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
        style.configure("TSeparator", background=GOLD_DIM, bordercolor=GOLD_DIM)
        style.configure("section.TLabel", background=BG, foreground=GOLD, font=("", 11, "bold"))
        style.configure("muted.TLabel", background=BG, foreground=TEXT_MUTED)

        self._colors = {
            "bg": BG, "surface": SURFACE, "surface_light": SURFACE_LIGHT,
            "gold": GOLD, "gold_dim": GOLD_DIM,
            "text": TEXT, "text_muted": TEXT_MUTED,
            "red": RED_ERR, "green": GREEN_OK,
        }

    def load_settings(self):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                settings = json.load(f)
            self.hks_path.set(settings.get("hks_path", ""))
        except (FileNotFoundError, json.JSONDecodeError):
            self.hks_path.set("")

    def save_settings(self):
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump({"hks_path": self.hks_path.get()}, f, indent=2)

    def _build_ui(self):
        top_frame = ttk.Frame(self.root, padding=(10, 10, 10, 5))
        top_frame.pack(fill=tk.X)

        ttk.Label(top_frame, text="Файл:").pack(side=tk.LEFT)
        path_entry = ttk.Entry(top_frame, textvariable=self.hks_path, state="readonly")
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
        ttk.Button(top_frame, text="Обзор", command=self._browse_file).pack(side=tk.RIGHT)

        sep = ttk.Separator(self.root, orient=tk.HORIZONTAL)
        sep.pack(fill=tk.X, padx=10, pady=(5, 0))

        self.canvas = tk.Canvas(self.root, borderwidth=0, highlightthickness=0, bg="#0d0a06")
        self.scrollbar = ttk.Scrollbar(self.root, orient=tk.VERTICAL, command=self.canvas.yview)
        self.scroll_frame = ttk.Frame(self.canvas, style="TFrame")
        self.scroll_frame.configure(style="TFrame")

        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=(0, 5))
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=(0, 5))

        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.scroll_frame.bind("<Enter>", self._bind_mousewheel)
        self.scroll_frame.bind("<Leave>", self._unbind_mousewheel)

        bottom_frame = ttk.Frame(self.root, padding=(10, 0, 10, 10))
        bottom_frame.pack(fill=tk.X)
        bottom_frame.columnconfigure(0, weight=1)

        self.save_btn = ttk.Button(bottom_frame, text="Сохранить", command=self._save, state="disabled")
        self.save_btn.grid(row=0, column=1, padx=(0, 5))
        ttk.Button(bottom_frame, text="Сохранить как...", command=self._save_as).grid(row=0, column=2, padx=(0, 10))
        self.status_label = ttk.Label(bottom_frame, text="", style="muted.TLabel")
        self.status_label.grid(row=0, column=0, sticky=tk.W)

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _bind_mousewheel(self, event):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, event):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _browse_file(self):
        path = filedialog.askopenfilename(
            title="Выберите c0000.hks",
            filetypes=[("HKS Script", "*.hks"), ("All Files", "*.*")],
            initialdir=os.path.dirname(self.hks_path.get()) if self.hks_path.get() else DEFAULT_HKS_PATH,
        )
        if path:
            self.hks_path.set(path)
            self.save_settings()
            self._load_file()

    def _load_file(self):
        filepath = self.hks_path.get()
        if not filepath or not os.path.isfile(filepath):
            self._set_status(f"Файл не найден: {filepath}", "error")
            return

        try:
            self.variables, self.original_lines = parse_hks(filepath)
            self.save_settings()
            self._populate_ui()
            self.save_btn["state"] = "normal"
            self._set_status(f"Загружено параметров: {len(self.variables)}", "ok")
        except Exception as e:
            self._set_status(f"Ошибка чтения файла: {e}", "error")

    def _populate_ui(self):
        for w in self.scroll_frame.winfo_children():
            w.destroy()
        self.widgets.clear()

        self.scroll_frame.columnconfigure(0, weight=0)
        self.scroll_frame.columnconfigure(1, weight=1)

        last_section = None
        row = 0

        for v in self.variables:
            if v.section != last_section:
                if last_section is not None:
                    ttk.Separator(self.scroll_frame, orient=tk.HORIZONTAL).grid(
                        row=row, column=0, columnspan=2, sticky=tk.EW, pady=(10, 5)
                    )
                    row += 1
                lbl = ttk.Label(self.scroll_frame, text=v.section or "Прочее", style="section.TLabel")
                lbl.grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=(10, 2), padx=10)
                row += 1
                last_section = v.section

            name_lbl = ttk.Label(self.scroll_frame, text=v.name, anchor=tk.W)
            name_lbl.grid(row=row, column=0, sticky=tk.W, padx=(10, 5), pady=3)

            if v.is_bool_like:
                var = tk.BooleanVar(value=(v.value == 1))
                cb = ttk.Checkbutton(
                    self.scroll_frame, variable=var,
                    command=lambda v=v, var=var: self._on_bool_change(v, var),
                )
                cb.grid(row=row, column=1, sticky=tk.W, padx=5)
                self.widgets[v.name] = var

            elif v.is_mode_selector:
                labels = [label for _, label in v.modes]
                val_to_idx = {m_val: idx for idx, (m_val, _) in enumerate(v.modes)}
                idx_to_val = {idx: m_val for idx, (m_val, _) in enumerate(v.modes)}
                var = tk.StringVar(value=labels[val_to_idx.get(v.value, 0)])
                cb = ttk.Combobox(
                    self.scroll_frame, textvariable=var, values=labels,
                    state="readonly", width=80,
                )
                cb.grid(row=row, column=1, sticky=tk.EW, padx=5)
                cb.bind("<<ComboboxSelected>>", lambda e, v=v, var=var, i2v=idx_to_val: self._on_mode_change(v, var, i2v))
                self.widgets[v.name] = (var, idx_to_val)
                if v.tooltip:
                    self._set_tooltip(cb, v.tooltip)

            else:
                var = tk.StringVar(value=str(v.value))
                sb = ttk.Spinbox(
                    self.scroll_frame, textvariable=var, width=10,
                    from_=-999, to=99999, increment=1,
                )
                sb.grid(row=row, column=1, sticky=tk.W, padx=5)
                sb.bind("<FocusOut>", lambda e, v=v, var=var: self._on_spinbox_change(v, var))
                sb.bind("<Return>", lambda e, v=v, var=var: self._on_spinbox_change(v, var))
                self.widgets[v.name] = var

            if v.tooltip:
                self._set_tooltip(name_lbl, v.tooltip)

            row += 1

    def _on_bool_change(self, var, tk_var):
        var.value = 1 if tk_var.get() else 0

    def _on_mode_change(self, var, tk_var, idx_to_val):
        selected_label = tk_var.get()
        for idx, (m_val, label) in enumerate(var.modes):
            if label == selected_label:
                var.value = m_val
                break

    def _on_spinbox_change(self, var, tk_var):
        try:
            new_val = int(tk_var.get())
        except ValueError:
            try:
                new_val = float(tk_var.get())
            except ValueError:
                tk_var.set(str(var.value))
                return
        var.value = new_val

    def _set_tooltip(self, widget, text):
        tooltip = ToolTip(widget, text)

    def _save(self):
        filepath = self.hks_path.get()
        if not filepath:
            self._set_status("Укажите путь к файлу.", "error")
            return

        try:
            self._sync_values()
            backup = filepath + ".bak"
            shutil.copy2(filepath, backup)
            save_hks(filepath, self.original_lines, self.variables)
            with open(filepath, "r", encoding="utf-8") as f:
                self.original_lines = f.readlines()
            for v in self.variables:
                v.original_value = v.value
            self._set_status(f"Сохранено. Резервная копия: {os.path.basename(backup)}", "ok")
        except Exception as e:
            self._set_status(f"Ошибка сохранения: {e}", "error")

    def _save_as(self):
        filepath = filedialog.asksaveasfilename(
            title="Сохранить как...",
            defaultextension=".hks",
            filetypes=[("HKS Script", "*.hks"), ("All Files", "*.*")],
            initialdir=os.path.dirname(self.hks_path.get()) if self.hks_path.get() else "",
        )
        if not filepath:
            return
        try:
            self._sync_values()
            save_hks(filepath, self.original_lines, self.variables)
            with open(filepath, "r", encoding="utf-8") as f:
                self.original_lines = f.readlines()
            for v in self.variables:
                v.original_value = v.value
            self._set_status(f"Сохранено как: {os.path.basename(filepath)}", "ok")
        except Exception as e:
            self._set_status(f"Ошибка сохранения: {e}", "error")

    def _sync_values(self):
        for v in self.variables:
            if v.name not in self.widgets:
                continue
            tkvar = self.widgets[v.name]
            if isinstance(tkvar, tk.BooleanVar):
                v.value = 1 if tkvar.get() else 0
            elif isinstance(tkvar, tuple):
                strvar, idx_to_val = tkvar
                for idx, (m_val, label) in enumerate(v.modes):
                    if label == strvar.get():
                        v.value = m_val
                        break
            else:
                try:
                    val = int(tkvar.get())
                    v.value = val
                except ValueError:
                    try:
                        v.value = float(tkvar.get())
                    except ValueError:
                        pass

    def _set_status(self, text, level="info"):
        colors = {"ok": self._colors["green"], "error": self._colors["red"], "info": self._colors["text_muted"]}
        self.status_label.config(text=text, foreground=colors.get(level, self._colors["text_muted"]))

    def _on_close(self):
        self.root.destroy()


class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        widget.bind("<Enter>", self._show)
        widget.bind("<Leave>", self._hide)

    def _show(self, event=None):
        if self.tip_window:
            return
        x = self.widget.winfo_rootx() + 25
        y = self.widget.winfo_rooty() + 25
        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        tw.configure(bg="#2a2318")
        label = tk.Label(
            tw, text=self.text, justify=tk.LEFT,
            background="#1a1510", foreground="#f0e6d0",
            relief=tk.FLAT, borderwidth=2,
            highlightbackground="#7a6540", highlightthickness=1,
            wraplength=560, font=("Segoe UI", 9),
            padx=10, pady=7,
        )
        label.pack()

    def _hide(self, event=None):
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


def main():
    app = ConfiguratorApp()


if __name__ == "__main__":
    main()

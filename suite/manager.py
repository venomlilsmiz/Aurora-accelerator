#!/usr/bin/env python3
"""Aurora Suite Manager: read-only graphical preview (MIT, Aurora contributors)."""
import tkinter as tk
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
BG, INK, MUTED, PINK, VIOLET = "#230920", "#ffeffb", "#d7a8cc", "#fa6ac1", "#ee9bfc"
SURFACE = "#4e1c45"
COMPONENTS = (
    ("Accelerator", "Shader compilation and performance", ROOT.parent / "adaptive_engine.py"),
    ("Orbit", "Enhanced Steam interface", ROOT / "orbit" / "plugin.json"),
    ("Glass", "Aurora visual styling", ROOT / "glass" / "theme.json"),
)

def selection_plan(selected):
    return [name for name, _, _ in COMPONENTS if name in selected]

def main():
    root = tk.Tk()
    root.title("Aurora Suite Manager — Development preview")
    root.configure(bg=BG)
    root.geometry("640x560")
    root.minsize(420, 480)
    def label(parent, text, size=12, color=INK, bg=BG):
        return tk.Label(parent, text=text, font=("Sans", size), fg=color, bg=bg, anchor="w")
    label(root, "A U R O R A", 24, PINK).pack(fill="x", padx=24, pady=(20,0))
    label(root, "Suite Manager · Development preview", 12, MUTED).pack(fill="x", padx=24, pady=(0,12))
    choices = {}
    status = tk.StringVar()
    def refresh():
        names = selection_plan([n for n,v in choices.items() if v.get()])
        status.set("Selected: " + (", ".join(names) if names else "None"))
        preview.configure(state="normal" if names else "disabled")
    for name, desc, source in COMPONENTS:
        row = tk.Frame(root, bg=SURFACE, padx=12, pady=8)
        row.pack(fill="x", padx=24, pady=4)
        var = tk.BooleanVar(value=True)
        choices[name] = var
        tk.Checkbutton(row, text=name, variable=var, command=refresh, bg=SURFACE,
                       fg=INK, activebackground=SURFACE, activeforeground=PINK,
                       selectcolor=BG, font=("Sans", 14, "bold")).pack(anchor="w")
        label(row, desc + (" · Source available" if source.is_file() else " · Source missing"),
              10, MUTED, SURFACE).pack(fill="x", padx=24)
    tk.Label(root, textvariable=status, bg=BG, fg=VIOLET, wraplength=380).pack(pady=10)
    def show_plan():
        names = selection_plan([n for n,v in choices.items() if v.get()])
        from tkinter import messagebox
        from preflight import preflight
        report = preflight(names)
        lines = []
        for name, item in report.items():
            lines.append(name + ": " + item["status"].replace("_", " "))
            for check, passed in item["checks"].items():
                lines.append("  " + check.replace("_", " ") + ": " + ("found" if passed else "review"))
        messagebox.showinfo("Installation plan", "\n".join(lines) +
                            "\n\nDetection is preliminary, not a compatibility guarantee. No changes made.")
    preview = tk.Button(root, text="Preview installation plan", command=show_plan,
                        bg=PINK, fg=BG, activebackground=VIOLET, padx=12, pady=8)
    preview.pack(fill="x", padx=24)
    label(root, "Installation, updates and recovery are not enabled in this preview.", 10, MUTED).pack(padx=24,pady=12)
    refresh()
    root.mainloop()

if __name__ == "__main__":
    main()

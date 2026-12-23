#!/usr/bin/env python3
"""Aurora Suite Manager: isolated graphical package rehearsal (MIT, Aurora contributors)."""
import tkinter as tk
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
BG, INK, MUTED, PINK, VIOLET = "#230920", "#ffeffb", "#d7a8cc", "#fa6ac1", "#ee9bfc"
SURFACE = "#4e1c45"
COMPONENTS = (
    ("Accelerator", "Shader compilation and performance", ROOT / "packages" / "Aurora-Accelerator-2.1.0-alpha.1.zip"),
    ("Orbit", "Enhanced Steam interface", ROOT / "orbit" / "plugin.json"),
    ("Glass", "Aurora visual styling", ROOT / "glass" / "theme.json"),
)

def selection_plan(selected):
    return [name for name, _, _ in COMPONENTS if name in selected]

def main():
    root = tk.Tk()
    root.title("Aurora Suite Manager — Development preview")
    root.configure(bg=BG)
    root.geometry(f"640x{min(820,max(500,root.winfo_screenheight()-60))}")
    root.minsize(420, 480)
    canvas = tk.Canvas(root, bg=BG, highlightthickness=0)
    scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    content = tk.Frame(canvas, bg=BG)
    window_id = canvas.create_window((0,0), window=content, anchor="nw")
    content.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window_id,width=e.width))
    root.bind("<MouseWheel>",lambda e: canvas.yview_scroll(-1 if e.delta>0 else 1,"units"))
    root.bind("<Button-4>",lambda _e: canvas.yview_scroll(-1,"units"))
    root.bind("<Button-5>",lambda _e: canvas.yview_scroll(1,"units"))
    def label(parent, text, size=12, color=INK, bg=BG):
        return tk.Label(parent, text=text, font=("Sans", size), fg=color, bg=bg, anchor="w")
    label(content, "A U R O R A", 24, PINK).pack(fill="x", padx=24, pady=(20,0))
    label(content, "Suite Manager · Development preview", 12, MUTED).pack(fill="x", padx=24, pady=(0,12))
    choices = {}
    status = tk.StringVar()
    from target_install import TargetRehearsal
    from diagnostics import preview_text
    from capabilities import inspect, plan
    import tempfile
    from tkinter import messagebox
    rehearsal = None
    result = tk.StringVar(value="No rehearsal workspace created.")
    operation = tk.StringVar(value="install")
    def refresh():
        names = selection_plan([n for n,v in choices.items() if v.get()])
        status.set("Selected: " + (", ".join(names) if names else "None"))
        preview.configure(state="normal" if names else "disabled")
    for name, desc, source in COMPONENTS:
        row = tk.Frame(content, bg=SURFACE, padx=12, pady=8)
        row.pack(fill="x", padx=24, pady=4)
        var = tk.BooleanVar(value=True)
        choices[name] = var
        tk.Checkbutton(row, text=name, variable=var, command=refresh, bg=SURFACE,
                       fg=INK, activebackground=SURFACE, activeforeground=PINK,
                       selectcolor=BG, font=("Sans", 14, "bold")).pack(anchor="w")
        label(row, desc + (" · Source available" if source.is_file() else " · Source missing"),
              10, MUTED, SURFACE).pack(fill="x", padx=24)
    tk.Label(content, textvariable=status, bg=BG, fg=VIOLET, wraplength=380).pack(pady=10)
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
            if name == "Accelerator":
                lines.append("  Compiler: " + item["capabilities"]["compiler"] + " (not verified)")
                lines.append("  Safe mode: Steam defaults retained")
        messagebox.showinfo("Installation plan", "\n".join(lines) +
                            "\n\nDetection is preliminary, not a compatibility guarantee. No changes made.")
    preview = tk.Button(content, text="Preview installation plan", command=show_plan,
                        bg=PINK, fg=BG, activebackground=VIOLET, padx=12, pady=8)
    preview.pack(fill="x", padx=24)
    label(content, "Isolated package rehearsal · never modifies Steam", 12, VIOLET).pack(fill="x", padx=24, pady=(14,4))
    actions = tk.Frame(content, bg=BG)
    actions.pack(fill="x", padx=24)
    for action in ("install", "update", "remove"):
        tk.Radiobutton(actions, text=action.title(), variable=operation, value=action,
                       bg=BG, fg=INK, selectcolor=SURFACE, activebackground=BG,
                       activeforeground=PINK).pack(side="left")
    def run_rehearsal():
        nonlocal rehearsal
        names = selection_plan([n for n,v in choices.items() if v.get()])
        if not names:
            messagebox.showwarning("Select components", "Select at least one component.")
            return
        try:
            if rehearsal is None:
                rehearsal = TargetRehearsal.create(tempfile.gettempdir())
            report = rehearsal.action(operation.get(), names)
            result.set("Installed in test layout: " + (", ".join(report["components"]) or "None"))
        except (OSError, ValueError, RuntimeError) as error:
            messagebox.showerror("Rehearsal stopped", str(error))
    tk.Button(content, text="Run isolated rehearsal", command=run_rehearsal,
              bg=SURFACE, fg=INK, activebackground=VIOLET, padx=12, pady=8).pack(fill="x", padx=24)
    tk.Label(content, textvariable=result, bg=BG, fg=MUTED, wraplength=430).pack(padx=24,pady=8)
    experimental = tk.BooleanVar(value=False)
    tk.Checkbutton(content, text="Experimental mode planning (no live changes)", variable=experimental,
                   bg=BG, fg=INK, selectcolor=SURFACE, activebackground=BG,
                   activeforeground=PINK).pack(anchor="w", padx=24)
    def show_diagnostics():
        report = inspect()
        mode = plan(report, experimental=experimental.get())
        messagebox.showinfo("Local diagnostics preview",
                            "No data will be uploaded.\nMode: " + mode["mode"] + "\n\n" + preview_text(report))
    tk.Button(content, text="Preview local diagnostics", command=show_diagnostics,
              bg=SURFACE, fg=INK, activebackground=VIOLET, padx=12, pady=6).pack(fill="x", padx=24)
    def run_compiler_probe():
        if not experimental.get():
            messagebox.showinfo("Safe mode", "Enable experimental planning first to run a sandboxed interface check.")
            return
        from compiler_probe import probe
        # Explicit button press is required; no background probing on launch.
        result = probe(experimental=True)
        messagebox.showinfo("Compiler interface check", json.dumps(result, indent=2) +
                            "\nNo compatibility or performance claim; Steam is unchanged.")
    tk.Button(content, text="Run isolated compiler check", command=run_compiler_probe,
              bg=SURFACE, fg=INK, activebackground=VIOLET, padx=12, pady=6).pack(fill="x", padx=24)
    def review_migration():
        from migration_review import review
        names = [n for n in ("Orbit", "Glass") if choices[n].get()]
        if not names:
            messagebox.showinfo("Migration review", "Select Orbit or Glass first.")
            return
        try:
            lines = []
            for name in names:
                report = review(name)
                lines.append(name + ": " + report["state"].replace("_", " "))
                lines.append("  Changed: {changed} · Extra: {extra} · Missing: {missing} · Unsafe: {unsafe}".format(**report))
            messagebox.showinfo("Preserve existing customizations", "\n".join(lines) +
                                "\n\nReview only. Existing files are not adopted, activated, or replaced.")
        except (OSError, ValueError, RuntimeError) as error:
            messagebox.showerror("Migration review stopped", str(error))
    tk.Button(content, text="Review existing customizations", command=review_migration,
              bg=SURFACE, fg=INK, activebackground=VIOLET, padx=12, pady=6).pack(fill="x", padx=24)
    def worker_action(action):
        from worker_control import WorkerControl
        try:
            control = WorkerControl()
            if action == "status":
                report = control.status()
            else:
                if not messagebox.askyesno("Worker-only " + action,
                        "Fully exit Steam and shader jobs first. This changes only the background worker setting; existing configurations are protected. Continue?"):
                    return
                report = control.action(action, confirmed=True)
            messagebox.showinfo("Accelerator worker-only", json.dumps(report, indent=2))
        except (OSError, ValueError, RuntimeError) as error:
            messagebox.showerror("Worker action stopped", str(error))
    label(content, "Accelerator · optional 8-worker setting", 12, VIOLET).pack(fill="x", padx=24, pady=(12,4))
    worker_buttons = tk.Frame(content,bg=BG)
    worker_buttons.pack(fill="x",padx=24)
    for action in ("status","enable","disable"):
        tk.Button(worker_buttons,text=action.title(),command=lambda a=action:worker_action(a),
                  bg=SURFACE,fg=INK,activebackground=VIOLET,padx=8,pady=5).pack(side="left",expand=True,fill="x",padx=2)
    def run_live():
        names = selection_plan([n for n,v in choices.items() if v.get()])
        if not names:
            messagebox.showwarning("Select components", "Select at least one component."); return
        if not messagebox.askyesno("Confirm live file placement", "Place selected components in real user folders? Existing unmanaged components are refused. No plugin or Steam optimization is automatically activated."):
            return
        from managed_live import LiveInstaller
        try:
            info = LiveInstaller().action(operation.get(), names, confirmed=True)
            result.set("Managed live files: " + (", ".join(info["components"]) or "None"))
        except (OSError, ValueError, RuntimeError) as error:
            messagebox.showerror("Live action stopped", str(error))
    tk.Button(content, text="Apply to real folders (explicit confirmation)", command=run_live,
              bg=PINK, fg=BG, activebackground=VIOLET, padx=12,pady=6).pack(fill="x", padx=24)
    label(content, "Live files only; use the supported loader to activate.", 10, MUTED).pack(padx=24,pady=4)
    refresh()
    root.mainloop()

if __name__ == "__main__":
    main()

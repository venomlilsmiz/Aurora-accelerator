#!/usr/bin/env python3
"""Aurora Suite Manager — independent components and explicit live placement."""
import json
from pathlib import Path
import queue
import tempfile
import threading
import tkinter as tk
from tkinter import messagebox

ROOT = Path(__file__).resolve().parent
BG, INK, MUTED, PINK, VIOLET = "#230920", "#ffeffb", "#d7a8cc", "#fa6ac1", "#ee9bfc"
SURFACE, EDGE, DEEP = "#4e1c45", "#75365f", "#35132e"
GREEN = "#9debc3"
COMPONENTS = (
    ("Accelerator", "Shader compilation and performance", ROOT / "packages" / "Aurora-Accelerator-2.1.0-alpha.1.zip"),
    ("Orbit", "Gaming Mode interface · Decky required", ROOT / "orbit" / "plugin.json"),
    ("Glass", "Glass styling · Decky and CSS Loader", ROOT / "glass" / "theme.json"),
)

def selection_plan(selected):
    selected = set(selected)
    return [name for name, _, _ in COMPONENTS if name in selected]

def rounded(canvas, x, y, right, bottom, radius=16, **kwargs):
    radius = max(0, min(radius, (right-x)/2, (bottom-y)/2))
    points = [x+radius,y,right-radius,y,right,y,right,y+radius,right,bottom-radius,
              right,bottom,right-radius,bottom,x+radius,bottom,x,bottom,x,bottom-radius,x,y+radius,x,y]
    return canvas.create_polygon(points, smooth=True, splinesteps=28, **kwargs)

class Control(tk.Canvas):
    """Rounded touch target with a visible keyboard focus state."""
    def __init__(self, parent, text, command, *, height=46, primary=False, width=200):
        super().__init__(parent, width=width, height=height,bg=BG,highlightthickness=0,
                         bd=0,takefocus=1,cursor="hand2")
        self.text, self.command, self.primary = text, command, primary
        self.enabled, self.hover = True, False
        self.bind("<Configure>",self.redraw);self.bind("<FocusIn>",self.redraw);self.bind("<FocusOut>",self.redraw)
        self.bind("<Enter>",lambda e:self.set_hover(True));self.bind("<Leave>",lambda e:self.set_hover(False))
        self.bind("<Button-1>",self.activate);self.bind("<Return>",self.activate);self.bind("<space>",self.activate)
    def set_hover(self,value):
        self.hover=value;self.redraw()
    def activate(self,event=None):
        if self.enabled:
            self.focus_set();self.command()
        return "break"
    def set_enabled(self,enabled):
        self.enabled=enabled;self.configure(takefocus=int(enabled),cursor="hand2" if enabled else "arrow");self.redraw()
    def redraw(self,event=None):
        self.delete("all");w,h=self.winfo_width(),self.winfo_height()
        if w<=2 or h<=2:return
        focus=self.focus_get() is self
        color=("#ff8ed5" if self.hover else PINK) if self.primary else ("#65305b" if self.hover else DEEP)
        if not self.enabled:color="#40243b"
        rounded(self,2,2,w-2,h-2,14,fill=color,outline=INK if focus else (color if self.primary else EDGE),width=2 if focus else 1)
        self.create_text(w/2,h/2,text=self.text,fill=BG if self.primary and self.enabled else INK if self.enabled else MUTED,
                         font=("Sans",12,"bold"))

class ComponentCard(tk.Canvas):
    def __init__(self,parent,name,description,selected,callback,available=True):
        super().__init__(parent,height=75,bg=BG,highlightthickness=0,bd=0,takefocus=1,cursor="hand2")
        self.name,self.description,self.selected,self.callback,self.available=name,description,selected,callback,available
        self.bind("<Configure>",self.redraw);self.bind("<FocusIn>",self.redraw);self.bind("<FocusOut>",self.redraw)
        self.bind("<Button-1>",self.toggle);self.bind("<Return>",self.toggle);self.bind("<space>",self.toggle)
    def toggle(self,event=None):
        self.focus_set()
        if self.available:self.selected.set(not self.selected.get());self.callback()
        return "break"
    def redraw(self,event=None):
        self.delete("all");w,h=self.winfo_width(),self.winfo_height()
        if w<=2:return
        checked=self.selected.get();focus=self.focus_get() is self
        rounded(self,2,2,w-2,h-2,16,fill=SURFACE if checked else DEEP,outline=INK if focus else VIOLET if checked else EDGE,width=2 if focus else 1)
        offset=(h-75)/2
        rounded(self,14,14+offset,60,60+offset,12,fill="#71305f" if checked else "#472240",outline="")
        # Native drawing, not external artwork.
        if self.name=="Accelerator":
            self.create_polygon(38,20+offset,27,39+offset,37,39+offset,33,54+offset,48,33+offset,38,33+offset,fill="#ffd0ef",outline="")
        elif self.name=="Orbit":
            self.create_oval(25,24+offset,49,48+offset,outline="#ffd0ef",width=2)
            self.create_oval(33,32+offset,41,40+offset,fill="#ffd0ef",outline="")
            self.create_oval(44,24+offset,50,30+offset,fill="#ffd0ef",outline="")
        else:
            self.create_polygon(37,22+offset,51,36+offset,37,51+offset,23,36+offset,fill="",outline="#ffd0ef",width=2)
            self.create_line(28,36+offset,46,36+offset,fill="#ffd0ef",width=1)
        self.create_text(76,24+offset,text=self.name,anchor="w",font=("Sans",15,"bold"),fill=INK)
        self.create_text(76,48+offset,text=self.description if self.available else "Package not available",anchor="w",font=("Sans",10),fill=MUTED)
        rounded(self,w-49,24+offset,w-24,49+offset,8,fill=PINK if checked else BG,outline=VIOLET,width=1)
        if checked:self.create_line(w-43,36+offset,w-37,42+offset,w-29,31+offset,fill=BG,width=3,capstyle="round",joinstyle="round")

class ManagerApp:
    def __init__(self,root):
        self.root=root
        root.title("Aurora Suite Manager")
        root.configure(bg=BG)
        root.geometry(f"640x{min(670,max(510,root.winfo_screenheight()-60))}")
        root.minsize(480,500)
        root.protocol("WM_DELETE_WINDOW",self.close)
        self.choices={n:tk.BooleanVar(value=p.is_file()) for n,_,p in COMPONENTS}
        self.experimental=tk.BooleanVar(value=False)
        self.operation=tk.StringVar(value="install")
        self.rehearsal=None
        self.results=queue.Queue()
        self.working=False
        self.animation=0
        self.timer=None
        self.selected=[]
        self.advanced=None
        self.show_selection()
    def close(self):
        if self.working:return
        self.root.destroy()
    def clear(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer);self.timer=None
        for child in self.root.winfo_children():child.destroy()
        self.advanced=None
        self.page=tk.Frame(self.root,bg=BG)
        self.page.pack(fill="both",expand=True,padx=25,pady=16)
    @staticmethod
    def label(parent,text,size=12,color=INK,bold=False,**kw):
        return tk.Label(parent,text=text,font=("Sans",size,"bold" if bold else "normal"),fg=color,bg=BG,anchor="w",justify="left",**kw)
    def header(self, step):
        row=tk.Frame(self.page,bg=BG);row.pack(fill="x")
        self.label(row,"A U R O R A",24,PINK,True).pack(side="left")
        self.label(row,"PREVIEW",10,MUTED,True).pack(side="right")
        line=tk.Frame(self.page,bg=EDGE,height=1);line.pack(fill="x",pady=(9,9))
        self.label(self.page,step,10,VIOLET,True).pack(anchor="w")
    def names(self):
        return selection_plan(n for n,v in self.choices.items() if v.get())
    def show_selection(self):
        self.clear();self.header("SUITE MANAGER")
        self.label(self.page,"Make Aurora yours",22,INK,True).pack(anchor="w",pady=(3,1))
        self.label(self.page,"Choose the components you want to install.",11,MUTED).pack(anchor="w",pady=(0,9))
        footer=tk.Frame(self.page,bg=BG);footer.pack(side="bottom",fill="x",pady=(6,0))
        self.cards=[]
        for name,desc,source in COMPONENTS:
            card=ComponentCard(self.page,name,desc,self.choices[name],self.refresh,source.is_file())
            card.pack(fill="x",pady=3);self.cards.append(card)
        self.count=self.label(footer,"",10,MUTED);self.count.pack(anchor="w",pady=(0,5))
        buttons=tk.Frame(footer,bg=BG);buttons.pack(fill="x")
        self.advanced_button=Control(buttons,"Advanced settings",self.open_advanced,width=170)
        self.advanced_button.pack(side="left",fill="x",padx=(0,8))
        self.install_button=Control(buttons,"Install selected  →",lambda:self.confirm("install"),primary=True)
        self.install_button.pack(side="right",fill="x",expand=True)
        self.label(footer,"File installation only · Steam executables stay untouched.",10,MUTED).pack(anchor="w",pady=(6,0))
        def resize_cards(event):
            for card in self.cards:
                card.configure(height=53 if event.height<545 else 75)
        self.page.bind("<Configure>",resize_cards)
        self.refresh()
    def refresh(self):
        names=self.names()
        for card in self.cards:card.redraw()
        self.count.configure(text=f"{len(names)} of 3 components selected")
        self.install_button.set_enabled(bool(names))
    def confirm(self,action):
        names=self.names()
        if not names:
            messagebox.showinfo("Select components","Choose at least one component.",parent=self.root);return
        self.selected=names;self.pending_action=action
        self.clear();self.header("REVIEW INSTALLATION" if action=="install" else "REVIEW "+action.upper())
        self.label(self.page,f"Ready to {action}",22,INK,True).pack(anchor="w",pady=(5,3))
        self.label(self.page,"Review the selected components before continuing.",11,MUTED).pack(anchor="w",pady=(0,6))
        footer=tk.Frame(self.page,bg=BG);footer.pack(side="bottom",fill="x")
        for name in names:
            c=tk.Canvas(self.page,height=42,bg=BG,highlightthickness=0)
            c.pack(fill="x",pady=3)
            def draw(e,c=c,name=name):
                c.delete("all");rounded(c,2,2,e.width-2,e.height-2,12,fill=DEEP,outline=EDGE)
                c.create_text(16,21,text=name,fill=INK,anchor="w",font=("Sans",13,"bold"))
                c.create_text(e.width-22,21,text="✓",fill=VIOLET,anchor="e",font=("Sans",16,"bold"))
            c.bind("<Configure>",draw)
        self.label(self.page,"Your existing files are protected",13,INK,True).pack(anchor="w",pady=(14,5))
        self.label(self.page,"Existing unmanaged installations stay untouched.\nNo automatic plugin or Steam tuning activation.",11,MUTED).pack(anchor="w")
        if action=="install" and any(n in ("Orbit","Glass") for n in names):
            self.label(self.page,"Next: install Decky Loader; Glass also needs CSS Loader.",10,VIOLET,True,wraplength=430).pack(anchor="w",pady=(8,0))
        Control(footer,"Back",self.show_selection,width=125).pack(side="left",padx=(0,8))
        Control(footer,action.title()+" now",self.begin,primary=True).pack(side="right",fill="x",expand=True)
    def begin(self):
        if self.working:return
        self.working=True
        names=list(self.selected);action=self.pending_action
        self.clear();self.header("INSTALLATION IN PROGRESS")
        self.label(self.page,{"install":"Installing Aurora…","update":"Updating Aurora…","remove":"Removing Aurora files…"}[action],22,INK,True).pack(anchor="w",pady=(20,4))
        self.label(self.page,"Verifying packages and preserving existing files.",11,MUTED).pack(anchor="w")
        self.progress=tk.Canvas(self.page,height=20,bg=BG,highlightthickness=0)
        self.progress.pack(fill="x",pady=(28,15))
        self.label(self.page,"Working on  "+", ".join(names),12,VIOLET,True).pack(anchor="w",pady=(5,8))
        self.label(self.page,"Please keep this window open. No reboot is required.",11,MUTED).pack(anchor="w")
        def work():
            try:
                from managed_live import LiveInstaller
                if action=="install":
                    from install_flow import install_selected
                    report=install_selected(names,confirmed=True)
                else:
                    report=LiveInstaller().action(action,names,confirmed=True)
                self.results.put((True,report))
            except Exception as error:
                self.results.put((False,str(error)))
        threading.Thread(target=work,daemon=False).start()
        self.tick()
    def tick(self):
        self.timer=None
        try:success,payload=self.results.get_nowait()
        except queue.Empty:
            self.progress.delete("all");w=max(20,self.progress.winfo_width())
            rounded(self.progress,2,3,w-2,17,7,fill=DEEP,outline=EDGE)
            span=max(30,w*.23);x=2+(w-4-span)*(1-abs(1-(self.animation%60)/30))
            rounded(self.progress,x,4,x+span,16,6,fill=PINK,outline="")
            self.animation+=1;self.timer=self.root.after(30,self.tick);return
        self.working=False;self.complete(success,payload)
    def complete(self,success,payload):
        self.clear();self.header("COMPLETE" if success else "REVIEW REQUIRED")
        pending = list(payload.get("loader_components",[])) if success else []
        self.loader_packages = payload.get("loader_packages") if success else None
        title=({"install":"Installation files ready","update":"Update complete","remove":"Removal complete"}[self.pending_action] if success else "Operation stopped")
        self.label(self.page,title,20,INK,True).pack(anchor="w",pady=(4,5))
        footer=tk.Frame(self.page,bg=BG);footer.pack(side="bottom",fill="x")
        offer=success and self.pending_action in ("install","update") and "Accelerator" in self.selected
        if offer:
            self.label(footer,"Optional: enable Accelerator",12,INK,True).pack(anchor="w",pady=(4,2))
            self.finish_status=self.label(footer,"Fully exit Steam first. No executable changes.",10,MUTED,wraplength=420)
            self.finish_status.pack(anchor="w",pady=(0,5))
            buttons=tk.Frame(footer,bg=BG);buttons.pack(fill="x")
            self.finish_enable_button=Control(buttons,"Enable 8 workers",self.enable_from_completion,width=180)
            self.finish_enable_button.pack(side="left",padx=(0,8),fill="x",expand=True)
            Control(buttons,"Done",self.show_selection,width=110,primary=True).pack(side="right",fill="x",expand=True)
        else:
            Control(footer,"Done",self.show_selection,primary=True).pack(fill="x")
        if not success:
            self.label(self.page,str(payload),11,MUTED,wraplength=420).pack(anchor="w",pady=8)
            self.label(self.page,"No automatic retry. Review existing files and backups.",11,MUTED,wraplength=420).pack(anchor="w")
            return
        for name in self.selected:
            state="Decky activation required" if name=="Orbit" and name in pending else "CSS Loader activation required" if name=="Glass" and name in pending else "files removed" if self.pending_action=="remove" else "files ready"
            self.label(self.page,"✓  "+name+"  ·  "+state,11,GREEN if name not in pending else VIOLET,True,wraplength=420).pack(anchor="w",pady=2)
        if pending:
            self.label(self.page,"Next: activate in Gaming Mode",13,INK,True).pack(anchor="w",pady=(7,3))
            self.label(self.page,"Install Decky Loader first. Glass also needs CSS Loader." if "Glass" in pending else "Install Decky Loader first, then activate Orbit.",10,MUTED,wraplength=420).pack(anchor="w")
            Control(self.page,"Open activation guide  →",lambda:self.activation_guide(pending),height=38).pack(fill="x",pady=(5,0))
        elif not offer:
            self.label(self.page,"Backups retained. No automatic activation or tuning.",11,MUTED,wraplength=420).pack(anchor="w",pady=6)
    def enable_from_completion(self):
        report=self.worker_action("enable")
        if report and report.get("state")=="enabled":
            self.finish_status.configure(text="Enabled · restart Steam manually.",fg=GREEN)
            self.finish_enable_button.set_enabled(False)
    def previous_guide(self):
        from install_flow import latest_prepared
        self.loader_packages,pending=latest_prepared()
        if pending:self.activation_guide(pending)
        else:messagebox.showinfo("Activation guide","No prepared Orbit or Glass package found.",parent=self.parent())
    def activation_guide(self,pending):
        import webbrowser,subprocess
        top=tk.Toplevel(self.root);top.title("Aurora · Activation guide");top.configure(bg=BG)
        top.geometry("540x565")
        box=tk.Frame(top,bg=BG);box.pack(fill="both",expand=True,padx=18,pady=14)
        self.label(box,"Activate Aurora",20,INK,True).pack(anchor="w")
        self.label(box,"1. Install Decky Loader",13,INK,True).pack(anchor="w",pady=(10,2))
        self.label(box,"In Desktop Mode, follow Decky’s official instructions. Skip this if Decky is already installed.",10,MUTED,wraplength=490).pack(anchor="w")
        Control(box,"Open official Decky instructions",lambda:webbrowser.open("https://github.com/SteamDeckHomebrew/decky-loader"),height=37).pack(fill="x",pady=4)
        if "Orbit" in pending:
            self.label(box,"2. Orbit · Decky local plugin installation",13,INK,True).pack(anchor="w",pady=(8,2))
            self.label(box,"Use Decky’s supported local/developer plugin installation with the prepared Orbit ZIP. Open Orbit in Decky and enable it. Never overwrite an existing custom plugin.",10,MUTED,wraplength=490).pack(anchor="w")
        if "Glass" in pending:
            self.label(box,("3." if "Orbit" in pending else "2.")+" Glass · install CSS Loader",13,INK,True).pack(anchor="w",pady=(8,2))
            self.label(box,"In Decky’s store, install CSS Loader. In Desktop Mode copy the prepared Aurora Glass Managed folder into ~/homebrew/themes (do not overwrite). Refresh CSS Loader and enable the theme.",10,MUTED,wraplength=490).pack(anchor="w")
            Control(box,"Open CSS Loader instructions",lambda:webbrowser.open("https://docs.deckthemes.com/CSSLoader/Install/"),height=37).pack(fill="x",pady=4)
        prepared_path=self.loader_packages
        def open_files():
            try:subprocess.Popen(["xdg-open",prepared_path],start_new_session=True)
            except OSError as error:messagebox.showerror("Open prepared folder",str(error),parent=top)
        Control(box,"Open prepared packages",open_files,primary=True,height=42).pack(side="bottom",fill="x",pady=4)
        self.label(box,"Aurora does not install Decky or request admin access.",10,MUTED,wraplength=490).pack(side="bottom",anchor="w",pady=2)
    def open_advanced(self):
        if self.advanced is not None and self.advanced.winfo_exists():
            self.advanced.lift();return
        top=tk.Toplevel(self.root);self.advanced=top;top.title("Aurora · Advanced settings")
        top.geometry("540x590");top.configure(bg=BG)
        shell=tk.Frame(top,bg=BG);shell.pack(fill="both",expand=True,padx=18,pady=12)
        canvas=tk.Canvas(shell,bg=BG,highlightthickness=0);scroll=tk.Scrollbar(shell,command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set);scroll.pack(side="right",fill="y");canvas.pack(side="left",fill="both",expand=True)
        frame=tk.Frame(canvas,bg=BG);wid=canvas.create_window((0,0),window=frame,anchor="nw")
        canvas.bind("<Configure>",lambda e:canvas.itemconfigure(wid,width=e.width));frame.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
        top.bind("<MouseWheel>",lambda e:canvas.yview_scroll(-1 if e.delta>0 else 1,"units"))
        top.bind("<Button-4>",lambda e:canvas.yview_scroll(-1,"units"));top.bind("<Button-5>",lambda e:canvas.yview_scroll(1,"units"))
        self.label(frame,"Advanced settings",20,INK,True).pack(anchor="w")
        self.label(frame,"Optional controls · no automatic tuning",11,MUTED).pack(anchor="w",pady=(0,8))
        def button(text,command):Control(frame,text,command,height=40).pack(fill="x",pady=3)
        button("Review installation plan",self.show_plan)
        button("Review existing customizations",self.review_migration)
        button("Previous activation guide",self.previous_guide)
        row=tk.Frame(frame,bg=BG);row.pack(fill="x",pady=5)
        for act in ("install","update","remove"):
            tk.Radiobutton(row,text=act.title(),variable=self.operation,value=act,bg=BG,fg=INK,activebackground=BG,activeforeground=PINK,selectcolor=SURFACE).pack(side="left")
        button("Run isolated rehearsal",self.run_rehearsal)
        button("Review selected file operation",lambda:self.confirm(self.operation.get()))
        tk.Checkbutton(frame,text="Experimental mode (no automatic changes)",variable=self.experimental,bg=BG,fg=INK,activebackground=BG,activeforeground=PINK,selectcolor=SURFACE).pack(anchor="w",pady=4)
        button("Preview local diagnostics",self.show_diagnostics)
        button("Run isolated compiler check",self.run_compiler_probe)
        self.label(frame,"Accelerator · optional 8-worker setting",12,VIOLET,True).pack(anchor="w",pady=(12,5))
        r=tk.Frame(frame,bg=BG);r.pack(fill="x")
        for act in ("status","enable","disable"):
            Control(r,act.title(),lambda a=act:self.worker_action(a),width=110,height=40).pack(side="left",expand=True,fill="x",padx=2)
        self.label(frame,"Close Steam before enabling or disabling workers.",10,MUTED).pack(anchor="w",pady=7)
    def parent(self):return self.advanced if self.advanced and self.advanced.winfo_exists() else self.root
    def show_plan(self):
        from preflight import preflight
        lines=[]
        for name,item in preflight(self.names()).items():
            lines.append(name+": "+item["status"].replace("_"," "))
            lines.extend("  "+key.replace("_"," ")+": "+("found" if ok else "review") for key,ok in item["checks"].items())
            if name=="Accelerator":lines.append("  Steam defaults retained")
        messagebox.showinfo("Installation plan","\n".join(lines)+"\n\nPreliminary detection; no changes made.",parent=self.parent())
    def run_rehearsal(self):
        from target_install import TargetRehearsal
        try:
            if not self.names():raise ValueError("Choose at least one component")
            if self.rehearsal is None:self.rehearsal=TargetRehearsal.create(tempfile.gettempdir())
            report=self.rehearsal.action(self.operation.get(),self.names())
            messagebox.showinfo("Isolated rehearsal","Installed in test layout: "+(", ".join(report["components"]) or "None"),parent=self.parent())
        except (OSError,ValueError,RuntimeError) as error:messagebox.showerror("Rehearsal stopped",str(error),parent=self.parent())
    def show_diagnostics(self):
        from capabilities import inspect,plan
        from diagnostics import preview_text
        report=inspect();mode=plan(report,experimental=self.experimental.get())
        messagebox.showinfo("Local diagnostics","No data will be uploaded.\nMode: "+mode["mode"]+"\n\n"+preview_text(report),parent=self.parent())
    def run_compiler_probe(self):
        if not self.experimental.get():
            messagebox.showinfo("Safe mode","Enable experimental mode first.",parent=self.parent());return
        from compiler_probe import probe
        messagebox.showinfo("Compiler interface check",json.dumps(probe(experimental=True),indent=2)+"\nNo live tuning or performance claim.",parent=self.parent())
    def review_migration(self):
        from migration_review import review
        names=[n for n in self.names() if n in ("Glass","Orbit")]
        try:
            if not names:raise ValueError("Select Orbit or Glass first.")
            lines=[]
            for name in names:
                report=review(name);lines.append(name+": "+report["state"].replace("_"," "))
                lines.append("  Changed: {changed} · Extra: {extra} · Missing: {missing} · Unsafe: {unsafe}".format(**report))
            messagebox.showinfo("Preserve existing customizations","\n".join(lines)+"\n\nReview only; no adoption or changes.",parent=self.parent())
        except (OSError,ValueError,RuntimeError) as error:messagebox.showerror("Migration review stopped",str(error),parent=self.parent())
    def worker_action(self,action):
        from worker_control import WorkerControl
        try:
            control=WorkerControl()
            if action=="status":report=control.status()
            else:
                if not messagebox.askyesno("Worker-only "+action,"Fully exit Steam and shader jobs first. Only the background worker setting changes. Continue?",parent=self.parent()):return
                report=control.action(action,confirmed=True)
            messagebox.showinfo("Accelerator worker-only",json.dumps(report,indent=2),parent=self.parent())
            return report
        except (OSError,ValueError,RuntimeError) as error:messagebox.showerror("Worker action stopped",str(error),parent=self.parent())

def main():
    root=tk.Tk();ManagerApp(root);root.mainloop()

if __name__=="__main__":main()

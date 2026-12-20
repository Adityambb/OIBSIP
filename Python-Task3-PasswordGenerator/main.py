import argparse
import tkinter as tk
from tkinter import ttk
from password_core import Generator, SETS, strength

def cli():
    gen=Generator()
    while True:
        try:
            length=input("Length (8–128), or q: ").strip()
            if length.lower()=="q": break
            types=[k for k in SETS if input(f"Include {k}? [y/n]: ").lower()=="y"]
            print("Generated:",gen.generate(length,types))
            print("Strength:",strength(int(length),len(types)))
        except ValueError as exc: print(exc)
        except (EOFError,KeyboardInterrupt): break

def gui():
    root=tk.Tk(); root.title("Cipher • Password Generator"); root.geometry("700x565")
    root.configure(bg="#17252b")
    style=ttk.Style(root); style.theme_use("clam")
    style.configure("TFrame",background="#17252b")
    style.configure("TLabel",background="#17252b",foreground="#e7eeef",font=("Segoe UI",12))
    style.configure("TCheckbutton",background="#17252b",foreground="#e7eeef")
    f=ttk.Frame(root,padding=28); f.pack(fill="both",expand=True)
    ttk.Label(f,text="Cipher",font=("Segoe UI",28,"bold")).pack(anchor="w")
    ttk.Label(f,text="Generate a unique password. Session history is never saved.").pack(anchor="w",pady=(4,18))
    n=tk.IntVar(value=18); include={k:tk.BooleanVar(value=True) for k in SETS}
    exclude=tk.BooleanVar(value=True); display=tk.StringVar(); status=tk.StringVar(value="Ready")
    controls=ttk.Frame(f); controls.pack(fill="x")
    ttk.Label(controls,text="Length").pack(side="left")
    ttk.Spinbox(controls,from_=8,to=128,textvariable=n,width=8).pack(side="left",padx=12)
    checks=ttk.Frame(f); checks.pack(fill="x",pady=16)
    for k,v in include.items(): ttk.Checkbutton(checks,text=k.title(),variable=v).pack(side="left",padx=5)
    ttk.Checkbutton(f,text="Exclude ambiguous characters",variable=exclude).pack(anchor="w")
    ttk.Entry(f,textvariable=display,font=("Consolas",14),state="readonly").pack(fill="x",pady=12)
    bank=tk.Listbox(f,height=5,font=("Consolas",10)); bank.pack(fill="both",expand=True,pady=6)
    gen=Generator()
    def copy():
        if not display.get(): return
        try:
            import pyperclip
            pyperclip.copy(display.get())
        except Exception:
            try: root.clipboard_clear(); root.clipboard_append(display.get())
            except tk.TclError: status.set("Clipboard unavailable."); return
        status.set("Copied. Clear your clipboard after use.")
    def generate():
        try:
            picked=[k for k,v in include.items() if v.get()]
            value=gen.generate(n.get(),picked,exclude.get())
            display.set(value); bank.delete(0,"end")
            for item in gen.history: bank.insert("end",item)
            copy()
            status.set(f"{strength(n.get(),len(picked))} • {status.get()}")
        except (ValueError,tk.TclError) as e: status.set(str(e))
    buttons=ttk.Frame(f); buttons.pack(fill="x",pady=5)
    ttk.Button(buttons,text="Generate and copy",command=generate).pack(side="left")
    ttk.Button(buttons,text="Copy",command=copy).pack(side="left",padx=8)
    def clear():
        gen.history.clear(); display.set(""); bank.delete(0,"end"); status.set("Session cleared.")
    ttk.Button(buttons,text="Clear session",command=clear).pack(side="left")
    ttk.Label(f,textvariable=status,wraplength=610).pack(anchor="w")
    root.bind("<Destroy>",lambda event: gen.history.clear() if event.widget is root else None)
    root.mainloop()
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--cli",action="store_true")
    cli() if p.parse_args().cli else gui()

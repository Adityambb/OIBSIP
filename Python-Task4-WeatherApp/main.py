import argparse
import tkinter as tk
from tkinter import ttk
from threading import Thread
from queue import Queue, Empty
from weather_core import fetch_weather,convert,WeatherError

def render(w,unit):
    c=convert(w["temperature"],"C"); f=convert(w["temperature"],"F")
    rows=[f'{w["location"]}  •  {w["time"].replace("T"," ")} ({w["timezone"]})',
          f'{w["symbol"]}  {convert(w["temperature"],unit):.1f}°{unit}  |  {w["description"]}',
          f'{c:.1f}°C / {f:.1f}°F   Humidity: {w["humidity"]}%   Wind: {w["wind"]} km/h',
          "", "NEXT 6 HOURS"]
    rows += [f'{h["time"][-5:]}    {h["symbol"]}    {convert(h["temp"],unit):.1f}°{unit}   {h["description"]}' for h in w["hourly"]]
    rows += ["","5-DAY FORECAST"]
    rows += [f'{d["date"]}   {d["symbol"]}   {convert(d["low"],unit):.1f} – {convert(d["high"],unit):.1f}°{unit}  {d["description"]}' for d in w["daily"]]
    return "\n".join(rows)

def gui():
    root=tk.Tk(); root.title("Atmos • Weather Dashboard"); root.geometry("760x690"); root.configure(bg="#142b3f")
    style=ttk.Style(root); style.theme_use("clam")
    style.configure("TFrame",background="#142b3f"); style.configure("TLabel",background="#142b3f",foreground="white")
    f=ttk.Frame(root,padding=24); f.pack(fill="both",expand=True)
    ttk.Label(f,text="Atmos",font=("Segoe UI",28,"bold")).pack(anchor="w")
    ttk.Label(f,text="City or postal code • current conditions and forecasts").pack(anchor="w",pady=(2,16))
    bar=ttk.Frame(f); bar.pack(fill="x")
    query=tk.StringVar(value="Kolkata"); unit=tk.StringVar(value="C")
    entry=ttk.Entry(bar,textvariable=query); entry.pack(side="left",fill="x",expand=True,padx=(0,8))
    status=tk.StringVar(value="Enter a location to get live weather.")
    output=tk.Text(f,bg="#1f4158",fg="white",font=("Segoe UI",13),padx=18,pady=16,state="disabled",wrap="word",relief="flat")
    q=Queue(); cache=None
    def update_text(value):
        output.config(state="normal"); output.delete("1.0","end"); output.insert("1.0",value); output.config(state="disabled")
    def show():
        if cache: update_text(render(cache,unit.get()))
    def load():
        loc=query.get(); button.config(state="disabled"); status.set("Fetching live forecast…")
        def work():
            try: q.put((True,fetch_weather(loc)))
            except WeatherError as e: q.put((False,str(e)))
            except Exception: q.put((False,"Unexpected weather response. Try again."))
        Thread(target=work,daemon=True).start()
    def poll():
        nonlocal cache
        try:
            ok,value=q.get_nowait(); button.config(state="normal")
            if ok: cache=value; status.set("Live forecast from Open-Meteo"); show()
            else: cache=None; status.set(value); update_text(value)
        except Empty: pass
        root.after(100,poll)
    button=ttk.Button(bar,text="Get weather",command=load); button.pack(side="left")
    ttk.Radiobutton(bar,text="°C",variable=unit,value="C",command=show).pack(side="left",padx=4)
    ttk.Radiobutton(bar,text="°F",variable=unit,value="F",command=show).pack(side="left")
    entry.bind("<Return>",lambda e:load()); ttk.Label(f,textvariable=status,wraplength=670).pack(anchor="w",pady=9)
    output.pack(fill="both",expand=True); root.after(100,poll); root.mainloop()

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--cli",action="store_true")
    if p.parse_args().cli:
        try: print(render(fetch_weather(input("City or ZIP: ")),"C"))
        except WeatherError as exc: print(exc)
    else: gui()

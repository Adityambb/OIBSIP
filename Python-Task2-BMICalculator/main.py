"""BMI calculator. Run with --gui for optional local records and trend plots."""
import sqlite3
import sys
from pathlib import Path


def calculate(weight, height):
    try:
        kg, metres = float(weight), float(height)
    except (ValueError, TypeError):
        raise ValueError("Enter numeric values in kg and metres.") from None
    if not (0 < kg <= 1000 and 0.1 <= metres <= 3):
        raise ValueError("Use a positive weight up to 1000 kg and height from 0.1 to 3 m.")
    bmi = kg / (metres * metres)
    group = sum(bmi >= limit for limit in (18.5, 25, 30))
    return bmi, ("Underweight", "Normal", "Overweight", "Obese")[group]


def records(name, value=None, path=Path.home() / "oasis-bmi.sqlite3"):
    if not name.strip():
        raise ValueError("Enter a profile name to save or view measurements.")
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS readings(person TEXT, bmi REAL, stamp TEXT DEFAULT CURRENT_TIMESTAMP)")
            if value is not None:
                db.execute("INSERT INTO readings(person,bmi) VALUES(?,?)", (name.strip(), value))
            return db.execute("SELECT stamp,bmi FROM readings WHERE person=? ORDER BY rowid", (name.strip(),)).fetchall()
    finally:
        db.close()


def desktop():
    import tkinter as tk
    from tkinter import ttk, messagebox
    root = tk.Tk()
    root.title("Index • BMI calculator")
    frame = ttk.Frame(root, padding=24)
    frame.pack()
    fields = []
    for label in ("Profile name (for history)", "Weight in kg", "Height in metres"):
        ttk.Label(frame, text=label).pack(anchor="w")
        entry = ttk.Entry(frame, width=36)
        entry.pack(pady=6)
        fields.append(entry)
    result = tk.Label(frame, font=("Helvetica", 15))
    result.pack(pady=12)
    history = tk.Listbox(frame, width=40, height=6)

    def action(mode):
        name, weight, height = [field.get() for field in fields]
        try:
            value = None
            if mode != "Trend":
                value, category = calculate(weight, height)
                color = {"Underweight":"#915500", "Normal":"#007450", "Overweight":"#915500", "Obese":"#ad2020"}
                result.config(text=f"{value:.2f} • {category}", fg=color[category])
                if mode == "Calculate":
                    return
            rows = records(name, value)
            history.delete(0, "end")
            for stamp, score in rows:
                history.insert("end", f"{stamp} UTC     {score:.2f}")
            history.see("end")
            if mode == "Trend":
                if not rows:
                    raise ValueError("Save a reading for this profile first.")
                import matplotlib.pyplot as plt
                fig, ax = plt.subplots()
                ax.plot(range(1, len(rows)+1), [row[1] for row in rows], "o-", color="#007450")
                ax.set(title=name, xlabel="Measurement in chronological order", ylabel="BMI")
                plt.show()
        except (ValueError, sqlite3.Error, ImportError) as exc:
            messagebox.showerror("BMI calculator", str(exc))

    for mode in ("Calculate", "Save locally", "Trend"):
        ttk.Button(frame, text=mode, command=lambda m=mode: action(m)).pack(fill="x")
    history.pack(pady=10)
    root.mainloop()


if __name__ == "__main__":
    if "--gui" in sys.argv:
        desktop()
    else:
        while True:
            try:
                score, label = calculate(input("Weight (kg): "), input("Height (m): "))
                print(f"BMI {score:.2f} • {label}")
                break
            except ValueError as error:
                print(error)

# Index • BMI Calculator

Run `python main.py` with Python 3.11+ and enter weight in kilograms and height in metres. The program divides kg by squared metres, compares the unrounded result to 18.5, 25 and 30, then prints two decimals. Invalid numbers trigger another prompt. See [sample output](output.txt).

For the desktop interface install Tk and `python -m pip install matplotlib`, then run `python main.py --gui`. Calculate without saving or enter a profile and choose Save locally. Trend plots readings in chronological order. The optional SQLite file ~/oasis-bmi.sqlite3 is unencrypted and shared by local profiles. Use sample data only. Delete that file to remove all local history.

[Browser calculator](https://adityambb.github.io/OIBSIP/?app=bmi) uses the same formula with temporary history. This is an educational example for adults and cannot diagnose health conditions.

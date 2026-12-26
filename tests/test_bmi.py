from runpy import run_path
from pathlib import Path
import tempfile

app = run_path(str(Path(__file__).resolve().parents[1] / "Python-Task2-BMICalculator/main.py"))


def test_boundaries():
    for kg, label in [(18.4,"Underweight"),(18.5,"Normal"),(25,"Overweight"),(30,"Obese")]:
        assert app["calculate"](kg, 1) == (kg, label)
    assert round(app["calculate"](70, 1.75)[0], 2) == 22.86


def test_invalid():
    for bad in ("nan", "abc", "inf", "-1", "0"):
        for pair in ((bad, 1.7), (70, bad)):
            try:
                app["calculate"](*pair)
            except ValueError:
                continue
            raise AssertionError(pair)


def test_history():
    with tempfile.TemporaryDirectory() as folder:
        db = Path(folder) / "test.db"
        app["records"]("A", 22, db)
        app["records"]("B", 20, db)
        assert [r[1] for r in app["records"]("A", 23, db)] == [22, 23]

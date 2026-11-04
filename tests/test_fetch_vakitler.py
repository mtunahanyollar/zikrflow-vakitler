import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from fetch_vakitler import WINDOW_DAYS, build_days, parse_table


class ParseTableTests(unittest.TestCase):
    def test_parses_annual_table(self):
        html = (Path(__file__).parent / "fixtures" / "ankara.html").read_text(encoding="utf-8")
        days = parse_table(html, "tab-2")
        self.assertEqual(len(days), 2)
        self.assertEqual(days[0]["t"], "2026-09-25")
        self.assertEqual(days[0]["imsak"], "05:08")
        self.assertEqual(days[1]["yatsi"], "20:04")

    def test_ignores_other_tabs(self):
        html = '<article id="tab-1"><table><tr><td>25 Eylül 2026</td><td>x</td><td>00:00</td></tr></table></article>'
        self.assertEqual(parse_table(html, "tab-2"), [])


def row(day: str, imsak: str) -> str:
    return f"<tr><td>{day}</td><td>h</td><td>{imsak}</td><td>06:00</td><td>12:00</td><td>15:00</td><td>17:00</td><td>18:30</td></tr>"


def page(monthly: list[str], yearly: list[str]) -> str:
    return f'<article id="tab-1"><table>{"".join(monthly)}</table></article><article id="tab-2"><table>{"".join(yearly)}</table></article>'


class BuildDaysTests(unittest.TestCase):
    def test_merges_tables_from_today_and_prefers_monthly(self):
        html = page(
            [row("4 Kasım 2026", "06:01"), row("5 Kasım 2026", "06:02")],
            [row("3 Kasım 2026", "05:00"), row("4 Kasım 2026", "05:00"), row("6 Kasım 2026", "06:03")],
        )
        days, source = build_days(html, date(2026, 11, 4))
        self.assertEqual([day["t"] for day in days], ["2026-11-04", "2026-11-05", "2026-11-06"])
        self.assertEqual(days[0]["imsak"], "06:01")
        self.assertEqual(source, "tab-1+tab-2")

    def test_caps_window(self):
        yearly = [row(f"{d} Kasım 2026", "06:00") for d in range(1, 31)] + [row(f"{d} Aralık 2026", "06:00") for d in range(1, 32)]
        days, source = build_days(page([], yearly), date(2026, 11, 4))
        self.assertEqual(days[0]["t"], "2026-11-04")
        self.assertEqual(len(days), min(WINDOW_DAYS, 58))
        self.assertEqual(source, "tab-2")

    def test_next_year_table_falls_back_to_monthly(self):
        html = page([row("4 Kasım 2026", "06:01")], [row("1 Şubat 2027", "06:50")])
        days, source = build_days(html, date(2026, 11, 4))
        self.assertEqual([day["t"] for day in days], ["2026-11-04"])
        self.assertEqual(source, "tab-1")

    def test_rejects_page_without_today(self):
        with self.assertRaises(ValueError):
            build_days(page([row("3 Kasım 2026", "06:01")], []), date(2026, 11, 4))

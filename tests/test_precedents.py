"""Tests for the precedent-transactions analysis.

Run:  python -m unittest discover -s tests -v     (pytest also collects these)
"""
import re
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import precedents as p  # noqa: E402

ROWS = p.with_multiples(p.load())


class MultipleCalculations(unittest.TestCase):
    def test_multiple_is_ev_over_metric(self):
        self.assertAlmostEqual(p.multiple(1000.0, 50.0), 20.0)

    def test_multiple_is_blank_when_an_input_is_missing_or_not_positive(self):
        for ev, metric in ((None, 50.0), (1000.0, None), (1000.0, 0.0), (1000.0, -5.0)):
            self.assertIsNone(p.multiple(ev, metric))

    def test_quartile_matches_excel_quartile_inc(self):
        v = [11.0, 14.0, 15.0, 28.0]                      # Excel: QUARTILE = 13.25, 14.5, 18.25
        self.assertAlmostEqual(p.quartile(v, 0.25), 13.25)
        self.assertAlmostEqual(p.quartile(v, 0.50), 14.5)
        self.assertAlmostEqual(p.quartile(v, 0.75), 18.25)
        self.assertAlmostEqual(p.quartile([7.0], 0.75), 7.0)
        self.assertAlmostEqual(p.quartile([3.0, 1.0, 2.0], 0.5), 2.0)

    def test_summary_ignores_blanks(self):
        s = p.summary([None, 10.0, None, 20.0, 30.0])
        self.assertEqual((s["n"], s["low"], s["median"], s["high"]), (3, 10.0, 20.0, 30.0))

    def test_position_bands(self):
        v = [10.0, 20.0, 30.0, 40.0, 50.0]
        self.assertEqual(p.position(5.0, v)["band"], "below the low")
        self.assertEqual(p.position(25.0, v)["band"], "between the 25th percentile and the median")
        self.assertEqual(p.position(45.0, v)["band"], "between the 75th percentile and the high")
        self.assertEqual(p.position(60.0, v)["band"], "above the high")
        pos = p.position(45.0, v)
        self.assertEqual((pos["below"], pos["n"]), (4, 5))
        self.assertAlmostEqual(pos["vs_median"], 0.5)


class DealTable(unittest.TestCase):
    def test_every_row_has_a_source_url_and_date(self):
        self.assertTrue(ROWS)
        for r in ROWS:
            self.assertRegex(r["source_url"], r"^https://\S+$", r["target"])
            date.fromisoformat(r["source_date"])
            date.fromisoformat(r["announcement_date"])

    def test_stored_multiples_equal_ev_over_metric(self):
        for r in ROWS:
            for stored, calc in (("ev_ebitda", "calc_ev_ebitda"), ("ev_sales", "calc_ev_sales")):
                if r[calc] is None:
                    self.assertIsNone(r[stored], f"{r['target']}: {stored} present without EV and metric")
                else:
                    self.assertIsNotNone(r[stored], f"{r['target']}: {stored} missing")
                    self.assertAlmostEqual(r[stored], r[calc], delta=0.005, msg=r["target"])

    def test_ev_equals_equity_plus_net_debt_where_both_are_given(self):
        for r in ROWS:
            eq, nd, ev = r["implied_equity_value_100pct_inr_cr"], r["net_debt_inr_cr"], r["implied_ev_inr_cr"]
            if eq is not None and nd is not None:
                self.assertAlmostEqual(ev, eq + nd, delta=0.011, msg=r["target"])

    def test_single_price_partial_stake_grosses_up_to_equity_value(self):
        jb = next(r for r in ROWS if r["target"].startswith("J.B. Chemicals"))
        self.assertAlmostEqual(jb["consideration_inr_cr"] / (jb["stake_acquired_pct"] / 100),
                               jb["implied_equity_value_100pct_inr_cr"], delta=0.5)

    def test_revenue_only_deals_say_so_in_notes(self):
        for r in ROWS:
            if r["calc_ev_sales"] is not None and r["calc_ev_ebitda"] is None:
                self.assertIn("EV/Sales only", r["notes"], r["target"])

    def test_blank_multiples_are_explained(self):
        for r in ROWS:
            if r["calc_ev_sales"] is None and r["calc_ev_ebitda"] is None:
                self.assertIn("Needs manual entry", r["notes"], r["target"])

    def test_no_placeholder_text_in_numeric_cells(self):
        raw = p.CSV.read_text(encoding="utf-8")
        self.assertIsNone(re.search(r",(n/?a|tbd|est\.?|~\d)", raw, flags=re.I))


class SubjectDeal(unittest.TestCase):
    def test_subject_multiple_is_the_models_25_2x(self):
        s = p.subject_multiples()
        self.assertAlmostEqual(s["ev_ebitda"], 25.18, delta=0.01)
        self.assertAlmostEqual(s["ev_ebitda"], s["implied_ev"] / 1032.0)

    def test_position_is_consistent_with_the_summary(self):
        a = p.analyse()
        for key in ("ev_ebitda", "ev_sales"):
            s, pos, subj = a[key], a["pos_" + key], a["subject"][key]
            self.assertEqual(pos["n"], s["n"])
            self.assertEqual(pos["below"], sum(1 for r in a["rows"] if r["calc_" + key] is not None
                                               and r["calc_" + key] < subj))
            self.assertLessEqual(s["low"], s["q1"])
            self.assertLessEqual(s["q1"], s["median"])
            self.assertLessEqual(s["median"], s["q3"])
            self.assertLessEqual(s["q3"], s["high"])


if __name__ == "__main__":
    unittest.main()

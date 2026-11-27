"""Tests for the published outputs: the tearsheet, the cross-check figures and the README's numbers.

These read the committed workbook's cached values, so they run without Excel (and in CI).
Run:  python -m pytest -q
"""
import csv
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import build_tearsheet as ts  # noqa: E402
import verify  # noqa: E402

M = ts.load()          # also fails if the workbook disagrees with verify.py
REF = verify.model()
README = (ROOT / "README.md").read_text(encoding="utf-8")


class Workbook(unittest.TestCase):
    def test_workbook_outputs_match_the_independent_calculation(self):
        for k in ("consid", "implied_ev", "new_debt", "new_shares", "acc27", "acc28", "cash_acc27", "cash_acc28",
                  "breakeven27", "breakeven28", "lev26"):
            self.assertAlmostEqual(M[k], REF[k], delta=1e-6 * max(1.0, abs(REF[k])), msg=k)

    def test_eps_bridge_sums_to_pro_forma_eps(self):
        steps = sum(v for _, v, total in M["bridge27"] if not total)
        self.assertAlmostEqual(M["sa_eps27"] + steps, M["pf_eps27"], places=9)

    def test_sensitivity_base_cells_equal_the_base_case(self):
        g = M["grids"]["t3"]
        base = g["cells"][g["down"].index(ts.IN["alloc_base"])][g["across"].index(ts.IN["life_base"])]
        self.assertAlmostEqual(base, M["acc27"], places=9)

    def test_sources_equal_uses(self):
        self.assertAlmostEqual(M["uses"], M["total_sources"], places=6)


class ReportedFigures(unittest.TestCase):
    def test_every_reported_figure_is_in_its_cited_source(self):
        sources = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "sources.csv", encoding="utf-8"))}
        for r in M["reported"]:
            src = sources[r["source"]]
            hay = (src["figures"] + " " + src["url"]).replace(",", "")
            v = float(r["reported"])
            token = {"pct": f"{v * 100:g}%", "x": f"{v:g}x"}.get(r["unit"], f"{v:.0f}")
            self.assertIn(token, hay, f"{r['item']}: {token} not found in {r['source']}")

    def test_every_reported_figure_maps_to_a_model_output(self):
        for r in M["reported"]:
            self.assertIn(r["model_key"], M, r["item"])


class Tearsheet(unittest.TestCase):
    def test_tearsheet_is_one_page(self):
        import pymupdf
        with tempfile.TemporaryDirectory() as tmp:
            path = ts.build(Path(tmp) / "tearsheet.pdf")
            self.assertEqual(len(pymupdf.open(path)), 1)


class Readme(unittest.TestCase):
    def test_headline_numbers_match_the_model(self):
        p = M["prec"]
        expected = [
            f"{-M['acc27']:.1%}", f"{-M['acc28']:.1%}", f"{M['cash_acc28']:.1%}", f"{-M['cash_acc27']:.1%}",
            f"₹{M['breakeven28']:,.0f} cr", f"₹{M['breakeven27']:,.0f} cr", f"₹{M['consid']:,.0f} cr",
            f"₹{M['cash_total']:,.0f} cr", f"₹{M['stock_value']:,.0f} cr", f"₹{M['implied_ev']:,.0f} cr",
            f"{M['ev_ebitda25']:.1f}x", f"{M['pe25']:.1f}x", f"{M['acq_pe25']:.1f}x", f"₹{M['blended']:,.0f}",
            f"{-M['disc_blended']:.1%}", f"₹{M['new_debt']:,.0f} cr", f"{M['new_shares']:.2f} cr",
            f"{M['jb_own']:.1%}", f"{M['lev26']:.2f}x", f"{M['lev27']:.2f}x", f"₹{M['sa_eps27']:.2f}",
            f"₹{M['sa_eps28']:.2f}", f"₹{M['pf_eps27']:.2f}", f"₹{M['pf_eps28']:.2f}",
            f"{-M['ppa_low'][2]:.1%}", f"{-M['oo_full_acc28']:.1%}", f"₹{M['oo_full_cash']:,.0f} cr",
            f"{-M['syn_max_acc']:.1%}", f"{M['syn_step'] * 100:.1f} points",
            f"share count rises {M['new_shares'] / ts.IN['acq_shares']:.1%}",
            f"{1 - ts.IN['oo_price'] / ts.IN['tgt_price']:.1%} below the last close",
            f"₹{M['cash_total'] + M['oo_full_cash']:,.0f} cr", f"₹{M['swap_px']:,.0f} each",
            f"{p['ev_ebitda']['median']:.1f}x", f"{p['subject']['ev_sales']:.1f}x", f"{p['pos_ev_ebitda']['vs_median']:.0%}",
        ]
        missing = [s for s in expected if s not in README]
        self.assertEqual(missing, [], f"README is missing or misstates: {missing}")

    def test_readme_links_resolve(self):
        for link in re.findall(r"\]\(((?!https?://|#)[^)#]+)", README):
            self.assertTrue((ROOT / link).exists(), link)


if __name__ == "__main__":
    unittest.main()

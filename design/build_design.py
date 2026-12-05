"""Build the web slide deck and the one-pager / dashboard canvas from the recalculated workbook.

    python design/build_design.py        (from the repository root, after build.ps1)

Every figure is read through build_tearsheet.load(), which checks the workbook against verify.py first.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "design"))

import corp_kit as K  # noqa: E402

import build_tearsheet as T  # noqa: E402
from inputs import DEAL  # noqa: E402

m = T.load()
IN = {k: v[0] for k, v in DEAL.items()}
p, g1, g2, g3 = m["prec"], *(m["grids"][k] for k in ("t1", "t2", "t3"))
cr = lambda v: f"{v:,.0f}"  # noqa: E731
pc = lambda v, d=1: f"({abs(v):.{d}%})" if v < 0 else f"+{v:.{d}%}"  # noqa: E731
x = lambda v, d=1: f"{v:.{d}f}x"  # noqa: E731
FOOT = "Public filings and press reports · FY26E-FY28E forecasts are analyst assumptions · not investment advice"

names = {"2020-07-02": "KKR / JB Chemicals", "2024-07-25": "Mankind / Bharat Serums",
         "2026-01-01": "Aurobindo / Khandelwal", "2026-02-19": "ChrysCapital group / Novartis India"}
prec = sorted([(f"{names[r['announcement_date']]} ({r['announcement_date'][:4]})", r["calc_ev_ebitda"], False)
               for r in p["rows"] if r["calc_ev_ebitda"] is not None] + [("Torrent / JB (model)", m["ev_ebitda25"], True)],
              key=lambda r: -r[1])
bridge = [(lab.replace("\n", " "), v, ("+" if v > 0 and not tot else "") + f"{v:,.2f}",
           "navy" if tot else ("blue" if v > 0 else "amber")) for lab, v, tot in m["bridge27"]]
syn_base = g1["down"].index(IN["syn_base"])
cod_i = g1["across"].index(IN["cod_base"])
life_i, alloc_i = g3["across"].index(IN["life_base"]), g3["down"].index(IN["alloc_base"])
earn = [["Torrent standalone EPS", f"{m['sa_eps27']:.2f}", f"{m['sa_eps28']:.2f}"],
        ["Pro forma EPS", f"{m['pf_eps27']:.2f}", f"{m['pf_eps28']:.2f}"],
        ["EPS accretion / (dilution)", pc(m["acc27"]), pc(m["acc28"])],
        ["Cash EPS accretion / (dilution)", pc(m["cash_acc27"]), pc(m["cash_acc28"])],
        ["Pre-tax synergies in the year (INR cr)", cr(m["syn27"]), cr(m["syn28"])],
        ["Synergies for EPS breakeven (INR cr)", cr(m["breakeven27"]), cr(m["breakeven28"])]]
consid = [["Cash (KKR and employees)", f"{m['cash_pct']:.2%}", cr(m["cash_total"]), f"{IN['cash_price']:,.2f}"],
          [f"Torrent shares ({m['new_shares']:.2f} cr)", f"{m['stock_pct']:.2%}", cr(m["stock_value"]), f"{m['swap_px']:,.2f}"],
          ["Total consideration", "100.00%", cr(m["consid"]), f"{m['blended']:,.2f}"]]
su = [["Cash to KKR", cr(m["use_kkr"]), "New acquisition debt", cr(m["new_debt"])],
      ["Cash to employees", cr(m["use_emp"]), "Torrent shares issued", cr(m["stock_value"])],
      ["Cash to open offer (base 0%)", cr(m["use_oo"]), "", ""],
      ["Shares to JB holders", cr(m["stock_value"]), "", ""],
      ["Transaction fees", cr(IN["fees"]), "", ""],
      ["Total uses", cr(m["uses"]), "Total sources", cr(m["total_sources"])]]
reported = [[r["item"], T.model_text(m, r["model_key"]), T.reported_text(r), r["source"]] for r in m["reported"]]
grid_t1 = [[cr(s)] + [pc(v) for v in row] for s, row in zip(g1["down"], g1["cells"], strict=True)]
grid_t3 = [[f"{a:.0%}"] + [pc(v) for v in row] for a, row in zip(g3["down"], g3["cells"], strict=True)]

slides = [
    {"type": "cover", "id": "cover", "eyebrow": "Merger model · accretion / dilution at announcement",
     "title": ["Torrent Pharma /", "JB Chemicals"],
     "lede": f"Cash-and-stock acquisition · INR {cr(m['consid'])} cr for 100% of JB · {m['cash_pct']:.0%} cash / {m['stock_pct']:.0%} stock · announced 29 June 2025",
     "tag": "Independent analysis from public filings · forecasts are analyst assumptions"},
    {"type": "kpi", "id": "summary", "eyebrow": "Executive summary",
     "title": "Dilutive to reported EPS, accretive to cash EPS by FY28E",
     "cards": [("FY27E EPS", pc(m["acc27"]), f"{m['sa_eps27']:.2f} standalone to {m['pf_eps27']:.2f} pro forma"),
               ("FY28E EPS", pc(m["acc28"]), f"{m['sa_eps28']:.2f} standalone to {m['pf_eps28']:.2f} pro forma"),
               ("FY28E cash EPS", pc(m["cash_acc28"]), "excludes non-cash brand amortisation"),
               ("Breakeven synergies FY28E", f"INR {cr(m['breakeven28'])} cr", f"vs management target of {cr(IN['syn_base'])}")],
     "points": [f"Brand amortisation of INR {cr(m['amort'])} cr a year drives the reported dilution; cash EPS is close to flat in FY27E.",
                f"At {x(m['ev_ebitda25'])} FY25A EV / EBITDA the price sits {m['prec']['pos_ev_ebitda']['vs_median']:.0%} above the verified precedent median of {x(p['ev_ebitda']['median'])}.",
                f"Net debt / EBITDA is {x(m['lev26'], 2)} at closing and {x(m['lev27'], 2)} in FY27E after the INR {cr(IN['repay_fy28'])} cr repayment."]},
    {"type": "split", "id": "consideration", "eyebrow": "Consideration", "title": f"INR {cr(m['consid'])} cr for 100% of JB, {m['cash_pct']:.0%} paid in cash",
     "header": ["", "% of JB", "INR cr", "INR / JB share"], "widths": [40, 18, 20, 22], "hl": 2, "rows": consid,
     "side_cards": [("Implied enterprise value", f"INR {cr(m['implied_ev'])} cr"),
                    ("EV / EBITDA FY25A | FY26E", f"{x(m['ev_ebitda25'])} | {x(m['ev_ebitda26'])}"),
                    ("P / E FY25A (Torrent's own)", f"{x(m['pe25'])} ({x(m['acq_pe25'])})"),
                    ("Blended price vs pre-announcement close", f"{pc(m['disc_blended'])}")]},
    {"type": "table", "id": "sources", "eyebrow": "Sources and uses", "title": f"INR {cr(m['new_debt'])} cr of new debt and {m['new_shares']:.2f} cr new Torrent shares",
     "header": ["Uses", "INR cr", "Sources", "INR cr"], "widths": [34, 16, 34, 16], "hl": 5, "rows": su,
     "points": [f"Two steps: cash for KKR's {IN['stake_spa']:.2%} and employees' {IN['stake_emp']:.2%} at INR {IN['cash_price']:,.0f}, then a merger at {IN['swap_base'] * 100:.0f} Torrent shares per 100 JB shares.",
                f"JB's public holders end up owning {m['jb_own']:.1%} of Torrent."]},
    {"type": "table", "id": "earnings", "eyebrow": "Earnings impact", "title": f"FY27E EPS falls {abs(m['acc27']):.1%}; the gap narrows to {abs(m['acc28']):.1%} in FY28E",
     "header": ["INR per share unless stated", "FY27E", "FY28E"], "widths": [56, 22, 22], "hl": 2, "rows": earn,
     "points": ["Cash EPS adds back post-tax brand amortisation.", "Breakeven is the run-rate synergy that makes pro forma EPS equal standalone EPS in that year."]},
    {"type": "bars", "id": "bridge", "kind": "trows", "eyebrow": "FY27E EPS bridge", "title": "Interest and amortisation outweigh JB's profit contribution",
     "rows": bridge, "note": f"INR per share, after tax. Each item is its after-tax effect over {m['pf_shares']:.2f} cr pro forma shares; the first step is Torrent's own profit spread over {m['new_shares']:.2f} cr more shares."},
    {"type": "bars", "id": "precedents", "eyebrow": "Precedent transactions",
     "title": f"{x(m['ev_ebitda25'])} sits in the top quartile of verified Indian precedents",
     "rows": [(lab, v, x(v), "navy" if subj else "blue") for lab, v, subj in prec],
     "note": f"EV / LTM EBITDA from primary filings, n={p['ev_ebitda']['n']}, median {x(p['ev_ebitda']['median'])}. Three further deals disclose EV / Sales only."},
    {"type": "split", "id": "leverage", "eyebrow": "Leverage and purchase price allocation", "title": f"Net debt peaks at {x(m['lev26'], 2)} EBITDA and falls to {x(m['lev27'], 2)} in FY27E",
     "header": ["Purchase price allocation", "INR cr"], "widths": [70, 30], "hl": 3,
     "rows": [["Excess over JB book equity", cr(m["excess"])], [f"Brands ({IN['alloc_base']:.0%}, {IN['life_base']:.0f}-year life)", cr(m["intangibles"])],
              ["Deferred tax liability", cr(m["dtl"])], ["Goodwill", cr(m["goodwill"])], ["Annual brand amortisation", cr(m["amort"])]],
     "side_cards": [("Pro forma net debt at closing", f"INR {cr(m['net_debt'])} cr"), ("FY26E EBITDA", f"INR {cr(m['ebitda26'])} cr"),
                    ("Net debt / EBITDA FY26E | FY27E", f"{x(m['lev26'], 2)} | {x(m['lev27'], 2)}"), ("Cost of acquisition debt", f"{IN['cod_base']:.2%}")]},
    {"type": "table", "id": "synergies", "eyebrow": "Sensitivity · Excel data table", "title": f"Each INR 150 cr of synergies adds about {m['syn_step'] * 100:.1f} points to FY27E EPS",
     "header": ["Synergies \\ cost of debt"] + [f"{c:.2%}" for c in g1["across"]], "widths": [22] + [13] * 6, "hl": syn_base, "rows": grid_t1,
     "points": [f"FY27E EPS accretion / (dilution). Base case INR {cr(IN['syn_base'])} cr run-rate at {IN['cod_base']:.2%}: {pc(g1['cells'][syn_base][cod_i])}.",
                f"Even INR {cr(m['syn_max'])} cr leaves FY27E {abs(m['syn_max_acc']):.1%} dilutive."]},
    {"type": "table", "id": "ppa", "eyebrow": "Sensitivity · Excel data table", "title": f"Brand allocation and life swing FY27E dilution from {abs(g3['cells'][0][-1]):.1%} to {abs(g3['cells'][-1][0]):.1%}",
     "header": ["Allocated \\ life"] + [f"{c:.0f} yrs" for c in g3["across"]], "widths": [20] + [16] * 5, "hl": alloc_i, "rows": grid_t3,
     "points": [f"Base: {IN['alloc_base']:.0%} to brands over {IN['life_base']:.0f} years gives {pc(g3['cells'][alloc_i][life_i])}.",
                f"{m['ppa_low'][0]:.0%} over {m['ppa_low'][1]:.0f} years cuts FY27E dilution to {abs(m['ppa_low'][2]):.1%}."]},
    {"type": "table", "id": "reported", "eyebrow": "Cross-check", "title": "The model lands close to broker estimates at announcement",
     "header": ["Item", "Model", "Reported", "Source"], "widths": [46, 18, 18, 18], "rows": reported,
     "points": ["Reported figures are cross-checks only, not model inputs; source keys refer to data/sources.csv."]},
    {"type": "recs", "id": "drivers", "eyebrow": "What drives the answer", "title": "Amortisation sets the sign; synergies and funding set the size",
     "boxes": [("Accounting and synergies", [f"{m['ppa_low'][0]:.0%} to brands over {m['ppa_low'][1]:.0f} years cuts FY27E dilution to {abs(m['ppa_low'][2]):.1%}.",
                                             f"Each INR 150 cr of run-rate synergies adds about {m['syn_step'] * 100:.1f} points to FY27E EPS.",
                                             f"FY28E breakeven needs INR {cr(m['breakeven28'])} cr, {m['breakeven_x28']:.2f}x the target."]),
               ("Funding", [f"At {x(m['acq_pe25'])} earnings Torrent's stock is cheap currency for the deal.",
                            f"Full open-offer acceptance swaps INR {cr(m['oo_full_cash'])} cr of stock for debt: FY28E dilution becomes {abs(m['oo_full_acc28']):.1%}.",
                            f"Leverage of {x(m['lev26'], 2)} at closing falls below 2x in FY27E."])]},
    {"type": "points", "id": "method", "dark": True, "eyebrow": "Methodology", "title": "One workbook, checked by an independent calculation",
     "points": ["Every input in inputs.py carries a source key or is marked as an analyst assumption.",
                "build.py writes a formula-driven Excel model; Excel builds three data tables and recalculates.",
                "verify.py recomputes 27 outputs and all 86 data-table cells in plain Python; every value matches.",
                "Seven Indian branded-formulation precedents from primary filings test the price.",
                "FY26E-FY28E forecasts are assumptions, not company guidance."]},
]
K.deck(ROOT / "design" / "slides", "Torrent Pharma / JB Chemicals - merger model", slides, FOOT,
       [("Deal and consideration", "cover"), ("Earnings impact", "earnings"), ("Valuation and leverage", "precedents"),
        ("Sensitivity and conclusions", "synergies")])

kp = [("FY27E EPS", pc(m["acc27"]), "reported"), ("FY28E EPS", pc(m["acc28"]), "reported"), ("FY28E cash EPS", pc(m["cash_acc28"]), "ex amortisation"),
      ("EV / EBITDA FY25A", x(m["ev_ebitda25"]), f"precedent median {x(p['ev_ebitda']['median'])}"), ("ND / EBITDA FY26E", x(m["lev26"], 2), "at closing")]
stack = [("Cash", m["cash_pct"] * 100, K.NAVY), ("Stock", m["stock_pct"] * 100, K.BLUE)]
earn_short = (["INR / share", "FY27E", "FY28E"], [r for r in earn[:4]])
onepager = {"page_title": "Torrent / JB deal summary", "h": 1180, "board": "Deal one-pager", "eyebrow": "Merger model · Deal summary",
            "title": "Torrent Pharma / JB Chemicals: dilutive now, cash-accretive by FY28E",
            "subline": f"Announced 29 June 2025 · INR {cr(m['consid'])} cr for 100% of JB · INR crore unless stated",
            "rec_title": "Answer", "rec_lines": [("Reported EPS:", f"{pc(m['acc27'])} FY27E, {pc(m['acc28'])} FY28E"),
                                                 ("Breakeven:", f"INR {cr(m['breakeven28'])} cr synergies vs {cr(IN['syn_base'])} target")],
            "kpis": kp,
            "left": [{"title": "Consideration", "stack": stack, "table": (["", "% of JB", "INR cr"], [r[:3] for r in consid]), "total": True},
                     {"title": "Earnings impact", "table": earn_short}],
            "right": [{"title": "EV / EBITDA vs precedents", "bars": [(lab, v, x(v)) for lab, v, _ in prec]},
                      {"title": "Leverage and PPA", "table": (["Measure", "Value"], [["New acquisition debt", cr(m["new_debt"])], ["Brands / goodwill", f"{cr(m['intangibles'])} / {cr(m['goodwill'])}"],
                                                                                   ["Annual amortisation", cr(m["amort"])], ["ND / EBITDA FY26E | FY27E", f"{x(m['lev26'], 2)} | {x(m['lev27'], 2)}"]])}],
            "risks_title": "What moves FY27E EPS",
            "risks": [("Brand allocation and life", f"{pc(g3['cells'][-1][0])} to {pc(g3['cells'][0][-1])}", "70%/10 yrs to 30%/25 yrs"),
                      ("Run-rate synergies", f"{pc(g1['cells'][0][cod_i])} to {pc(g1['cells'][-1][cod_i])}", "INR 0 to 750 cr"),
                      ("Cost of debt", f"{pc(g1['cells'][syn_base][-1])} to {pc(g1['cells'][syn_base][0])}", "8.50% to 7.00%"),
                      ("Open offer acceptance (FY28E)", f"{pc(g2['cells'][-1][2])} to {pc(g2['cells'][0][2])}", "100% to 0%")],
            "boxes": [("Sources", "Terms, financing and completion from exchange filings and press releases; FY25A financials from a data aggregator"),
                      ("Assumptions", "FY26E-FY28E forecasts, fees, PPA split, amortisation life and synergy phasing are analyst assumptions")],
            "foot": FOOT}
dash = {"page_title": "Torrent / JB deal dashboard concept", "h": 1400, "board": "Deal dashboard concept", "brand": "Merger model · Torrent / JB",
        "tag": "Analysis", "toggles": ["FY27E", "FY28E"], "toggle_label": "Year",
        "nav": ["Summary", "Inputs", "Standalone", "Deal", "PPA", "Accretion", "Sensitivity", "Checks", "Precedents"],
        "side_note": ("Validation", "27 outputs + 86 cells match", "Excel against an independent Python calculation"),
        "title": "Summary", "subline": f"Announced 29 June 2025 · {m['cash_pct']:.0%} cash / {m['stock_pct']:.0%} stock · INR crore",
        "alert": ("Dilutive to reported EPS.", f"FY27E {pc(m['acc27'])}, FY28E {pc(m['acc28'])}; cash EPS {pc(m['cash_acc28'])} in FY28E."),
        "kpis": [("Consideration", cr(m["consid"]), "100% of JB"), ("Enterprise value", cr(m["implied_ev"]), f"{x(m['ev_ebitda25'])} FY25A EBITDA"),
                 ("New debt", cr(m["new_debt"]), f"at {IN['cod_base']:.2%}"), ("New shares", f"{m['new_shares']:.2f} cr", f"JB holders own {m['jb_own']:.1%}"),
                 ("FY27E EPS", pc(m["acc27"]), "reported"), ("FY28E cash EPS", pc(m["cash_acc28"]), "ex amortisation")],
        "chart": {"title": "EV / LTM EBITDA vs verified precedents", "sub": f"Median {x(p['ev_ebitda']['median'])}; Torrent / JB at {x(m['ev_ebitda25'])}",
                  "labels": [lab for lab, _, _ in prec[::-1]], "ticks": [lab.split(" (")[0] for lab, _, _ in prec[::-1]],
                  "series": [("EV / EBITDA", [v for _, v, _ in prec[::-1]], K.BLUE)]},
        "rows": [[{"title": "Earnings impact", "table": earn_short}, {"title": "FY27E EPS bridge (INR / share)", "bars": [(lab, v, d) for lab, v, d, _ in bridge]}],
                 [{"title": "Sources and uses", "table": (["INR cr", "Uses", "Sources"], [["Cash to KKR and employees", cr(m["cash_total"]), ""],
                  ["Torrent shares to JB holders", cr(m["stock_value"]), cr(m["stock_value"])], ["Transaction fees", cr(IN["fees"]), ""],
                  ["New acquisition debt", "", cr(m["new_debt"])], ["Total", cr(m["uses"]), cr(m["total_sources"])]]), "total": True},
                  {"title": "Model vs reported", "table": (["Item", "Model", "Reported"], [r[:3] for r in reported])}]],
        "foot": FOOT}
K.canvas(ROOT / "design" / "canvas", "Torrent / JB - Deal One-Pager and Dashboard Design", onepager, dash)
print("built")

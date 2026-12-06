import re
"""Build output/Torrent_JB_Tearsheet.pdf: a one-page deal tearsheet.

Every number is read from the recalculated workbook (output/Torrent_JB_Merger_Model.xlsx, cached values),
from inputs.py (the model's assumptions), from precedents.py, or from data/reported.csv (the cross-check
figures, each tied to a key in data/sources.csv). Nothing is typed in. Before writing anything, the
workbook's headline outputs are checked against verify.py's independent calculation; the build stops if
they differ.

Run:  python build_tearsheet.py
"""
import csv
import sys
from pathlib import Path

from openpyxl import load_workbook
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

import precedents
import verify
from inputs import DEAL, SENS

ROOT = Path(__file__).parent
BOOK = ROOT / "output" / "Torrent_JB_Merger_Model.xlsx"
OUT = ROOT / "output" / "Torrent_JB_Tearsheet.pdf"

NAVY, TEAL, SLATE, STEEL, MINT, RED, LIGHT, INK, GREY = (colors.HexColor(h) for h in (
    "#0A2540", "#1F5AA6", "#A9C1E0", "#7F9CC2", "#A9C1E0", "#B42318", "#EEF2F7", "#0A2540", "#5E6878"))
RULE = colors.HexColor("#D0D7E1")
IN = {k: v[0] for k, v in DEAL.items()}


# ---------------------------------------------------------------- data
def load():
    """All tearsheet figures: workbook cached values, plus derived splits of those values."""
    wb = load_workbook(BOOK, data_only=True)

    def named(n):
        sheet, cell = wb.defined_names[n].attr_text.replace("'", "").replace("$", "").split("!")
        return wb[sheet][cell].value

    deal, ppa, acc = wb["Deal"], wb["PPA"], wb["Accretion"]
    m = {k: named(k) for k in ("consid", "cash_total", "stock_value", "implied_ev", "new_debt", "new_shares",
                               "pf_shares", "intangibles", "goodwill", "amort", "fd_shares")}
    m.update({"cash_pct": deal["C12"].value, "stock_pct": deal["C14"].value, "swap_px": deal["E14"].value,
              "blended": deal["F18"].value, "disc_blended": deal["F19"].value, "disc_cash": deal["F20"].value,
              "disc_swap": deal["F21"].value, "ev_ebitda25": deal["F26"].value, "ev_ebitda26": deal["F27"].value,
              "pe25": deal["F28"].value, "acq_pe25": deal["F29"].value, "jb_own": deal["F48"].value,
              "uses": deal["F37"].value, "use_kkr": deal["F32"].value, "use_emp": deal["F33"].value,
              "use_oo": deal["F34"].value, "total_sources": deal["F43"].value, "excess": ppa["C8"].value, "dtl": ppa["C12"].value,
              "net_debt": acc["D41"].value, "ebitda26": acc["D42"].value, "lev26": acc["D43"].value,
              "lev27": acc["D44"].value})
    for yr, col in (("27", "D"), ("28", "E")):
        for key, row in (("pat_a", 6), ("pat_t", 7), ("syn", 11), ("debt", 12), ("interest", 13), ("pf_pat", 19),
                         ("pf_eps", 24), ("sa_eps", 25), ("acc", 27), ("cash_eps", 30), ("cash_acc", 31),
                         ("breakeven", 33), ("breakeven_x", 34)):
            m[f"{key}{yr}"] = acc[f"{col}{row}"].value
    m["oo_accept"] = IN["oo_accept_base"]

    # the three Excel data tables, read cell by cell from the Sensitivity sheet
    sens, m["grids"] = wb["Sensitivity"], {}
    for line in (ROOT / "output" / "tables.txt").read_text().splitlines():
        key, rng, _, _ = line.split("|")
        top = sens[rng.split(":")[0]].row
        t = SENS[key]
        m["grids"][key] = {
            "across": [sens.cell(row=top, column=3 + j).value for j in range(len(t["row_vals"]))],
            "down": [sens.cell(row=top + 1 + i, column=2).value for i in range(len(t["col_vals"]))],
            "cells": [[sens.cell(row=top + 1 + i, column=3 + j).value for j in range(len(t["row_vals"]))]
                      for i in range(len(t["col_vals"]))]}

    # independent check: the workbook must agree with verify.py before anything is published
    ref = verify.model()
    for k in ("consid", "cash_total", "stock_value", "implied_ev", "new_debt", "new_shares", "pf_shares", "amort",
              "goodwill", "intangibles", "acc27", "acc28", "cash_acc27", "cash_acc28", "breakeven27", "breakeven28",
              "pf_eps27", "pf_eps28", "sa_eps27", "sa_eps28", "lev26"):
        if m[k] is None or abs(m[k] - ref[k]) > 1e-6 * max(1.0, abs(ref[k])):
            sys.exit(f"workbook value {k}={m[k]} differs from verify.py ({ref[k]}); run finalize.ps1 and verify.py")

    # FY27E EPS bridge: each item of pro forma profit over pro forma shares; the items sum to pro forma EPS
    sh, t = m["pf_shares"], IN["tax_adj"]
    m["bridge27"] = [("Torrent\nstandalone", m["sa_eps27"], True),
                     ("Dilution of\nTorrent profit", m["pat_a27"] / sh - m["sa_eps27"], False),
                     ("JB\nprofit", m["pat_t27"] / sh, False),
                     ("Synergies", m["syn27"] * (1 - t) / sh, False),
                     ("Interest", m["interest27"] * (1 - t) / sh, False),
                     ("Brand\namortisation", -m["amort"] * (1 - t) / sh, False),
                     ("Pro forma", m["pf_eps27"], True)]
    steps = sum(v for _, v, total in m["bridge27"] if not total)
    assert abs(m["sa_eps27"] + steps - m["pf_eps27"]) < 1e-9, "EPS bridge does not sum to pro forma EPS"

    g1, g2, g3 = (m["grids"][k] for k in ("t1", "t2", "t3"))
    base_cod = g1["across"].index(IN["cod_base"])
    m["syn_step"] = (g1["cells"][-1][base_cod] - g1["cells"][0][base_cod]) / (len(g1["down"]) - 1)
    m["syn_step_size"] = g1["down"][1] - g1["down"][0]
    m["syn_max"], m["syn_max_acc"] = g1["down"][-1], g1["cells"][-1][base_cod]
    m["oo_full_acc28"] = g2["cells"][g2["down"].index(1.0)][g2["across"].index(IN["swap_base"])]
    m["oo_full_cash"] = m["fd_shares"] * IN["oo_size"] * IN["oo_price"]
    m["ppa_low"] = (g3["down"][0], g3["across"][-1], g3["cells"][0][-1])

    m["prec"] = precedents.analyse()
    m["reported"] = list(csv.DictReader(open(ROOT / "data" / "reported.csv", encoding="utf-8")))
    m["sources"] = {r["key"]: r for r in csv.DictReader(open(ROOT / "data" / "sources.csv", encoding="utf-8"))}
    return m


# ---------------------------------------------------------------- formatting
def cr(x, d=0):
    return f"({abs(x):,.{d}f})" if x < 0 else f"{x:,.{d}f}"


def pct(x, d=1, sign=False):
    if x < 0:
        return f"({abs(x) * 100:.{d}f}%)"
    return f"{'+' if sign else ''}{x * 100:.{d}f}%"


def mult(x, d=1):
    return f"{x:.{d}f}x"


def inr(x):
    return f"INR {x:,.0f}" if float(x).is_integer() else f"INR {x:,.2f}"


def reported_text(r):
    v, u = float(r["reported"]), r["unit"]
    if u == "pct":
        return f"~{v * 100:.0f}%"
    if u == "x":
        return mult(v)
    if u == "inr_cr":
        return f"{v:,.0f}"
    if r["model_key"] in ("new_shares", "pf_shares"):
        return f"{v / 1e7:.2f} cr"
    return f"{v:,.0f} shares"


def model_text(m, key):
    v = m[key]
    return {"acc27": pct(-v) if v < 0 else pct(v), "lev26": mult(v, 2), "lev27": mult(v, 2), "oo_accept": f"{v:.0%} assumed",
            "new_debt": cr(v), "new_shares": f"{v:.2f} cr", "pf_shares": f"{v:.2f} cr"}[key]


# ---------------------------------------------------------------- layout helpers
base = ParagraphStyle("b", fontName="Helvetica", fontSize=7.9, leading=9.7, textColor=INK)
small = ParagraphStyle("s", parent=base, fontSize=6.6, leading=8.0, textColor=GREY)
head = ParagraphStyle("h", parent=base, fontName="Helvetica-Bold", fontSize=9.0, leading=11.0, textColor=colors.white, backColor=NAVY, borderPadding=(2, 3, 2, 3), spaceBefore=4, spaceAfter=4)

HDR_BG = NAVY
_NEG = re.compile(r"^[−-]\s?((?:US\$|SAR |INR |Rs |₹|\$)?[\d,]*\.?\d+(?:\s?(?:%|x|bp|pp|cr|mn|bn|m))?)$")
_BLANK = {"", "–", "—", "-", "n/a", "n.a.", "n.m."}


def _isnum(s):
    s = re.sub(r"<[^>]+>", "", str(s)).strip()
    return bool(s) and len(s) < 22 and (s[0].isdigit() or s[0] in "-−+($₹~" or s.startswith(("US$", "SAR", "INR", "Rs", "USD")))


def cells(rows, bold_cols=(0,), bold_rows=(), style=None):
    """Banking table cells: white bold header on navy, figure columns right-aligned, bare negatives in brackets."""
    st = style or base
    ncol = max(len(r) for r in rows)
    body = rows[1:] or rows
    numc = []
    for j in range(ncol):
        col = [r[j] for r in body if j < len(r) and re.sub(r"<[^>]+>", "", str(r[j])).strip().lower() not in _BLANK]
        numc.append(j > 0 and bool(col) and sum(_isnum(c) for c in col) * 2 >= len(col))
    out = []
    for i, r in enumerate(rows):
        line = []
        for j, c in enumerate(r):
            txt = str(c)
            if i and _NEG.match(txt.strip()):
                txt = _NEG.sub(r"(\1)", txt.strip())
            if i == 0 or j in bold_cols or i in bold_rows:
                txt = f"<b>{txt}</b>"
            line.append(Paragraph(txt, ParagraphStyle(f"c{i}{j}", parent=st, alignment=2 if numc[j] else 0,
                                                      textColor=colors.white if i == 0 else st.textColor)))
        out.append(line)
    return out
W, H = landscape(letter)
M = 0.4 * inch
GAP = 0.22 * inch
COLW = (W - 2 * M - 2 * GAP) / 3
PAD = [("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
       ("TOPPADDING", (0, 0), (-1, -1), 1.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.3)]


def kv(rows, w0=0.9 * inch):
    tbl = Table([[Paragraph(f"<b>{a}</b>", base), Paragraph(b, base)] for a, b in rows], colWidths=[w0, COLW - w0])
    tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE), *PAD]))
    return tbl


def grid(rows, widths, bold_rows=(), shade_rows=(), left=(0,)):
    data = []
    for i, r in enumerate(rows):
        line = []
        for j, c in enumerate(r):
            c = _NEG.sub(r"(\1)", c.strip()) if i and _NEG.match(str(c).strip()) else c
            txt = f"<b>{c}</b>" if i == 0 or i in bold_rows else c
            style = ParagraphStyle(f"g{j}", parent=base, alignment=0 if j in left else 2, textColor=colors.white if i == 0 else INK)
            line.append(Paragraph(txt, style))
        data.append(line)
    tbl = Table(data, colWidths=widths)
    st = [("BACKGROUND", (0, 0), (-1, 0), HDR_BG), ("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), *PAD]
    st += [("BACKGROUND", (0, r), (-1, r), colors.HexColor("#E4ECF6")) for r in shade_rows]
    tbl.setStyle(TableStyle(st))
    return tbl


def title(d, text, height):
    d.add(String(0, height - 9, text, fontName="Helvetica-Bold", fontSize=7.6, fillColor=NAVY))


# ---------------------------------------------------------------- charts
def eps_bridge(m, width, height=2.2 * inch):
    """FY27E EPS bridge, INR per share: standalone EPS to pro forma EPS."""
    items = m["bridge27"]
    d = Drawing(width, height)
    title(d, "FY27E EPS bridge (INR per share, after tax)", height)
    x0, y0, plot_h = 4, 24, height - 50
    top = max(max(v for _, v, t in items if t), items[0][1] + sum(max(v, 0) for _, v, t in items[1:-1]))
    scale = plot_h / (top * 1.08)
    slot = (width - x0) / len(items)
    bw = slot * 0.62
    run = 0.0
    for i, (lab, v, total) in enumerate(items):
        if total:
            lo, hi, fill = 0.0, v, NAVY if i == 0 else TEAL
            run = v
        else:
            lo, hi = sorted((run, run + v))
            fill = STEEL if v >= 0 else RED
            run += v
        x = x0 + i * slot + (slot - bw) / 2
        d.add(Rect(x, y0 + lo * scale, bw, max((hi - lo) * scale, 0.6), fillColor=fill, strokeColor=None))
        txt = f"{v:.2f}" if total else f"{v:+.2f}"
        d.add(String(x + bw / 2, y0 + hi * scale + 2.5, txt, fontName="Helvetica-Bold" if total else "Helvetica",
                     fontSize=6.4, textAnchor="middle", fillColor=INK))
        for k, part in enumerate(lab.split("\n")):
            d.add(String(x + bw / 2, y0 - 8 - k * 7, part, fontName="Helvetica", fontSize=6.0, textAnchor="middle",
                         fillColor=GREY))
        if i < len(items) - 1:
            nx = x0 + (i + 1) * slot + (slot - bw) / 2
            d.add(Line(x + bw, y0 + run * scale, nx, y0 + run * scale, strokeColor=SLATE, strokeWidth=0.4,
                       strokeDashArray=[1.5, 1.5]))
    d.add(Line(x0, y0, width, y0, strokeColor=colors.HexColor("#C3CCD8"), strokeWidth=0.5))
    return d


def precedent_bars(m, width, height=1.5 * inch):
    """EV / FY EBITDA of the verified precedents against Torrent / JB."""
    p = m["prec"]
    names = {"2020-07-02": "KKR / JB Chemicals", "2024-07-25": "Mankind / Bharat Serums",
             "2026-01-01": "Aurobindo / Khandelwal", "2026-02-19": "ChrysCapital group / Novartis India"}
    short = lambda r: f"{names.get(r['announcement_date'], r['target'].split(':')[0])} ({r['announcement_date'][:4]})"  # noqa: E731
    rows = sorted([(short(r), r["calc_ev_ebitda"], False) for r in p["rows"] if r["calc_ev_ebitda"] is not None],
                  key=lambda x: x[1])
    rows.append(("Torrent / JB (model)", p["subject"]["ev_ebitda"], True))
    rows.sort(key=lambda x: x[1])
    d = Drawing(width, height)
    title(d, f"EV / EBITDA vs verified Indian precedents (median {mult(p['ev_ebitda']['median'])}, n={p['ev_ebitda']['n']})",
          height)
    lab_w, top_y = 1.6 * inch, height - 18
    bar_h = (top_y - 4) / len(rows)
    vmax = max(v for _, v, _ in rows) * 1.12
    sx = (width - lab_w - 4) / vmax
    for i, (lab, v, subj) in enumerate(reversed(rows)):
        y = top_y - (i + 1) * bar_h
        d.add(String(lab_w - 4, y + bar_h * 0.3, lab, fontName="Helvetica-Bold" if subj else "Helvetica", fontSize=6.2,
                     textAnchor="end", fillColor=INK))
        d.add(Rect(lab_w, y + bar_h * 0.15, v * sx, bar_h * 0.7, fillColor=TEAL if subj else SLATE, strokeColor=None))
        d.add(String(lab_w + v * sx + 2, y + bar_h * 0.3, mult(v), fontName="Helvetica", fontSize=6.2, fillColor=INK))
    mx = lab_w + p["ev_ebitda"]["median"] * sx
    d.add(Line(mx, 4, mx, top_y, strokeColor=RED, strokeWidth=0.6, strokeDashArray=[2, 2]))
    return d


def heat(m, key, width, fmt_down, fmt_across, label_down, label_across, base_down, base_across):
    g = m["grids"][key]
    lo = min(min(r) for r in g["cells"])
    hi = max(max(r) for r in g["cells"])
    rows = [[f"{label_down} \\ {label_across}"] + [fmt_across(a) for a in g["across"]]]
    rows += [[fmt_down(dv)] + [pct(c) for c in r] for dv, r in zip(g["down"], g["cells"])]
    w0 = 0.78 * inch
    data = [[Paragraph(f"<b>{c}</b>" if (i == 0 or j == 0) else c,
                       ParagraphStyle("hc", parent=base, fontSize=7.0, leading=8.6, alignment=0 if j == 0 else 2))
             for j, c in enumerate(r)] for i, r in enumerate(rows)]
    tbl = Table(data, colWidths=[w0] + [(COLW - w0) / len(g["across"])] * len(g["across"]))
    st = [("BACKGROUND", (0, 0), (-1, 0), LIGHT), ("BACKGROUND", (0, 0), (0, -1), LIGHT), *PAD,
          ("TOPPADDING", (0, 0), (-1, -1), 1.0), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.0)]
    light, dark = colors.HexColor("#F5F7FA"), colors.HexColor("#A9C1E0")
    for i, r in enumerate(g["cells"]):
        for j, c in enumerate(r):
            f = (hi - c) / (hi - lo) if hi > lo else 0
            st.append(("BACKGROUND", (j + 1, i + 1), (j + 1, i + 1), colors.linearlyInterpolatedColor(light, dark, 0, 1, f)))
    bi, bj = g["down"].index(base_down) + 1, g["across"].index(base_across) + 1
    st.append(("BOX", (bj, bi), (bj, bi), 1.0, NAVY))
    tbl.setStyle(TableStyle(st))
    return tbl


# ---------------------------------------------------------------- page
def header_band(m):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0, H - 0.78 * inch, W, 0.78 * inch, stroke=0, fill=1)
        canvas.setFillColor(colors.HexColor("#1F5AA6"))
        canvas.rect(0, H - 0.78 * inch - 2.5, W, 2.5, stroke=0, fill=1)
        canvas.setFont("Helvetica", 5.8)
        canvas.setFillColor(colors.HexColor("#A9C1E0"))
        canvas.drawRightString(W - M, H - 0.16 * inch, "STRICTLY PRIVATE AND CONFIDENTIAL  |  FOR DISCUSSION PURPOSES ONLY")
        canvas.setStrokeColor(colors.HexColor("#D0D7E1"))
        canvas.setLineWidth(0.5)
        canvas.line(M, 0.37 * inch, W - M, 0.37 * inch)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 16)
        canvas.drawString(M, H - 0.42 * inch, "Torrent Pharma / JB Chemicals  |  merger tearsheet")
        canvas.setFont("Helvetica", 8.3)
        canvas.setFillColor(MINT)
        canvas.drawString(M, H - 0.62 * inch,
                          f"Announced 29-Jun-2025  |  INR {cr(m['consid'])} cr for 100% of JB, "
                          f"{m['cash_pct']:.0%} cash / {m['stock_pct']:.0%} stock  |  INR crore unless stated")
        stats = [(pct(m["acc27"]), "FY27E EPS"), (pct(m["cash_acc28"], sign=True), "FY28E cash EPS"),
                 (mult(m["ev_ebitda25"]), "EV / EBITDA FY25A")]
        x = W - M
        for big, lab in reversed(stats):
            canvas.setFont("Helvetica-Bold", 15)
            canvas.setFillColor(colors.white)
            wbig = max(canvas.stringWidth(big, "Helvetica-Bold", 15), canvas.stringWidth(lab, "Helvetica", 7))
            canvas.drawRightString(x, H - 0.42 * inch, big)
            canvas.setFont("Helvetica", 7)
            canvas.setFillColor(MINT)
            canvas.drawRightString(x, H - 0.6 * inch, lab)
            x -= wbig + 0.3 * inch
        canvas.setFont("Helvetica", 6.0)
        canvas.setFillColor(GREY)
        canvas.drawString(M, 0.28 * inch,
                          "Sources: FY25A financials from a data aggregator (S1, S2); deal terms, financing, completion and synergy "
                          "target from press reports and exchange filings (S3-S12). Every source with URL: data/sources.csv. "
                          "Precedents: data/precedent_transactions.csv.")
        canvas.drawString(M, 0.17 * inch,
                          "All figures are read from the recalculated workbook, which reports/validation.md checks against an "
                          "independent Python calculation. FY26E-FY28E forecasts are assumptions. Independent analysis; not investment advice.")
        canvas.restoreState()
    return draw


def col1(m):
    p = m["prec"]
    out = [Paragraph("Deal terms", head), kv([
        ("Step 1: cash", f"{IN['stake_spa']:.2%} from KKR and {IN['stake_emp']:.2%} from employees at {inr(IN['cash_price'])} "
                         f"per share, {pct(m['disc_cash'])} vs the {inr(IN['tgt_price'])} pre-announcement close"),
        ("Open offer", f"{IN['oo_size']:.0%} at {inr(IN['oo_price'])}, below market; base case {IN['oo_accept_base']:.0%} accepted"),
        ("Step 2: merger", f"{IN['swap_base'] * 100:.0f} Torrent shares per 100 JB shares; Torrent at {inr(IN['acq_price'])}"),
        ("Financing", f"New debt {cr(m['new_debt'])} incl. {cr(IN['fees'])} fees at {IN['cod_base']:.2%}; "
                      f"{cr(IN['repay_fy28'])} repaid before FY28E"),
    ])]
    out += [Spacer(1, 7), Paragraph("Consideration for 100% of JB", head), grid([
        ["", "% of JB", "INR cr", "INR / JB sh."],
        ["Cash (KKR + employees)", f"{m['cash_pct']:.2%}", cr(m["cash_total"]), f"{IN['cash_price']:,.2f}"],
        [f"Torrent shares ({m['new_shares']:.2f} cr)", f"{m['stock_pct']:.2%}", cr(m["stock_value"]), f"{m['swap_px']:,.2f}"],
        ["Total consideration", "100.00%", cr(m["consid"]), f"{m['blended']:,.2f}"],
    ], [1.28 * inch, 0.6 * inch, 0.62 * inch, COLW - 2.5 * inch], bold_rows=(3,), shade_rows=(3,))]
    out.append(Paragraph(f"Blended price {pct(m['disc_blended'])} vs the pre-announcement close: a discount, not a premium. "
                         f"JB's public holders end up with {m['jb_own']:.1%} of Torrent.", small))
    out += [Spacer(1, 7), Paragraph("Implied valuation", head), grid([
        ["", "Value"],
        [f"Enterprise value (consideration less {cr(IN['tgt_net_cash'])} JB net cash)", cr(m["implied_ev"])],
        ["EV / EBITDA, FY25A  |  FY26E", f"{mult(m['ev_ebitda25'])}  |  {mult(m['ev_ebitda26'])}"],
        ["P / E, FY25A  (Torrent's own P / E)", f"{mult(m['pe25'])}  ({mult(m['acq_pe25'])})"],
        [f"vs precedent median EV / EBITDA ({mult(p['ev_ebitda']['median'])})", pct(p["pos_ev_ebitda"]["vs_median"], 0, sign=True)],
    ], [COLW - 0.95 * inch, 0.95 * inch])]
    out += [Spacer(1, 8), precedent_bars(m, COLW)]
    return out


def col2(m):
    out = [Paragraph("Earnings impact on Torrent", head), grid([
        ["INR per share unless stated", "FY27E", "FY28E"],
        ["Torrent standalone EPS", f"{m['sa_eps27']:.2f}", f"{m['sa_eps28']:.2f}"],
        ["Pro forma EPS", f"{m['pf_eps27']:.2f}", f"{m['pf_eps28']:.2f}"],
        ["EPS accretion / (dilution)", pct(m["acc27"]), pct(m["acc28"])],
        ["Cash EPS accretion / (dilution)", pct(m["cash_acc27"], sign=True), pct(m["cash_acc28"], sign=True)],
        ["Pre-tax synergies in the year (INR cr)", cr(m["syn27"]), cr(m["syn28"])],
        ["Synergies for EPS breakeven (INR cr)", cr(m["breakeven27"]), cr(m["breakeven28"])],
        [f"  x management's {cr(IN['syn_base'])} cr target", mult(m["breakeven_x27"], 2), mult(m["breakeven_x28"], 2)],
    ], [COLW - 1.3 * inch, 0.65 * inch, 0.65 * inch], bold_rows=(3,), shade_rows=(3,))]
    out.append(Paragraph("Cash EPS adds back post-tax brand amortisation. Breakeven is the run-rate synergy that makes pro forma "
                         "EPS equal standalone EPS in that year.", small))
    out += [Spacer(1, 8), eps_bridge(m, COLW)]
    out.append(Paragraph(f"Each item is its after-tax effect over {m['pf_shares']:.2f} cr pro forma shares; the first step is "
                         f"Torrent's own profit spread over {m['new_shares']:.2f} cr more shares.", small))
    out += [Spacer(1, 8), Paragraph("Leverage and purchase price allocation", head), kv([
        ("Net debt", f"{cr(m['net_debt'])}: Torrent's {cr(IN['acq_net_debt'])} plus {cr(m['new_debt'])} new debt, "
                     f"less JB's {cr(IN['tgt_net_cash'])} net cash"),
        ("ND / EBITDA", f"<b>{mult(m['lev26'], 2)}</b> FY26E at closing; {mult(m['lev27'], 2)} FY27E after the "
                        f"{cr(IN['repay_fy28'])} repayment and FY27E synergies"),
        ("PPA", f"Excess over book {cr(m['excess'])}: {IN['alloc_base']:.0%} to brands ({cr(m['intangibles'])}, "
                f"{IN['life_base']:.0f}-yr life, {cr(m['amort'])} a year); goodwill {cr(m['goodwill'])} after "
                f"{cr(m['dtl'])} DTL"),
    ], w0=0.72 * inch)]
    return out


def col3(m):
    rows = [["", "Model", "Reported", "Src"]]
    for r in m["reported"]:
        rows.append([r["item"], model_text(m, r["model_key"]), reported_text(r), r["source"]])
    out = [Paragraph("Model vs reported", head),
           grid(rows, [1.38 * inch, 0.7 * inch, 0.72 * inch, COLW - 2.8 * inch])]
    out.append(Paragraph("S4 is a broker estimate at announcement; S6 and S11 are completion (closed 21-Jan-2026, shares "
                         "allotted 20-Jul-2026). Torrent held about 48.8%, not 49.19%, before the merger, so it issued more "
                         "shares. Cross-checks only, not model inputs.", small))
    t3 = SENS["t3"]
    out += [Spacer(1, 4), Paragraph("FY27E EPS: brand allocation vs amortisation life", head),
            heat(m, "t3", COLW, lambda v: f"{v:.0%}", lambda v: f"{v:.0f} yrs", "Allocated", "Life",
                 IN["alloc_base"], IN["life_base"])]
    out.append(Paragraph(f"Excel data table ({len(t3['row_vals']) * len(t3['col_vals'])} cells, each a full model run); "
                         "boxed cell is the base case.", small))
    alloc, life, acc = m["ppa_low"]
    out += [Spacer(1, 4), Paragraph("What drives the answer", head), kv([
        ("Amortisation", f"Sets the sign. {alloc:.0%} to brands over {life:.0f} years cuts FY27E dilution from "
                         f"{pct(-m['acc27'])} to <b>{pct(-acc)}</b>."),
        ("Synergies", f"Each {cr(m['syn_step_size'])} cr of run-rate adds about {m['syn_step'] * 100:.1f} points to FY27E "
                      f"EPS; even {cr(m['syn_max'])} cr leaves FY27E {pct(-m['syn_max_acc'])} dilutive."),
        ("Debt vs stock", f"At {mult(m['acq_pe25'])} earnings Torrent's stock is cheap currency. Full open-offer acceptance "
                          f"swaps {cr(m['oo_full_cash'])} of stock for debt: FY28E dilution {pct(-m['acc28'])} becomes "
                          f"<b>{pct(-m['oo_full_acc28'])}</b>."),
    ], w0=0.78 * inch)]
    w = (COLW - 0.2 * inch) / 2
    out += [Spacer(1, 4), Paragraph("Sources and uses (INR cr)", head), grid([
        ["Uses", "", "Sources", ""],
        ["Cash to KKR", cr(m["use_kkr"]), "New debt", cr(m["new_debt"])],
        ["Cash to employees", cr(m["use_emp"]), "Torrent shares", cr(m["stock_value"])],
        ["Cash to open offer", cr(m["use_oo"]), "", ""],
        ["Shares to JB holders", cr(m["stock_value"]), "", ""],
        ["Transaction fees", cr(IN["fees"]), "", ""],
        ["Total uses", cr(m["uses"]), "Total sources", cr(m["total_sources"])],
    ], [w * 0.68, w * 0.32 + 0.1 * inch, w * 0.68, w * 0.32 + 0.1 * inch], bold_rows=(6,), shade_rows=(6,), left=(0, 2))]
    return out


def build(path=OUT):
    m = load()
    doc = SimpleDocTemplate(str(path), pagesize=landscape(letter), leftMargin=M, rightMargin=M, topMargin=0.92 * inch,
                            bottomMargin=0.42 * inch, title="Torrent Pharma / JB Chemicals merger tearsheet",
                            author="Kartik Pawar", subject="Accretion / dilution tearsheet")
    layout = Table([[col1(m), col2(m), col3(m)]], colWidths=[COLW, COLW + GAP, COLW + GAP])  # the gap is the left padding of columns 2 and 3
    layout.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("LEFTPADDING", (1, 0), (2, 0), GAP)]))
    doc.build([layout], onFirstPage=header_band(m))
    return path


if __name__ == "__main__":
    print(f"wrote {build()}")

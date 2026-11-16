"""Precedent transactions: is 25.2x FY25 EV/EBITDA a full price for JB Chemicals?

Loads data/precedent_transactions.csv, recomputes EV/EBITDA and EV/Sales from
the EV, revenue and EBITDA columns, and reports low, quartiles, median and high
plus where the model's own entry multiple sits.

All money in INR crore. Blank cells mean "not verified from a primary source"
and are never filled with estimates.

Run:  python precedents.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).parent
CSV = ROOT / "data" / "precedent_transactions.csv"

COLUMNS = ["announcement_date", "acquirer", "target", "stake_acquired_pct", "consideration_inr_cr",
           "implied_equity_value_100pct_inr_cr", "net_debt_inr_cr", "implied_ev_inr_cr",
           "target_ltm_revenue_inr_cr", "target_ltm_ebitda_inr_cr", "ev_ebitda", "ev_sales",
           "source_url", "source_date", "notes"]
NUMERIC = COLUMNS[3:12]
BANDS = ["below the low", "between the low and the 25th percentile",
         "between the 25th percentile and the median", "between the median and the 75th percentile",
         "between the 75th percentile and the high", "above the high"]


def load(path=CSV):
    """Read the deal table. Numeric cells become floats; blank cells become None."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"unexpected columns in {path}: {reader.fieldnames}")
        rows = []
        for raw in reader:
            row = {k: (v or "").strip() for k, v in raw.items()}
            for k in NUMERIC:
                row[k] = float(row[k]) if row[k] else None
            rows.append(row)
    return rows


def multiple(ev, metric):
    """EV over a metric, or None when either is missing or the metric is not positive."""
    if ev is None or metric is None or metric <= 0:
        return None
    return ev / metric


def with_multiples(rows):
    """Add calc_ev_ebitda and calc_ev_sales, computed from the EV, EBITDA and revenue columns."""
    out = []
    for r in rows:
        r = dict(r)
        r["calc_ev_ebitda"] = multiple(r["implied_ev_inr_cr"], r["target_ltm_ebitda_inr_cr"])
        r["calc_ev_sales"] = multiple(r["implied_ev_inr_cr"], r["target_ltm_revenue_inr_cr"])
        out.append(r)
    return out


def quartile(values, q):
    """Linear-interpolation percentile, the same method as Excel's QUARTILE / PERCENTILE.INC."""
    v = sorted(values)
    if not v:
        return None
    pos = (len(v) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def summary(values):
    v = [x for x in values if x is not None]
    return {"n": len(v), "low": quartile(v, 0.0), "q1": quartile(v, 0.25), "median": quartile(v, 0.5),
            "q3": quartile(v, 0.75), "high": quartile(v, 1.0)}


def position(subject, values):
    """Where a subject multiple sits in a set of precedent multiples."""
    v = sorted(x for x in values if x is not None)
    s = summary(v)
    if not v:
        return {"n": 0, "below": 0, "pct_rank": None, "vs_median": None, "band": "no precedents"}
    below = sum(1 for x in v if x < subject)
    cuts = [s["low"], s["q1"], s["median"], s["q3"], s["high"]]
    idx = sum(1 for c in cuts if subject > c)
    band = BANDS[max(idx, 1) if subject >= s["low"] else 0]
    return {"n": len(v), "below": below, "pct_rank": below / len(v), "vs_median": subject / s["median"] - 1,
            "band": band}


def subject_multiples():
    """The Torrent / JB entry multiples, taken from the model's own independent calculation."""
    from inputs import COMPANIES
    from verify import model
    ev = model()["implied_ev"]
    jb = COMPANIES["JB Chemicals & Pharmaceuticals"]["fy25"]
    return {"implied_ev": ev, "ev_ebitda": ev / jb["ebitda"], "ev_sales": ev / jb["rev"]}


def analyse(path=CSV):
    rows = with_multiples(load(path))
    subj = subject_multiples()
    e = [r["calc_ev_ebitda"] for r in rows]
    s = [r["calc_ev_sales"] for r in rows]
    return {"rows": rows, "subject": subj,
            "ev_ebitda": summary(e), "ev_sales": summary(s),
            "pos_ev_ebitda": position(subj["ev_ebitda"], e), "pos_ev_sales": position(subj["ev_sales"], s)}


def report(path=CSV):
    a = analyse(path)
    fmt = lambda x: "    -" if x is None else f"{x:5.1f}x"
    lines = [f"Precedent transactions: {len(a['rows'])} deals", "",
             f"{'Announced':<11}{'Target':<52}{'EV':>9}{'EV/EBITDA':>11}{'EV/Sales':>10}"]
    for r in a["rows"]:
        ev = "-" if r["implied_ev_inr_cr"] is None else f"{r['implied_ev_inr_cr']:,.0f}"
        lines.append(f"{r['announcement_date']:<11}{r['target'][:50]:<52}{ev:>9}"
                     f"{fmt(r['calc_ev_ebitda']):>11}{fmt(r['calc_ev_sales']):>10}")
    for key, label in (("ev_ebitda", "EV / EBITDA"), ("ev_sales", "EV / Sales")):
        s, p, subj = a[key], a["pos_" + key], a["subject"][key]
        lines += ["", f"{label} (n={s['n']}): low {fmt(s['low']).strip()}, 25th {fmt(s['q1']).strip()}, "
                      f"median {fmt(s['median']).strip()}, 75th {fmt(s['q3']).strip()}, high {fmt(s['high']).strip()}",
                  f"Torrent / JB at {subj:.1f}x is {p['band']}: above {p['below']} of {p['n']} precedents, "
                  f"{p['vs_median']:+.0%} against the median."]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())

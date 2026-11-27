"""Render the README images that need no Excel: the tearsheet and its two charts.

The charts are the same drawings the tearsheet uses (build_tearsheet.py), so every number in them comes
from the recalculated workbook. Rendering goes reportlab -> PDF -> PNG through PyMuPDF.

Run:  python scripts/render_images.py   (after build_tearsheet.py)
      scripts/export_images.ps1 also passes --sheets <folder> with Excel's PDF prints of key ranges.
"""
import sys
import tempfile
from pathlib import Path

import pymupdf
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing, Rect

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build_tearsheet as ts  # noqa: E402

IMG = ROOT / "docs" / "img"


def png(drawing, name, dpi=200, pad=10):
    framed = Drawing(drawing.width + 2 * pad, drawing.height + 2 * pad)
    framed.add(Rect(0, 0, framed.width, framed.height, fillColor=ts.colors.white, strokeColor=None))
    drawing.translate(pad, pad)
    framed.add(drawing)
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "chart.pdf"
        renderPDF.drawToFile(framed, str(pdf))
        pymupdf.open(pdf)[0].get_pixmap(dpi=dpi).save(IMG / name)


def sheet_png(pdf, name, dpi=170, pad=6):
    """Rasterise an Excel range printed to PDF, cropped to its content."""
    page = pymupdf.open(pdf)[0]
    boxes = [b[:4] for b in page.get_text("blocks")] + [tuple(d["rect"]) for d in page.get_drawings()]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    clip = pymupdf.Rect(x0 - pad, y0 - pad, x1 + pad, y1 + pad) & page.rect
    page.get_pixmap(dpi=dpi, clip=clip).save(IMG / name)


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    if "--sheets" in sys.argv:
        folder = Path(sys.argv[sys.argv.index("--sheets") + 1])
        for pdf in sorted(folder.glob("*.pdf")):
            sheet_png(pdf, pdf.stem + ".png")
            print(f"rendered {pdf.stem}.png")
    m = ts.load()
    width = 4.6 * ts.inch
    png(ts.eps_bridge(m, width, height=2.6 * ts.inch), "eps-bridge.png")
    png(ts.precedent_bars(m, width, height=1.7 * ts.inch), "precedents.png")
    pymupdf.open(ts.OUT)[0].get_pixmap(dpi=110).save(IMG / "tearsheet.png")
    print(f"rendered tearsheet.png, eps-bridge.png and precedents.png to {IMG}")


if __name__ == "__main__":
    main()

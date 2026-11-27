# Exports the README images.
#  1. Key workbook ranges, rendered by desktop Excel: each range is printed to PDF (ExportAsFixedFormat),
#     then rasterised and cropped by scripts/render_images.py.
#  2. The tearsheet and its two charts (scripts/render_images.py, no Excel needed).
# The workbook is opened read-only; the print settings are discarded on close.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) "torrent_jb_sheets"
New-Item -ItemType Directory -Force $tmp | Out-Null
Get-ChildItem $tmp -Filter *.pdf | Remove-Item

$ranges = @(
    @{ Sheet = "Summary";     Range = "B2:D26";  Name = "summary" },
    @{ Sheet = "Deal";        Range = "B2:F49";  Name = "deal" },
    @{ Sheet = "Accretion";   Range = "B2:E44";  Name = "accretion" },
    @{ Sheet = "Sensitivity"; Range = "B14:H39"; Name = "sensitivity" }
)

$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false
try {
    $wb = $excel.Workbooks.Open((Join-Path $root "output\Torrent_JB_Merger_Model.xlsx"), 0, $true)
    foreach ($r in $ranges) {
        $ws = $wb.Worksheets.Item($r.Sheet)
        $ps = $ws.PageSetup
        $ps.PrintArea = $r.Range
        $ps.Zoom = $false
        $ps.FitToPagesWide = 1
        $ps.FitToPagesTall = 1
        $ws.ExportAsFixedFormat(0, (Join-Path $tmp ($r.Name + ".pdf")), 0, $true, $false)
    }
    $wb.Close($false)
}
finally {
    $excel.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
}

python (Join-Path $root "scripts\render_images.py") --sheets $tmp
if ($LASTEXITCODE -ne 0) { throw "image render failed" }

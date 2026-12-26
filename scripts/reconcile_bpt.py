"""Check that a published CMS BPT's own formulas reproduce our engine (needs LibreOffice).

python scripts/reconcile_bpt.py out/<case>/<case>_BPT2027MA.xlsm
python scripts/reconcile_bpt.py out/<case>/<case>_BPT2027PD.xlsm

Cached formula results are stripped from a temporary copy so LibreOffice must
recalculate every formula, then the template's projected allowed PMPM is compared
with the engine, line by line (MA: WS2 column H; Part D: blended allowed, column P).
"""

import json
import re
import subprocess
import sys
import tempfile
import warnings
import zipfile
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).parents[1]
xlsm = Path(sys.argv[1])
pkg = json.loads((xlsm.parent / "bid_package.json").read_text())
is_pd = "PD" in xlsm.stem.split("_")[-1]

if is_pd:
    cmap = json.loads((ROOT / "plugin/schemas/bpt_pd_2027_cell_map.json").read_text())["unit_cost"]
    sheet, col, rows = cmap["sheet"], "P", cmap["rows"]
    engine = {k: v["allowed_pmpm"] for k, v in pkg["part_d_bid"]["script_types"].items()}
else:
    cmap = json.loads((ROOT / "plugin/schemas/bpt_ma_2027_cell_map.json").read_text())["ws2_allowed"]
    sheet, col, rows = cmap["sheet"], "H", cmap["category_rows"]
    cats = pkg["ma_bid"]["worksheet_1_2_allowed"]["categories"]
    engine = {k: v["experience_pmpm"] for k, v in cats.items()}

with tempfile.TemporaryDirectory() as d:
    fresh = Path(d) / ("nocache_" + xlsm.name)
    with zipfile.ZipFile(xlsm) as zin, zipfile.ZipFile(fresh, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith("xl/worksheets/sheet"):
                data = re.sub(rb"(</f>|<f\b[^>]*/>)<v>[^<]*</v>", rb"\1", data)
            zout.writestr(item, data)
    subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", d, str(fresh)],
                   check=True, capture_output=True, timeout=300)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ws = load_workbook(Path(d) / (fresh.stem + ".xlsx"), data_only=True)[sheet]
    te = tt = 0.0
    print(f"{'line':28}{'engine':>10}{'template':>10}{'diff':>9}")
    for key, r in rows.items():
        if key not in engine:
            continue
        e, t = engine[key], ws[f"{col}{r}"].value or 0.0
        te, tt = te + e, tt + t
        print(f"{key:28}{e:10.2f}{t:10.2f}{(t / e - 1 if e else 0):9.2%}")
    print(f"{'TOTAL':28}{te:10.2f}{tt:10.2f}{(tt / te - 1):9.3%}")
    sys.exit(0 if abs(tt / te - 1) < 0.001 else 1)

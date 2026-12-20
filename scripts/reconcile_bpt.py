"""Check that the CMS template's own formulas reproduce our engine (needs LibreOffice).

python scripts/reconcile_bpt.py out/01_ma_zero_premium/01_ma_zero_premium_BPT2027MA.xlsm

Recalculates the published workbook headlessly, then compares BPT WS2 projected
experience PMPM (column H) with the engine's experience_pmpm per service category.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import load_workbook

xlsm = Path(sys.argv[1])
pkg = json.loads((xlsm.parent / "bid_package.json").read_text())
cats = pkg["ma_bid"]["worksheet_1_2_allowed"]["categories"]
rows = json.loads((Path(__file__).parents[1] / "schemas/bpt_ma_2027_cell_map.json").read_text())
rows = rows["ws2_allowed"]["category_rows"]
with tempfile.TemporaryDirectory() as d:
    subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", d, str(xlsm)],
                   check=True, capture_output=True, timeout=300)
    ws = load_workbook(next(Path(d).glob("*.xlsx")), data_only=True)["MA Allowed"]
    te = tt = 0.0
    print(f"{'cat':4}{'engine':>10}{'template':>10}{'diff':>9}")
    for code, r in rows.items():
        e, t = cats[code]["experience_pmpm"], ws[f"H{r}"].value
        te, tt = te + e, tt + t
        print(f"{code:4}{e:10.2f}{t:10.2f}{(t / e - 1):9.2%}")
    print(f"{'all':4}{te:10.2f}{tt:10.2f}{(tt / te - 1):9.3%}")
    sys.exit(0 if abs(tt / te - 1) < 0.001 else 1)

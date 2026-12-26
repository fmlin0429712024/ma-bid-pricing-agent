"""Write cell values into an .xlsx/.xlsm by editing only those cells' XML.

openpyxl rewrites the whole workbook on save and drops features it does not model
(e.g. the CMS templates' data-validation extensions). This patcher copies every
part of the package unchanged except the touched <c> elements, then asks Excel to
recalculate on open.
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def _col_index(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n


def _sheet_paths(z: zipfile.ZipFile) -> dict[str, str]:
    wb = z.read("xl/workbook.xml").decode()
    rels = z.read("xl/_rels/workbook.xml.rels").decode()
    targets = {m.group(1): m.group(2) for m in re.finditer(
        r'<Relationship[^>]*Id="([^"]+)"[^>]*Target="([^"]+)"', rels)}
    targets.update({m.group(2): m.group(1) for m in re.finditer(
        r'<Relationship[^>]*Target="([^"]+)"[^>]*Id="([^"]+)"', rels)})
    out = {}
    for m in re.finditer(r"<sheet\b[^>]*/>", wb):
        tag = m.group()
        name = re.search(r'name="([^"]+)"', tag).group(1)
        rid = re.search(r'r:id="([^"]+)"', tag).group(1)
        t = targets[rid].lstrip("/")
        out[name.replace("&amp;", "&")] = t if t.startswith("xl/") else f"xl/{t}"
    return out


def _cell_xml(ref: str, value, style: str | None) -> str:
    s = f' s="{style}"' if style else ""
    if isinstance(value, bool) or value is None:
        raise TypeError(f"unsupported value for {ref}: {value!r}")
    if isinstance(value, int | float):
        return f'<c r="{ref}"{s}><v>{value!r}</v></c>'
    return f'<c r="{ref}"{s} t="inlineStr"><is><t>{escape(str(value))}</t></is></c>'


def _set_cell(xml: str, ref: str, value) -> str:
    row = int(re.search(r"\d+", ref).group())
    cell_re = re.compile(rf'<c r="{ref}"(?P<attrs>[^>]*?)(?:/>|>.*?</c>)', re.DOTALL)
    m = cell_re.search(xml)
    if m:
        style = re.search(r's="(\d+)"', m.group("attrs"))
        return xml[:m.start()] + _cell_xml(ref, value, style and style.group(1)) + xml[m.end():]
    new = _cell_xml(ref, value, None)
    row_re = re.compile(rf'<row r="{row}"[^>]*?(?:/>|>.*?</row>)', re.DOTALL)
    rm = row_re.search(xml)
    if rm:
        r = rm.group()
        if r.endswith("/>"):
            r2 = r[:-2] + ">" + new + "</row>"
        else:
            col = _col_index(ref)
            pos = len(r) - len("</row>")
            for cm in re.finditer(r'<c r="([A-Z]+)\d+"', r):
                if _col_index(cm.group(1)) > col:
                    pos = cm.start()
                    break
            r2 = r[:pos] + new + r[pos:]
        return xml[:rm.start()] + r2 + xml[rm.end():]
    # insert a new row in order
    new_row = f'<row r="{row}">{new}</row>'
    for rm2 in re.finditer(r'<row r="(\d+)"', xml):
        if int(rm2.group(1)) > row:
            return xml[:rm2.start()] + new_row + xml[rm2.start():]
    if "<sheetData/>" in xml:
        return xml.replace("<sheetData/>", f"<sheetData>{new_row}</sheetData>")
    return xml.replace("</sheetData>", new_row + "</sheetData>")


def _force_recalc(wb_xml: str) -> str:
    if "<calcPr" in wb_xml:
        wb_xml = re.sub(r'\sfullCalcOnLoad="[^"]*"', "", wb_xml)
        return re.sub(r"<calcPr", '<calcPr fullCalcOnLoad="1"', wb_xml, count=1)
    return wb_xml.replace("</workbook>", '<calcPr fullCalcOnLoad="1"/></workbook>')


def write_cells(template: str | Path, output: str | Path,
                values: dict[tuple[str, str], object]) -> int:
    with zipfile.ZipFile(template) as zin:
        paths = _sheet_paths(zin)
        by_part: dict[str, dict[str, object]] = {}
        for (sheet, ref), v in values.items():
            by_part.setdefault(paths[sheet], {})[ref] = v
        Path(output).parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename in by_part:
                    xml = data.decode()
                    for ref, v in by_part[item.filename].items():
                        xml = _set_cell(xml, ref, v)
                    data = xml.encode()
                elif item.filename == "xl/workbook.xml":
                    data = _force_recalc(data.decode()).encode()
                elif item.filename == "xl/calcChain.xml":
                    pass  # unchanged: we only write constants into input cells
                zout.writestr(item, data)
    return len(values)

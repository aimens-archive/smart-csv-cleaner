"""Check CSV imports, cleaning rules and downloads in Chromium with Playwright."""

import csv
import json
import os
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from openpyxl import load_workbook
from playwright.sync_api import sync_playwright

with sync_playwright() as pw, tempfile.TemporaryDirectory() as scratch:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page(viewport={"width": 1320, "height": 810}, device_scale_factor=1.5)
    screenshots = Path(__file__).parent / "screenshots"
    screenshots.mkdir(exist_ok=True)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(Path(__file__).with_name("index.html").as_uri())
    page.screenshot(path=str(screenshots / "import.png"))
    page.click("#start button:last-child")
    assert page.evaluate("stats.rowsOut") == 6
    page.check("#unique")
    page.select_option("#col", "2")
    page.screenshot(path=str(screenshots / "review.png"), full_page=True)
    assert page.evaluate("stats.unresolved") == 3
    assert page.evaluate("output()[1][2]") == "2025-01-22"
    page.select_option("#order", "day")
    assert page.evaluate("output()[2][2]") == "2025-04-03"
    assert page.evaluate("output()[4][2]") == "31/02/2025"
    page.fill("#search", "Amir")
    for kind in ["csv", "excel", "legacy", "report"]:
        with page.expect_download() as download:
            page.click("#" + kind)
        path = Path(scratch) / kind
        download.value.save_as(path)
        if kind == "csv":
            with path.open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
            assert len(rows) == 6 and rows[-1][-1] == "'=1+1"
            assert rows[1][:2] == ["0001", "Lina"]
        elif kind == "excel":
            with path.open("rb") as stream:
                sheet = load_workbook(stream).active
            assert sheet["A2"].value == "0001"
            assert sheet["E6"].value == "=1+1" and sheet["E6"].data_type == "s"
            assert sheet.auto_filter.ref == "A1:E6" and sheet.freeze_panes == "A2"
        elif kind == "legacy":
            cells = ET.parse(path).findall(".//{*}Data")
            assert cells[5].text == "0001" and cells[-1].text == "=1+1"
        else:
            assert json.loads(path.read_text())["stats"]["removed"] == 2
    page.reload()

    def upload(body):
        page.set_input_files("#file", {"name": "sample.csv", "mimeType": "text/csv", "buffer": body})
        page.wait_for_selector("#work")

    upload('A,A,,Ä\r\n"hello, ""you""","two\nlines",,café\r\n1,2'.encode("cp1252"))
    page.wait_for_function("valid")
    assert page.evaluate("headers") == ["A", "A_2", "column_3", "Ä"]
    assert page.evaluate("output()[1]") == ['hello, "you"', 'two\nlines', '', 'café']
    assert page.evaluate("stats.ragged") == 1
    page.reload()
    upload(b'a,b\n1,"oops')
    page.wait_for_selector("#error")
    assert page.is_disabled("#csv")
    page.reload()
    upload("01\t02\n03\t04".encode("utf-16"))
    page.uncheck("#head")
    assert page.evaluate("output()[1]") == ["01", "02"]
    assert not errors, errors
    browser.close()
    print("Browser and export checks passed")

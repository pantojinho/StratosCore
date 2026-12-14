# SPDX-License-Identifier: MIT
# Copyright (c) 2026 StratosCore contributors
"""Reconcile the unfilled December RFQ template and its ZIP with the candidate BOM."""
from collections import Counter
import csv
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RFQ = ROOT / "cotacao"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def groups():
    coded, allowances = Counter(), []
    omitted = dnp = 0
    with (ROOT / "outputs/bom_candidate.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            qty = int(row["Qty"])
            code, value = row["MPN"], row["Value"]
            if row["DNP"]:
                dnp += qty
            elif code and "TBD" not in code:
                coded[code] += qty
            elif "TBD" in value:
                omitted += qty
            else:
                kind = {"R": "Resistor", "C": "Capacitor", "L": "Inductor", "Q": "MOSFET"}
                case = row["Footprint"].split(":")[-1]
                size = case if case == "SOT-23" else re.search(r"_(\d{4})_", case)[1]
                allowances.append((value, kind[row["Refs"][0]] + " " + size, qty))
    require((len(coded), sum(coded.values()), len(allowances), sum(a[2] for a in allowances),
             omitted, dnp) == (39, 47, 51, 169, 23, 6), "Review RFQ coverage after BOM changes")
    rows = [(code, "Code to confirm", n) for code, n in sorted(coded.items())]
    rows.append(("AFY240320A1-2.8INTH-C1", "Display + touch", 1))
    with (RFQ / "pricing-only.csv").open(encoding="utf-8-sig") as f:
        source = [(r["Candidate code"], int(r["Net qty for 5"])) for r in csv.DictReader(f)]
    require(source == [(code, n*5) for code, _, n in rows], "Candidate code or display mismatch")
    return rows + allowances


def sheet_values(book, index):
    doc = ET.fromstring(book.read(f"xl/worksheets/sheet{index}.xml"))
    # Check the stored template as exported, including cached quantities.
    return {cell.get("r"): cell.findtext("{*}v") for cell in doc.findall(".//{*}c")}


def main():
    with ZipFile(RFQ / "StratosCore-RFQ.zip") as package:
        require(sorted(package.namelist()) == ["RFQ.txt", "StratosCore-RFQ.xlsx"], "RFQ contents")
        for name in package.namelist():
            require(package.read(name) == (RFQ / name).read_bytes(), f"Outdated ZIP entry {name}")
    with ZipFile(RFQ / "StratosCore-RFQ.xlsx") as book:
        require(book.testzip() is None, "Corrupt workbook")
        estimate, parts = sheet_values(book, 1), sheet_values(book, 2)
    require(estimate["B5"] == "5", "Lot size")
    for column in ("B", "C"):
        for i in (10, 11, 12, 18, 19):
            require(estimate[column+str(i)] == "Pending", f"Expected Pending at {column}{i}")
        for i in range(13, 18):
            require(not estimate.get(column+str(i)), f"Unexpected cost at {column}{i}")
    for i, (label, basis, qty) in enumerate(groups(), 8):
        actual = [parts[f"{col}{i}"] for col in "ABCD"]
        require(actual == [label, basis, str(qty), str(qty*5)], f"Parts row {i} {actual}")
        require(not any(parts.get(f"{col}{i}") for col in "EFGHIJ"), f"Unexpected price or data at {i}")
    print("RFQ ZIP and 91 pricing rows agree. Per board: 47 coded + 169 allowances + 23 omitted.")
    print("Display priced separately. All prices missing as expected. No manufacturing files.")


if __name__ == "__main__":
    main()

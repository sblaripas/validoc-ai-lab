"""Shared path/identity helpers for ValiDoc AI 3.0 corpus inventory (no manifest.csv required)."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

CITY_MAP = {"CMaputo": "Maputo", "cmaputo": "Maputo"}

# Folder segment like: 1787842521_C1CMaputo1972L1 or 1790836628_C1Beira1963L1_almerindo.pacule
FOLDER_ID_RE = re.compile(
    r"(?P<batch>\d+)_(?:C(?P<office>\d))?(?P<city>CMaputo|Maputo|Beira|Nampula)"
    r"(?P<year>\d{4})L(?P<book>[0-9A-Za-z]+)",
    re.I,
)
# e.g. Nampula__1998_L1D_0001.jpg (double underscore, missing office in name)
FN_DOUBLE_US_RE = re.compile(
    r"(?P<city>CMaputo|Maputo|Beira|Nampula)__?(?P<year>\d{4})_L(?P<book>[0-9A-Za-z]+)_"
    r"(?P<page>\d{3,5})\.jpg$",
    re.I,
)
# Filename patterns
FN_STD_RE = re.compile(
    r"(?:C(?P<office>\d))?(?P<city>CMaputo|Maputo|Beira|Nampula)_C(?P<office2>\d)_"
    r"(?P<year>\d{4})_L(?P<book>[0-9A-Za-z]+)_(?P<page>\d{3,5})\.jpg$",
    re.I,
)
FN_ALT_RE = re.compile(
    r"(?:C(?P<office>\d))?(?P<city>CMaputo|Maputo|Beira|Nampula)(?P<year>\d{4})L(?P<book>[0-9A-Za-z]+)"
    r".*?_(?P<page>\d{3,5})\.jpg$",
    re.I,
)
FN_B41_RE = re.compile(r"B41_(?P<page>\d{3,5})\.jpg$", re.I)
PAGE_TAIL_RE = re.compile(r"_(\d{3,5})\.jpg$", re.I)

OPERATOR_RE = re.compile(
    r"_(?P<op>[a-z]+\.[a-z]+)(?:_|/|$)",
    re.I,
)


def norm_path(path: str) -> str:
    p = path.replace("\\", "/")
    if not p.startswith("./"):
        p = "./" + p.lstrip("/")
    return p


def root_of(path: str) -> str:
    parts = norm_path(path).split("/")
    return parts[1] if len(parts) > 1 else parts[0]


def parse_identity(path: str) -> dict[str, Any]:
    """Folder-first identity (P0 fix). Never leave city/year/book empty if folder encodes them."""
    p = norm_path(path)
    parts = p.split("/")
    city = year = book = office = page = operator = ""

    # Search folder segments from root toward leaf
    for seg in parts[1:-1]:
        m = FOLDER_ID_RE.search(seg)
        if m:
            city = CITY_MAP.get(m.group("city"), m.group("city"))
            year = m.group("year")
            book = m.group("book")
            office = f"C{m.group('office')}"
            break

    # Operator from any segment
    for seg in parts:
        om = OPERATOR_RE.search("_" + seg if not seg.startswith("_") else seg)
        if not om:
            om = re.search(r"(?P<op>[a-z]+\.[a-z]+)", seg, re.I)
        if om and "." in om.group("op"):
            operator = om.group("op").lower()
            break

    name = parts[-1]
    for rx in (FN_DOUBLE_US_RE, FN_STD_RE, FN_ALT_RE):
        m = rx.search(name)
        if m:
            if not city:
                city = CITY_MAP.get(m.group("city"), m.group("city"))
            if not year:
                year = m.group("year")
            if not book:
                book = m.group("book")
            if not office:
                off = m.groupdict().get("office") or m.groupdict().get("office2")
                if off:
                    office = f"C{off}"
            page = m.group("page")
            break
    if not page:
        bm = FN_B41_RE.search(name)
        if bm:
            page = bm.group("page")
        else:
            tm = PAGE_TAIL_RE.search(name)
            if tm:
                page = tm.group(1)

    # B41 Maputo 1972 L1: folder has C1CMaputo1972L1
    if not city or not year or not book:
        for seg in parts:
            m = FOLDER_ID_RE.search(seg)
            if m:
                city = city or CITY_MAP.get(m.group("city"), m.group("city"))
                year = year or m.group("year")
                book = book or m.group("book")
                office = office or f"C{m.group('office')}"

    if office in ("CNone", "C", "None"):
        office = ""
    unknown = not (city and year and book)
    book_key = f"{city.upper()}_{year}_L{book}" if not unknown else "UNKNOWN"
    page_no = int(page) if page.isdigit() else None

    return {
        "path": p,
        "basename": name,
        "root": root_of(p),
        "city": city or "UNKNOWN",
        "year": year or "UNKNOWN",
        "book": book or "UNKNOWN",
        "office": office or "",
        "page": page or "",
        "page_no": page_no,
        "operator": operator,
        "book_id": book_key,
        "unknown": unknown,
    }


def scan_tier(size: int | None) -> str:
    if size is None:
        return "unknown"
    if size < 20_000:
        return "corrupt"
    if size >= 1_500_000:
        return "high_res"
    return "standard"


def decade(year: str) -> str:
    if year.isdigit() and len(year) == 4:
        return f"{year[:3]}0s"
    return "unknown"

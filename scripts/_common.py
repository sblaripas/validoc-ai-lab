"""Shared helpers. Assumes manifest.csv columns:
path,city,office,year,book,page,width,height,dpi,bytes,sha256 (extra columns ignored)."""
import re
from pathlib import Path

ROOT_RANK = {"images": 0, "images 2": 1, "Imagens 2": 9}   # lower = preferred
CITY_MAP = {"CMaputo": "Maputo"}

FOLDER_RE = re.compile(r"/\d+_(?:C(?P<off>\d))?(?P<city>CMaputo|Maputo|Beira|Nampula)(?P<year>\d{4})L(?P<book>[0-9A-Za-z]+?)(?:_|/)")
PAGE_RE = re.compile(r"_(\d{4})\.jpg$|B41_(\d{4})\.jpg$", re.I)

def norm(path):
    p = path.replace("\\", "/")
    return p if p.startswith("./") else "./" + p

def root_of(path):
    return norm(path).split("/")[1]

def parse_identity(row):
    """Return (city, year, book, office, page_no). Manifest fields win; folder name is the fallback,
    which fixes B41_*.jpg (Maputo 1972 L1) and Nampula 1998 L1D."""
    p = norm(row["path"])
    m = FOLDER_RE.search(p)
    city = (row.get("city") or "").strip() or (m and m["city"]) or ""
    year = (row.get("year") or "").strip() or (m and m["year"]) or ""
    book = (row.get("book") or "").strip() or (m and m["book"]) or ""
    office = (row.get("office") or "").strip() or (m and m["off"] and "C" + m["off"]) or ""
    page = (row.get("page") or "").strip()
    if not page:
        pm = PAGE_RE.search(p)
        page = (pm and (pm[1] or pm[2])) or ""
    city = CITY_MAP.get(city, city)
    return city, year, book, office, page

def book_id(city, year, book):
    if not (city and year and book):
        raise ValueError(f"unresolvable book identity: {city!r} {year!r} {book!r}")
    return f"{city.upper()}_{year}_L{book}"

def to_int(v, default=0):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return default

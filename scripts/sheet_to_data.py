#!/usr/bin/env python3
"""Turn the lab content spreadsheet into CSV files in _data/.

Usage:
  python scripts/sheet_to_data.py --csv-dir _sheet
  python scripts/sheet_to_data.py --xlsx path/to/lab_website_content.xlsx
  python scripts/sheet_to_data.py --sheet-id <Google Sheet ID>

With --csv-dir the tabs are read from <tab>.csv files, such as
_sheet/people.csv. The "Publish to website" button in the Google Sheet
writes those files (see scripts/google-apps-script/).

With --sheet-id the sheet is read through the Google Sheets API using a
service account. The key is read from the GOOGLE_SERVICE_ACCOUNT_JSON
environment variable. The sheet stays private. It only needs to be shared
with the service account email as a Viewer.

Only the columns listed in TABS are written. Any other column in the sheet
(for example private notes) is ignored and never reaches the website.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_data")

# tab name -> (output file, columns, required columns)
TABS = {
    "People": ("people", ["group", "order", "name", "role", "photo", "website", "show"], ["group", "name"]),
    "Publications": ("publications", ["year", "title", "authors", "venue", "image", "bibtex", "ieee", "arxiv",
                                      "video", "project_page", "code", "show"], ["year", "title"]),
    "News": ("news", ["date", "headline", "show"], ["date", "headline"]),
    "Courses": ("courses", ["term", "code", "title", "url", "show"], ["title"]),
    "Positions": ("positions", ["title", "apply_link", "description", "open"], ["title"]),
    "Carousel": ("carousel", ["image", "caption", "show"], ["image"]),
}
GROUPS = ["director", "phd", "student", "collaborator", "past_collaborator", "alumni"]
# Extra columns worked out from the sheet, written after the sheet's own.
DERIVED = {"People": ["now", "level"]}


def person_extras(item):
    """Split "role -> where they went" and tag students as ms or ug."""
    role = item["role"]
    now = ""
    for arrow in ("->", "→"):
        if arrow in role:
            role, now = (x.strip() for x in role.split(arrow, 1))
            break
    item["role"], item["now"] = role, now
    # The placeholder picture means "no photo", so initials show instead.
    if item["photo"].strip().lower().endswith("placeholder.svg"):
        item["photo"] = ""
    r = role.lower()
    if r.startswith(("ms", "m.s", "master")):
        item["level"] = "ms"
    elif r.startswith(("ug", "undergrad", "b.s", "bs ")):
        item["level"] = "ug"
    else:
        item["level"] = ""
# A sync that would shrink these tabs to nothing is almost surely a mistake.
MUST_NOT_BE_EMPTY = ["People", "Publications", "News"]


class SheetError(Exception):
    pass


def cell_text(v):
    if v is None:
        return ""
    if isinstance(v, (dt.datetime, dt.date)):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def read_xlsx(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    return {ws.title: [[cell_text(c) for c in row] for row in ws.iter_rows(values_only=True)] for ws in wb}


def read_csv_dir(path):
    out = {}
    for tab in TABS:
        f = os.path.join(path, tab.lower() + ".csv")
        if os.path.exists(f):
            with open(f, newline="", encoding="utf-8") as fh:
                out[tab] = [[cell_text(c) for c in row] for row in csv.reader(fh)]
    return out


def read_google(sheet_id):
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession

    raw = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON", "")
    if not raw:
        raise SheetError("GOOGLE_SERVICE_ACCOUNT_JSON is not set.")
    creds = service_account.Credentials.from_service_account_info(
        json.loads(raw), scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"])
    session = AuthorizedSession(creds)
    url = f"https://sheets.googleapis.com/v4/spreadsheets/{sheet_id}/values:batchGet"
    params = [("ranges", f"'{t}'") for t in TABS] + [("valueRenderOption", "FORMATTED_VALUE")]
    r = session.get(url, params=params, timeout=60)
    if r.status_code != 200:
        raise SheetError(f"Google Sheets API error {r.status_code}: {r.text[:500]}")
    out = {}
    for vr in r.json().get("valueRanges", []):
        name = vr["range"].split("!")[0].strip("'")
        out[name] = [[cell_text(c) for c in row] for row in vr.get("values", [])]
    return out


def norm_date(s, where):
    s = s.strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S", "%d %b %Y", "%d %B %Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            return dt.datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    raise SheetError(f"{where}: date '{s}' is not in YYYY-MM-DD format.")


def yes(s):
    return s.strip().lower() not in ("no", "n", "false", "0", "hide")


def to_int(s, where, default=0):
    if not s.strip():
        return default
    try:
        return int(float(s))
    except ValueError:
        raise SheetError(f"{where}: '{s}' should be a number.")


def clean(tabs):
    result = {}
    errors = []
    for tab, (_, cols, required) in TABS.items():
        rows = tabs.get(tab)
        if rows is None:
            errors.append(f"Tab '{tab}' is missing.")
            continue
        if not rows:
            errors.append(f"Tab '{tab}' has no header row.")
            continue
        header = [h.strip().lower() for h in rows[0]]
        missing = [c for c in cols if c not in header]
        if missing:
            errors.append(f"Tab '{tab}' is missing columns: {', '.join(missing)}.")
            continue
        idx = {c: header.index(c) for c in cols}
        items = []
        for n, row in enumerate(rows[1:], start=2):
            item = {c: (row[idx[c]] if idx[c] < len(row) else "").strip() for c in cols}
            if not any(item.values()):
                continue
            where = f"{tab} row {n}"
            try:
                for c in required:
                    if not item[c]:
                        raise SheetError(f"{where}: '{c}' is empty.")
                if "show" in item and not yes(item["show"] or "yes"):
                    continue
                if "open" in item and not yes(item["open"] or "yes"):
                    continue
                if tab == "People":
                    item["group"] = re.sub(r"[\s-]+", "_", item["group"].strip().lower())
                    if item["group"] not in GROUPS:
                        raise SheetError(f"{where}: group must be one of {', '.join(GROUPS)}.")
                    item["_sort"] = (GROUPS.index(item["group"]), to_int(item["order"], where, 9999), n)
                    person_extras(item)
                elif tab == "Publications":
                    item["year"] = str(to_int(item["year"], where))
                    item["_sort"] = (-int(item["year"]), n)
                elif tab == "News":
                    item["date"] = norm_date(item["date"], where)
                    item["_sort"] = (item["date"], -n)
                else:
                    item["_sort"] = n
                items.append(item)
            except SheetError as e:
                errors.append(str(e))
        reverse = tab == "News"
        items.sort(key=lambda i: i["_sort"], reverse=reverse)
        for i in items:
            del i["_sort"]
            i.pop("show", None)
            i.pop("open", None)
        if tab in MUST_NOT_BE_EMPTY and not items:
            errors.append(f"Tab '{tab}' has no rows. Refusing to empty that page.")
        result[tab] = items
    if errors:
        raise SheetError("\n".join(errors))
    return result


def load_broken(out_dir):
    path = os.path.join(out_dir, "broken_links.csv")
    if not os.path.exists(path):
        return set()
    with open(path, newline="", encoding="utf-8") as f:
        return {r["url"].strip() for r in csv.DictReader(f) if r.get("url")}


def hide_broken(result, broken):
    """Blank link cells, and unlink Markdown links, that the link check found broken."""
    if not broken:
        return
    md = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
    for items in result.values():
        for item in items:
            for k, v in item.items():
                if not isinstance(v, str) or not v:
                    continue
                if v.strip() in broken:
                    item[k] = ""
                elif "](" in v:
                    item[k] = md.sub(lambda m: m.group(1) if m.group(2) in broken else m.group(0), v)


def write(result, out_dir):
    hide_broken(result, load_broken(out_dir))
    changed = []
    for tab, items in result.items():
        name, cols, _ = TABS[tab]
        cols = [c for c in cols if c not in ("show", "open")] + DERIVED.get(tab, [])
        path = os.path.join(out_dir, f"{name}.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            w.writerows(items)
        changed.append(f"{path}: {len(items)} rows")
    return changed


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--csv-dir")
    src.add_argument("--xlsx")
    src.add_argument("--sheet-id")
    ap.add_argument("--out", default=DATA_DIR)
    a = ap.parse_args()
    try:
        if a.csv_dir:
            tabs = read_csv_dir(a.csv_dir)
        elif a.xlsx:
            tabs = read_xlsx(a.xlsx)
        else:
            tabs = read_google(a.sheet_id.strip())
        result = clean(tabs)
    except SheetError as e:
        print("The spreadsheet has problems. Nothing was changed.\n" + str(e), file=sys.stderr)
        sys.exit(1)
    for line in write(result, os.path.abspath(a.out)):
        print(line)


if __name__ == "__main__":
    main()

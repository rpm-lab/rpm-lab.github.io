#!/usr/bin/env python3
"""Check every link and image in the spreadsheet content.

Reads the tabs in _sheet/ (written by "Website > Publish to website").
Writes _data/broken_links.csv. sheet_to_data.py then hides those links
on the site, so a later publish from the sheet does not bring them back.
A link that works again on a later check is shown again.

Only clear failures are hidden: a missing repo file, HTTP 404 or 410, or a
site that cannot be reached at all. Other errors, such as 403 from sites
that block robots, are only reported.

With GITHUB_TOKEN and GITHUB_REPOSITORY set, it also opens or updates one
GitHub issue with the results, and closes it when everything works.
"""
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHEET = os.path.join(ROOT, "_sheet")
OUT = os.path.join(ROOT, "_data", "broken_links.csv")
ISSUE_TITLE = "Broken links on the website"

# tab file -> (column used to name the row, link columns, markdown text columns)
SOURCES = {
    "people": ("name", ["photo", "website"], []),
    "publications": ("title", ["image", "bibtex", "ieee", "arxiv", "video", "project_page", "code"], []),
    "news": ("date", [], ["headline"]),
    "courses": ("title", ["url"], []),
    "positions": ("title", ["apply_link"], ["description"]),
    "carousel": ("image", ["image"], []),
}
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
UA = "Mozilla/5.0 (compatible; rpm-lab-link-check/1.0; +https://rpm-lab.github.io)"


def collect():
    found = []  # (url, tab, row label, column)
    for tab, (label_col, link_cols, md_cols) in SOURCES.items():
        path = os.path.join(SHEET, tab + ".csv")
        if not os.path.exists(path):
            continue
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if (row.get("show") or row.get("open") or "yes").strip().lower() == "no":
                    continue
                label = (row.get(label_col) or "").strip()[:80]
                for c in link_cols:
                    v = (row.get(c) or "").strip()
                    if v:
                        found.append((v, tab, label, c))
                for c in md_cols:
                    for u in MD_LINK.findall(row.get(c) or ""):
                        found.append((u, tab, label, c))
    return found


def check(url):
    """Returns (state, detail). state is ok, broken or unsure."""
    if "://" not in url:
        if url.startswith(("mailto:", "#")):
            return "ok", ""
        local = os.path.join(ROOT, url.lstrip("/").split("#")[0].split("?")[0])
        if os.path.exists(local) or os.path.exists(local + ".html"):
            return "ok", ""
        return "broken", "file not found in the repo"
    last = ""
    for attempt in range(2):
        for method in ("HEAD", "GET"):
            try:
                req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=25) as r:
                    if r.status < 400:
                        return "ok", ""
                    last = f"HTTP {r.status}"
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code in (404, 410) and method == "GET":
                    return "broken", last
                if e.code in (405, 404, 410, 403, 400) and method == "HEAD":
                    continue  # some sites reject HEAD, try GET
            except Exception as e:  # DNS, refused, TLS, timeout
                last = type(e).__name__ + ": " + str(getattr(e, "reason", e))[:120]
        time.sleep(3)
    if last.startswith("URLError") and ("Name or service" in last or "nodename" in last or "refused" in last):
        return "broken", last
    return "unsure", last


def github_issue(broken, unsure):
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        return
    api = f"https://api.github.com/repos/{repo}"

    def call(method, path, body=None):
        req = urllib.request.Request(api + path, method=method, data=json.dumps(body).encode() if body else None,
                                     headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                                              "Content-Type": "application/json", "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"null")

    issues = call("GET", "/issues?state=open&per_page=100&creator=github-actions%5Bbot%5D")
    existing = next((i for i in issues if i["title"] == ISSUE_TITLE), None)
    if not broken and not unsure:
        if existing:
            call("POST", f"/issues/{existing['number']}/comments", {"body": "All links work now. Closing."})
            call("PATCH", f"/issues/{existing['number']}", {"state": "closed"})
        return

    def table(rows):
        lines = ["| Tab | Row | Column | Link | Problem |", "| --- | --- | --- | --- | --- |"]
        for (url, tab, label, col), detail in rows:
            lines.append(f"| {tab} | {label.replace('|', '/')} | {col} | {url} | {detail} |")
        return "\n".join(lines)

    notify = " ".join("@" + u for u in os.environ.get("NOTIFY_USERS", "").split() if u)
    body = [f"The monthly link check ran on {time.strftime('%Y-%m-%d')}. {notify}".strip(), ""]
    if broken:
        body += ["## Hidden from the site", "",
                 "These are broken, so the site no longer shows them. Fix or remove them in the spreadsheet, "
                 "then publish. A link that works again on a later check comes back by itself.", "", table(broken), ""]
    if unsure:
        body += ["## Could not check", "",
                 "These sites refused the check or did not answer. They are still shown. Please open them once by hand.",
                 "", table(unsure), ""]
    text = "\n".join(body)
    if existing:
        call("PATCH", f"/issues/{existing['number']}", {"body": text})
        call("POST", f"/issues/{existing['number']}/comments", {"body": f"Updated by the check on {time.strftime('%Y-%m-%d')}. {notify}".strip()})
    else:
        call("POST", "/issues", {"title": ISSUE_TITLE, "body": text})


def main():
    if not os.path.isdir(SHEET):
        print("No _sheet folder yet. Publish from the spreadsheet first.")
        return
    found = collect()
    urls = sorted({u for u, *_ in found})
    print(f"Checking {len(urls)} links ...")
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = dict(zip(urls, ex.map(check, urls)))
    broken = [(f, results[f[0]][1]) for f in found if results[f[0]][0] == "broken"]
    unsure = [(f, results[f[0]][1]) for f in found if results[f[0]][0] == "unsure"]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["url", "problem"])
        for u in urls:
            if results[u][0] == "broken":
                w.writerow([u, results[u][1]])
    for (u, tab, label, col), d in broken:
        print(f"BROKEN  {tab}/{label}/{col}: {u} ({d})")
    for (u, tab, label, col), d in unsure:
        print(f"UNSURE  {tab}/{label}/{col}: {u} ({d})")
    print(f"{len(broken)} broken, {len(unsure)} could not be checked.")
    github_issue(broken, unsure)


if __name__ == "__main__":
    main()

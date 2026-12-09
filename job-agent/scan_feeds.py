#!/usr/bin/env python3
"""Daily candidate harvester for the job-hunting agent.

Reads public remote-job feeds (Remotive API, Remote OK API, We Work Remotely RSS,
Working Nomads API), keeps titles that match config keywords, drops region-locked
roles that exclude Colombia, removes URLs already known (pass --known file with one
URL per line, exported from Notion), and checks each remaining link's HTTP status.

It never applies to anything and never bypasses bot protection: pages that answer
403/challenge are reported as needs_manual_check.

Usage: python3 scan_feeds.py --known known_urls.txt --out candidates.json
"""
import argparse, html, json, re, sys, urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"
HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE / "config.json").read_text())
KW = re.compile("|".join(re.escape(k) for k in CFG["keywords"]), re.I)


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def status(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read(200000).decode("utf-8", "ignore")
            if "job does not exist" in body.lower() or "no longer accepting" in body.lower():
                return "closed"
            if "Just a moment" in body[:3000]:
                return "needs_manual_check"
            return "open"
    except urllib.error.HTTPError as e:
        return {404: "closed", 410: "closed", 403: "needs_manual_check"}.get(e.code, f"http_{e.code}")
    except Exception as e:  # network / DNS
        return f"error:{type(e).__name__}"


def harvest():
    out = []
    def add(src, title, company, region, date, url, salary=""):
        if not KW.search(title or ""):
            return
        if any(x in (region or "").lower() for x in CFG["exclude_regions"]):
            return
        out.append(dict(source=src, title=title, company=company, region=region,
                        date=(date or "")[:16], url=url.split("?utm")[0], salary=salary))
    try:
        for q in ("category=marketing", "search=video", "search=social%20media"):
            for j in json.loads(get(f"https://remotive.com/api/remote-jobs?{q}&limit=300"))["jobs"]:
                add("Remotive", j["title"], j["company_name"], j.get("candidate_required_location"),
                    j.get("publication_date"), j["url"], j.get("salary", ""))
    except Exception as e: print("remotive:", e, file=sys.stderr)
    try:
        for j in json.loads(get("https://remoteok.com/api"))[1:]:
            add("Remote OK", j.get("position"), j.get("company"), j.get("location"), j.get("date"),
                j.get("url", ""), f'{j.get("salary_min", "")}-{j.get("salary_max", "")}')
    except Exception as e: print("remoteok:", e, file=sys.stderr)
    for cat in ("remote-sales-and-marketing-jobs", "remote-design-jobs"):
        try:
            t = get(f"https://weworkremotely.com/categories/{cat}.rss")
            for it in re.findall(r"<item>(.*?)</item>", t, re.S):
                g = lambda k: html.unescape((re.search(f"<{k}>(.*?)</{k}>", it, re.S) or [None, ""])[1])
                title = g("title")
                comp, _, pos = title.partition(": ")
                add("We Work Remotely", pos or title, comp, g("region"), g("pubDate"), g("link"))
        except Exception as e: print("wwr:", e, file=sys.stderr)
    try:
        for j in json.loads(get("https://www.workingnomads.com/api/exposed_jobs/")):
            add("Working Nomads", j.get("title"), j.get("company_name"), j.get("location"),
                j.get("pub_date"), j.get("url", ""))
    except Exception as e: print("workingnomads:", e, file=sys.stderr)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--known", help="file with known URLs, one per line")
    ap.add_argument("--out", default="candidates.json")
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args()
    known = set()
    if a.known and Path(a.known).exists():
        known = {l.strip().split("?utm")[0] for l in Path(a.known).read_text().splitlines() if l.strip()}
    seen, rows = set(), []
    for r in harvest():
        if r["url"] in known or r["url"] in seen:
            continue
        seen.add(r["url"])
        r["link_status"] = "unchecked" if a.no_check else status(r["url"])
        rows.append(r)
    Path(a.out).write_text(json.dumps(rows, indent=2, ensure_ascii=False))
    for r in rows:
        print(f'{r["link_status"]:20} {r["source"]:16} {r["company"][:28]:28} {r["title"][:60]}')
    print(f"{len(rows)} new candidates -> {a.out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Meta guard za bixie.ba: canonical, description, og tagovi.

Rodjen iz bug-a 27.11.2026: 39 news postova je imalo canonical na
/blog/posts/zoho-crm-implementacija (i pokvaren og:title sa sirovim navodnicima),
pa ih je Google tretirao kao duplikate Zoho teksta.

Pokretanje: python3 scripts/check_meta.py   (exit 1 = greska)
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://bixie.ba"
LANG_PREFIXES = ("/en/", "/de/")


def read_head(path):
    h = open(path, encoding="utf-8", errors="replace").read()
    return h, h.split("</head>")[0]


def meta(head, pat):
    m = re.search(pat, head, re.I | re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def main():
    errors, warnings = [], []
    pages = sorted(glob.glob(ROOT + "/**/index.html", recursive=True)) + sorted(glob.glob(ROOT + "/*.html"))
    for p in pages:
        rel = p.replace(ROOT, "").replace("/index.html", "") or "/"
        if rel == "/404.html":
            continue
        h, head = read_head(p)
        if h.count("</head>") != 1:
            errors.append(f"{rel}: </head> x{h.count('</head>')}")
            continue
        if re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', head, re.I):
            continue  # hvala / 404 i sl. namjerno noindex
        canon = meta(head, r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)')
        desc = meta(head, r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']>')
        title = meta(head, r"<title[^>]*>(.*?)</title>")
        ogt = meta(head, r'<meta property="og:title" content="([^"]*)">')
        if not canon:
            errors.append(f"{rel}: nema canonical")
        elif len(re.findall(r'rel=["\']canonical["\']', head)) != 1:
            errors.append(f"{rel}: canonical x{len(re.findall(r'rel=.canonical.', head))}")
        elif not rel.startswith(LANG_PREFIXES) and canon.rstrip("/").replace(BASE, "") != rel.rstrip("/"):
            errors.append(f"{rel}: canonical -> {canon}")
        if not desc:
            errors.append(f"{rel}: nema description")
        elif not 50 <= len(desc) <= 160:
            warnings.append(f"{rel}: description {len(desc)} znakova")
        if rel.startswith("/blog/posts/") and ogt and ogt.lower() != title.lower():
            errors.append(f"{rel}: og:title != title")
        for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', head, re.S):
            try:
                json.loads(blob)
            except ValueError:
                errors.append(f"{rel}: neispravan JSON-LD")
                break
        if re.search(r'content="[^"\n]*"[^>\n]*"\s*>', head):
            errors.append(f"{rel}: pokvaren meta tag (sirovi navodnik)")
    for w in warnings:
        print("WARN", w)
    for e in errors:
        print("FAIL", e)
    print(f"{len(pages)} stranica, {len(errors)} greske, {len(warnings)} upozorenja")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Validate the generated site with Python's standard library."""
from html.parser import HTMLParser
import json
from pathlib import Path
import posixpath
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://gruaspl.es"
TEL = "+34671448639"
LANGS = {"es", "ca", "en", "x-default"}

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.alts, self.schema, self.faq_text = set(), [], {}, [], []
        self.canonical = self.lang = None
        self.in_json = False
        self.in_details = False
        self.faq_data = None
        self.h1 = 0
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if "id" in d:
            self.ids.add(d["id"])
        self.links += [(tag, d, d[k]) for k in ("href", "src") if d.get(k)]
        self.links += [(tag, d, value.strip().split()[0])
                       for value in (d.get("srcset") or "").split(",") if value.strip()]
        if tag == "html":
            self.lang = d.get("lang")
        if tag == "h1":
            self.h1 += 1
        if tag == "link" and d.get("rel") == "canonical":
            self.canonical = d.get("href")
        if tag == "link" and d.get("rel") == "alternate":
            self.alts[d.get("hreflang")] = d.get("href")
        if tag == "script" and d.get("type") == "application/ld+json":
            self.in_json = True
        if tag == "details":
            self.in_details = True
        if self.in_details and tag in {"summary", "p"}:
            self.faq_data = (tag, [])

    def handle_data(self, data):
        if self.in_json:
            self.schema.append(json.loads(data))
        if self.faq_data:
            self.faq_data[1].append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_json = False
        if tag == "details":
            self.in_details = False
        if self.faq_data and tag == self.faq_data[0]:
            self.faq_text.append((tag, "".join(self.faq_data[1])))
            self.faq_data = None

def main():
    pages = {f.relative_to(ROOT).as_posix(): Page(f) for f in ROOT.rglob("*.html") if ".git" not in f.parts}
    errors = []

    def check(is_ok, page, problem):
        if not is_ok:
            errors.append(f"{page}: {problem}")

    def route(url):
        path = unquote(urlsplit(url).path.lstrip("/"))
        return path + "index.html" if not path or path.endswith("/") else path

    sitemap = ET.parse(ROOT / "sitemap.xml")
    urls = sitemap.findall("{*}url")
    for entry in urls:
        canonical = entry.findtext("{*}loc")
        name = route(canonical)
        page = pages.get(name)
        check(page is not None, name, "listed sitemap page does not exist")
        if page is None:
            continue
        check(set(page.alts) == LANGS, name, "missing hreflang")
        check({el.get("hreflang"): el.get("href") for el in entry.findall("{*}link")} == page.alts,
              name, "sitemap alternates differ from HTML")
        check(page.canonical == canonical == page.alts.get(page.lang), name, "bad canonical or language")
        for lang, alt in page.alts.items():
            alternate = pages.get(route(alt))
            check(alternate is not None and alternate.alts == page.alts
                  and alternate.lang == ("es" if lang == "x-default" else lang), name, f"invalid reciprocal alternate {lang}: {alt}")

    for name, page in pages.items():
        check(page.h1 == 1, name, "expected one H1")
        phone, whatsapp = 0, 0
        for tag, attrs, value in page.links:
            u = urlsplit(value)
            if u.scheme == "tel":
                phone += 1
                check(u.path == TEL, name, f"unexpected phone {value}")
            elif u.netloc == "wa.me":
                whatsapp += 1
                check(u.scheme == "https" and u.path == "/" + TEL[1:] and attrs.get("data-track") == "click_whatsapp",
                      name, f"invalid WhatsApp link {value}")
            elif u.netloc in ("", "gruaspl.es") and u.scheme in ("", "https"):
                target = route(urljoin(SITE + "/" + ("" if name == "404.html" else name), value))
                check(target in pages or (ROOT / posixpath.normpath(target)).is_file(), name, f"broken local URL {value}")
                if u.fragment and target in pages:
                    check(unquote(u.fragment) in pages[target].ids, name, f"missing anchor {value}")
        check(phone > 0 and whatsapp > 0, name, "missing contact options")
        for obj in page.schema:
            if obj.get("@type") == ["AutomotiveBusiness", "EmergencyService"]:
                check(obj["telephone"].replace(" ", "") == TEL and "geo" not in obj
                      and obj["address"]["addressLocality"] == "Cornellà de Llobregat"
                      and len(obj["sameAs"]) == 1, name, "inconsistent business info")
            elif obj.get("@type") == "FAQPage":
                for q in obj["mainEntity"]:
                    check(("summary", q["name"]) in page.faq_text and ("p", q["acceptedAnswer"]["text"]) in page.faq_text,
                          name, f"FAQ mismatch: {q['name']}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"OK: {len(pages)} HTML pages, {len(urls)} sitemap entries, links, contacts, hreflang and FAQs")

if __name__ == "__main__":
    main()

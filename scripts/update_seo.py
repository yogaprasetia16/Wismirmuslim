"""Buat data terstruktur daftar produk (JSON-LD ItemList) di index.html dari katalog.json, dan perbarui tanggal sitemap.

Google membaca katalog dari katalog.json lewat JavaScript, jadi daftar produk ini membantu Google memahami produk apa saja
yang ada. Sengaja TANPA harga. Produk yang disembunyikan tidak ikut. Aman dijalankan berulang.
Aturan slug sama dengan scripts/update_share.py dan index.html.
"""
import datetime, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update_share import slugs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START, END = "<!--seo-produk-->", "<!--/seo-produk-->"
SITE = "https://wismir.id"


def first_photo(it):
    for t in re.split(r"[\s|,]+", it.get("foto", "")):
        if t and re.search(r"\.(jpe?g|png|webp)$", t, re.I):
            return t if t.startswith("http") else f"{SITE}/foto/{t[5:] if t.startswith('foto/') else t}"
    return ""


def build(items):
    sl = slugs([i.get("nama", "") for i in items])
    out, n = [], 0
    for it, s in zip(items, sl):
        if str(it.get("sembunyi", "")).lower() == "ya":
            continue
        n += 1
        p = {"@type": "Product", "name": it["nama"], "brand": {"@type": "Brand", "name": "WISMIR"}}
        if it.get("kategori"):
            p["category"] = it["kategori"]
        if it.get("bahan"):
            p["material"] = it["bahan"]
        img = first_photo(it)
        if img:
            p["image"] = img
        if it.get("deskripsi"):
            p["description"] = re.sub(r"\s+", " ", it["deskripsi"]).strip()[:300]
        out.append({"@type": "ListItem", "position": n, "item": p})
    return {"@context": "https://schema.org", "@type": "ItemList", "name": "Katalog WISMIR", "itemListElement": out}


def main():
    items = json.load(open(os.path.join(ROOT, "katalog.json"), encoding="utf-8")).get("items", [])
    block = START + '<script type="application/ld+json">' + json.dumps(build(items), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>" + END
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    if START in s:
        s = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, s, flags=re.S)
    else:
        s = s.replace('<link rel="preconnect" href="https://docs.google.com"', block + '\n<link rel="preconnect" href="https://docs.google.com"', 1)
    open(p, "w", encoding="utf-8").write(s)
    sm = os.path.join(ROOT, "sitemap.xml")
    x = open(sm, encoding="utf-8").read()
    x = re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>" + datetime.date.today().isoformat() + "</lastmod>", x, count=1)
    open(sm, "w", encoding="utf-8").write(x)
    print("SEO: %d produk di data terstruktur." % len(build(items)["itemListElement"]))


if __name__ == "__main__":
    main()

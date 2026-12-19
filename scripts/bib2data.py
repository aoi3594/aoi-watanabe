"""publications.bib を data/publications.json に変換する。

英語版・日本語版のページはどちらもこの JSON を読むので、
論文リストの更新は publications.bib だけを直せば済みます。

使い方: python scripts/bib2data.py [入力.bib] [出力.json]
"""
import json
import re
import sys
from pathlib import Path

import bibtexparser
from bibtexparser import middlewares as m

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "publications.bib"
DST = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data" / "publications.json"

# 自分の名前（太字にする）
SELF_NAMES = {("watanabe", "aoi"), ("渡邉", "葵"), ("渡辺", "葵")}

CATEGORIES = ["journal", "preprint", "conference", "nonrefereed", "patent", "other"]
TYPE_DEFAULT = {
    "article": "journal",
    "inproceedings": "conference",
    "conference": "conference",
    "misc": "preprint",
    "unpublished": "preprint",
    "online": "preprint",
    "techreport": "preprint",
    "patent": "patent",
}
CJK = re.compile(r"[぀-ヿ㐀-鿿]")


def clean(text: str) -> str:
    text = re.sub(r"[{}]", "", text or "")
    return re.sub(r"\s+", " ", text).strip()


def format_author(raw: str) -> dict:
    raw = clean(raw)
    if "," in raw:
        last, first = [p.strip() for p in raw.split(",", 1)]
    else:
        parts = raw.rsplit(" ", 1)
        first, last = (parts[0], parts[1]) if len(parts) == 2 else ("", raw)
    if CJK.search(last + first):
        name = f"{last}{first}"
    else:
        name = f"{first} {last}".strip()
    is_self = (last.lower(), first.split(" ")[0].lower()) in SELF_NAMES
    return {"name": name, "self": is_self}


def category_of(entry) -> str:
    keywords = [k.strip().lower() for k in re.split(r"[,;]", entry.get("keywords", "")) if k.strip()]
    for k in keywords:
        if k in CATEGORIES:
            return k
    return TYPE_DEFAULT.get(entry["ENTRYTYPE"], "other")


def venue_of(entry, en=False) -> str:
    sfx = "en" if en else ""
    if entry["ENTRYTYPE"] == "patent":
        return clean(entry.get("number" + sfx, ""))
    parts = []
    main = (entry.get("journal" + sfx) or entry.get("booktitle" + sfx)
            or entry.get("howpublished" + sfx) or entry.get("publisher" + sfx))
    if en and not main:
        return ""
    if main:
        parts.append(clean(main))
    for field in ("volume", "pages"):
        if entry.get(field):
            parts.append(clean(entry[field]))
    return ", ".join(parts)


def main() -> None:
    library = bibtexparser.parse_string(
        SRC.read_text(encoding="utf-8"),
        append_middleware=[m.LatexDecodingMiddleware()],
    )
    if library.failed_blocks:
        for block in library.failed_blocks:
            print(f"読み込めなかった部分があります: {block.raw[:80]!r}", file=sys.stderr)
        sys.exit(1)

    items = []
    for order, e in enumerate(library.entries):
        fields = {k.lower(): v.value for k, v in e.fields_dict.items()}
        fields["ENTRYTYPE"] = e.entry_type.lower()
        doi = clean(fields.get("doi", ""))
        url = clean(fields.get("url", "")) or (f"https://doi.org/{doi}" if doi else "")
        authors = [format_author(a) for a in re.split(r"\s+and\s+", fields.get("author", "")) if a.strip()]
        authors_en = [format_author(a) for a in re.split(r"\s+and\s+", fields.get("authoren", "")) if a.strip()]
        year = clean(fields.get("year", ""))
        items.append({
            "key": e.key,
            "category": category_of(fields),
            "year": int(year) if year.isdigit() else 0,
            "authors": authors,
            "title": clean(fields.get("title", "")),
            "venue": venue_of(fields),
            "venue_en": venue_of(fields, en=True),
            "authors_en": authors_en,
            "title_en": clean(fields.get("titleen", "")),
            "location_en": clean(fields.get("addressen", "")),
            "note_en": clean(fields.get("noteen", "")),
            "location": clean(fields.get("address", "")),
            "note": clean(fields.get("note", "")),
            "date": clean(fields.get("date", "")),
            "url": url,
            "order": order,
        })

    # 新しい年が上、同じ年はファイルに書いた順
    items.sort(key=lambda x: (-x["year"], x["order"]))
    grouped = [
        {"category": c, "items": [i for i in items if i["category"] == c]}
        for c in CATEGORIES
    ]
    grouped = [g for g in grouped if g["items"]]

    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_text(json.dumps(grouped, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(items)}件を {DST.relative_to(ROOT)} に書き出しました")


if __name__ == "__main__":
    main()

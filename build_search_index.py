"""Builds the all-countries station search index for TUNO from the finished radio and TV catalogs.

    python build_search_index.py

Output (served by GitHub Pages):
    search/index.json   [[id, name, country, "r" or "t", logoUrl], ...]   compact, no spaces

Stations are ordered by country code, then radio before TV, each in the catalog order of its file.
Names are cut to 60 characters and the logo is "" when the station has none. The catalog files are only read.
"""
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'search', 'index.json')
KINDS = (('radio', 'r'), ('tv', 't'))
MAX_NAME = 60


def read_stations(kind, code):
    path = os.path.join(ROOT, kind, f'{code}.json')
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as f:
        return json.load(f).get('stations', [])


def countries():
    codes = set()
    for kind, _ in KINDS:
        folder = os.path.join(ROOT, kind)
        codes.update(n[:-5] for n in os.listdir(folder) if n.endswith('.json') and n != 'index.json')
    return sorted(codes)


def entries(code):
    for kind, tag in KINDS:
        for s in read_stations(kind, code):
            yield [s['id'], s['name'].strip()[:MAX_NAME], s.get('country') or code, tag, s.get('logoUrl') or '']


def build():
    return [e for code in countries() for e in entries(code)]


def main():
    rows = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rows, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(rows)} stations, {os.path.getsize(OUT)} bytes -> {OUT}')


if __name__ == '__main__':
    main()

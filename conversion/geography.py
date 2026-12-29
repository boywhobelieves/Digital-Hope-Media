"""Global geography is country-only. Page discovery is independent of menu visibility."""
import json
import re
from html import escape


def locations(root):
    rows = json.loads((root / 'conversion/locations.json').read_text())
    by_url = {row['url']: row for row in rows}
    if len(rows) != len(by_url):
        raise ValueError('Duplicate location URL')
    for row in rows:
        url = row['url']
        if not re.fullmatch(r'/locations/(?:[a-z0-9-]+/)+', url):
            raise ValueError(url)
        if row['parent'] and f"/locations/{row['parent']}/" not in by_url:
            raise ValueError(f'Unknown parent for {url}')
        if any(link not in by_url for link in row['related']):
            raise ValueError(f'Unknown related location for {url}')
        if row['published'] and not (root / url.lstrip('/') / 'index.html').is_file():
            raise ValueError(f'Missing location page at {url}')
    sections = [r['section'] for r in rows if not r['parent']]
    if len(sections)!=len(set(sections)) or not all(re.fullmatch('[a-z-]+', k) for k in sections):
        raise ValueError('Invalid or duplicate country fragment')
    return rows


def destination(row):
    # A built draft can participate in local navigation without entering the sitemap.
    return row['url'] if row['published'] or row.get('preview') else '/locations/#'+row['section']


def flag(row):
    code = row['code'].lower()
    return 'gb' if code == 'uk' else code


def navigation(home, rows):
    def entry(row, header):
        name = escape(row['name'])
        if header:
            name = f'<img class="country-flag" src="assets/flags/{flag(row)}.svg" alt="" width="32" height="24">{name}'
        return f'<a class="country" href="{destination(row)[1:]}">{name}</a>'

    start, end = '<!-- countries -->', '<!-- /countries -->'
    regions = home.split(start)
    if len(regions) != 3:
        raise ValueError('Expected header and footer country lists')
    countries = [row for row in rows if row['navigation'] and not row['parent']]
    result = regions[0]
    for i, region in enumerate(regions[1:]):
        items = '\n'.join(entry(row, i == 0) for row in countries)
        result += start + '\n' + items + '\n' + end + region.split(end, 1)[1]
    return result

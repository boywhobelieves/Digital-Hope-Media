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
    return rows


def navigation(home, rows):
    def entry(row, header):
        name = escape(row['name'])
        if header:
            code = row['code'].lower()
            flag = 'gb' if code == 'uk' else code
            name = f'<img class="country-flag" src="assets/flags/{escape(flag)}.svg" alt="" width="32" height="24">{name}'
        if row['published']:
            return f'<a class="country" href="{row["url"][1:]}">{name}</a>'
        return f'<span class="country">{name}</span>'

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

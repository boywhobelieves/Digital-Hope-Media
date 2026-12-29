"""Build the magazine from one ordered collection using the site's Pandoc dependency."""
from datetime import date
from html import escape
import json
import re
import subprocess
from urllib.parse import quote

SIZE = 9
TITLE = 'Digital Marketing Insights & Practical Guides | Digital Hope Media'
DESCRIPTION = 'Explore practical ideas for SEO, paid ads and website conversions. Try a search test, compare lead quality or spot the missing detail on a landing page.'
STEPS = [
    ('Two pages competing for the same search?', 'SEO Services', 'seo'),
    ('Trying to understand your cost per customer?', 'Paid Advertising', 'paid-advertising'),
    ('Wondering why people leave before booking?', 'Conversion Rate Optimisation', 'conversion-rate-optimisation'),
]


def note(root, entry):
    key = entry['id']
    art = entry['artwork']
    if not re.fullmatch(r'[a-z][a-z0-9-]*', key) or key in ('library','navigation','main','top'):
        raise ValueError(key)
    if not re.fullmatch(r'[\w-]+\.webp', art) or not (root/'insights/art'/art).is_file():
        raise ValueError(art)
    category, title, summary = (escape(entry[k]) for k in ('category','title','summary'))
    tags = escape(' '.join(entry['tags']))
    credit = escape(entry.get('author', ''))
    for field, label in [('publishedOn','Published'),('modifiedOn','Updated')]:
        if entry.get(field):
            iso = date.fromisoformat(entry[field]).isoformat()
            credit += f' <time datetime="{iso}">{label} {iso}</time>'
    url = entry.get('url')
    if url:
        if not re.fullmatch(r'/[a-z0-9/-]+/', url) or not (root/url.strip('/')/'index.html').is_file():
            raise ValueError(f'Unverified article destination {url}')
        action = f'<a class="read" href="..{url}">Read the article <span aria-hidden="true">↗</span></a>'
    else:
        if not entry['body'].strip():
            raise ValueError(f'Missing body for {key}')
        html = subprocess.run(['pandoc','-f','gfm-raw_html','-t','html5','--wrap=none'],
                              input=entry['body'], capture_output=True, text=True, check=True).stdout
        html = re.sub(r'(<tr[^>]*>\s*)<td([^>]*)>(.*?)</td>',r'\1<th scope="row"\2>\3</th>',html)
        action = f'''<details><summary class="read"><span>Read the note</span><span>Close the note</span><i aria-hidden="true"></i></summary>
          <div class="prose">{html}</div></details>'''
    feature = " cover-note" if entry.get('featured') else ''
    return f'''<article class="note{feature}" id="{key}" data-tags="{tags}" tabindex="-1">
      <div class="abstract"><div class="topic">{category}</div><h3>{title}</h3><p><em>{summary}</em></p>{credit}</div>
      {action}<div class="still"><img src="../insights/art/{art}" alt="" {'loading="lazy"' if not feature else 'fetchpriority="high"'}></div>
    </article>'''


def build_insights(root, cfg, render, call, arrow):
    collection = json.loads((root/'insights/collection.json').read_text())
    entries = [e for e in collection['entries'] if e['status']=='published']
    if len({e['id'] for e in entries}) != len(entries) or sum(bool(e.get('featured')) for e in entries)>1:
        raise ValueError('Use distinct Insights IDs and at most one feature')
    entries.sort(key=lambda e: not e.get('featured'))
    cards = [note(root,e) for e in entries]
    topics = ['All topics', *dict.fromkeys(e['category'] for e in entries)]
    filters = ''.join(f'<button type="button" aria-pressed="{str(i==0).lower()}">{escape(t)}</button>' for i,t in enumerate(topics))
    steps = ''
    for question,label,path in STEPS:
        if not (root/'services'/path/'index.html').is_file():
            raise ValueError(path)
        steps += f'<div><strong>{question}</strong><a href="../services/{path}/">Explore {label} {arrow}</a></div>'
    wa = cfg['whatsapp']+'?text='+quote('Hi Digital Hope Media! I have a marketing question.')
    site = cfg['site']
    count = max(1,(len(cards)+SIZE-1)//SIZE)
    paths = ['insights']+[f'insights/page/{n}' for n in range(2,count+1)]
    for i,slug in enumerate(paths):
        (root/slug).mkdir(parents=True, exist_ok=True)
        url = site+slug+'/'
        title = TITLE if not i else f'Insights – Page {i+1} | Digital Hope Media'
        crumbs = [('Home',site),('Insights',site+'insights/')]
        current = 'Insights'
        if i:
            crumbs.append((f'Page {i+1}',url))
            current = f'<a href="../insights/">Insights</a> / Page {i+1}'
        graph = {'@context':'https://schema.org','@type':'CollectionPage','url':url,'name':title,
                 'description':DESCRIPTION,'publisher':{'@type':'Organization','name':cfg['name'],'url':site},
                 'breadcrumb':{'@type':'BreadcrumbList','itemListElement':[
                     {'@type':'ListItem','position':j,'name':name,'item':href}
                     for j,(name,href) in enumerate(crumbs,1)]}}
        pagination = ''
        start = i*SIZE
        listing = ''.join(cards[start:start+SIZE])
        if count>1:
            links = ''.join(f'<a href="../{path}/">{n+1}</a>' if n!=i else f'<span aria-current="page">{n+1}</span>' for n,path in enumerate(paths))
            pagination = f'<nav class="pages" aria-label="Article pages">{links}</nav>'
            listing += '<template>'+''.join(cards[:start]+cards[start+SIZE:])+'</template>'
        body = f'''<div class="journal">
          <div class="mast" data-hero><nav aria-label="Breadcrumb"><a href="../">Home</a> / {current}</nav>
          <div class="spread"><div><div class="imprint">DIGITAL HOPE MEDIA INSIGHTS</div>
          <h1>A little food<br> for <span>thought.</span></h1></div>
          <div><p>Why did the cheaper ad bring in fewer customers? Which search deserves a page of its own? And what’s stopping people from booking?</p>
          <strong>Pick a question. Leave with something you can try.</strong></div></div></div>
          <section id="library"><div class="tools"><h2>What are you working on?</h2>
          <div class="lookup" hidden><label for="find">Search insights</label>
          <input type="search" id="find" placeholder="Try search intent, leads or bookings" autocomplete="off"><button type="button" hidden>Clear</button></div></div>
          <div class="topics" role="group" aria-label="Filter by topic" hidden>{filters}</div>
          <div class="response" hidden><span role="status" aria-live="polite" aria-atomic="true"></span><button type="button" hidden>Clear filters</button></div>
          <p class="empty" hidden>We haven’t covered that one yet. Try a shorter search or browse all topics.</p>
          <div class="notes">{listing}</div>{pagination}</section>
          <section class="next"><h2>Pick your next step</h2><div>{steps}</div></section>
          <section class="journal-invite"><div><h2>What’s keeping you curious?</h2>
          <p>Bring us the question that keeps coming up in your marketing meetings.</p></div>
          <div class="buttons">{call()}<a class="button button-cream" href="{wa}">Chat With Us {arrow}</a></div></section>
          </div>'''
        prefix = '../'*len(slug.split('/'))
        base = prefix+'insights/'
        head = f'<link rel="stylesheet" href="{prefix}services/service.css"><link rel="stylesheet" href="{base}journal.css"><script type="application/ld+json">{json.dumps(graph)}</script>'
        render(slug,title,DESCRIPTION,body,1,service=dict(key='insights',head=head,cover=base+'art/breakfast.webp',
               scripts=f'<script src="{base}library.js"></script>'))

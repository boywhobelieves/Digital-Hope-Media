"""Run python legal/build.py with Pandoc installed. Dates are set manually on approval."""
import json
from pathlib import Path
from html import escape
import re
import subprocess, sys
from datetime import date

source = Path(__file__).resolve().parent
root = source.parent
sys.path.insert(0, str(root/'conversion'))
from geography import locations
home = (root/'index.html').read_text()
script = (root/'script.js').read_text()
pages = {
 'privacy-policy': ('YOUR PRIVACY', "Your information is personal. Here's how we look after it.", "Learn how Digital Hope Media collects, uses and protects personal information when you visit our website or use our services."),
 'terms-and-conditions': ('THE IMPORTANT DETAILS', 'A little clarity makes for a better working relationship.', "Read the terms governing the use of Digital Hope Media's website, free audits and digital marketing services."),
 'cookie-policy': ('YOUR CHOICES', 'A little about the cookies that help our website work.', 'Understand how Digital Hope Media uses cookies and similar technologies and how to manage your privacy preferences.'),
 'cancellation-refund-policy': ('CLEAR EXPECTATIONS', "Plans change. Here's how we handle the next steps.", 'Learn how Digital Hope Media handles service cancellations, refund requests, advertising costs and project handovers.'),
 'disclaimer': ('GOOD TO KNOW', 'A few important things to know before we get started.', 'Read important information about marketing results, website content, third-party platforms and client testimonials.')
}
# Route to approved ISO publication or substantive revision date.
dates = {
    'cancellation-refund-policy': '2026-12-20',
    'cookie-policy': '2026-12-20',
    'disclaimer': '2026-12-20',
    'privacy-policy': '2026-12-20',
    'terms-and-conditions': '2026-12-20',
}
base = 'https://digitalhopemedia.in/'
titles = {key: escape((source/(key+'.md')).read_text().splitlines()[0][2:]) for key in pages}
def shared(start, end):
    part = home[home.index(start):home.index(end,home.index(start))]
    part = part.replace('href="services/"','href="../services/"').replace('href="services/#cro"','href="../services/#cro"')
    part = part.replace('href="services/seo/"','href="../services/seo/"').replace('href="services/seo/technical-seo/"','href="../services/seo/technical-seo/"').replace('href="services/seo/local-seo/"','href="../services/seo/local-seo/"').replace('href="services/seo/ecommerce-seo/"','href="../services/seo/ecommerce-seo/"').replace('href="services/seo/international-seo/"','href="../services/seo/international-seo/"').replace('href="services/ai-seo/"','href="../services/ai-seo/"')
    part = part.replace('href="contact-us/#contact-form"','href="../contact-us/#contact-form"')
    part = part.replace('src="assets/', 'src="../assets/')
    part = re.sub(r'(<a [^>]*href=")#(?!main")', r'\1../index.html#', part)
    part = part.replace('href="services/conversion-rate-optimisation/', 'href="../services/conversion-rate-optimisation/').replace('href="services/branding-creative/', 'href="../services/branding-creative/').replace('href="services/website-design/', 'href="../services/website-design/').replace('href="services/email-marketing/', 'href="../services/email-marketing/').replace('href="services/content-marketing/', 'href="../services/content-marketing/')
    part = part.replace('href="services/social-media/', 'href="../services/social-media/')
    part = part.replace('href="services/paid-advertising/', 'href="../services/paid-advertising/')
    part = part.replace('href="locations/', 'href="../locations/')
    return re.sub(r'href="([a-z-]+)/"',r'href="../\1/"',part)

header = shared('<svg class="svg-defs"', '<main')
footer = shared('<footer>', '<dialog')
nav = script.split('// Local previews')[0]
sitemap = [base,base+"locations/",base+'services/',base+'services/conversion-rate-optimisation/',base+'services/seo/',base+'services/seo/technical-seo/',base+'services/seo/local-seo/',base+'services/seo/ecommerce-seo/',base+'services/seo/international-seo/',base+'services/ai-seo/',base+'services/social-media/',base+'services/content-marketing/',base+'services/email-marketing/',base+'services/website-design/',base+'services/branding-creative/',base+'services/paid-advertising/',base+'services/paid-advertising/google-ads/',base+'services/paid-advertising/meta-ads/',base+'about-us/',base+'contact-us/',base+'free-marketing-audit/']
for slug,(label,lead,description) in pages.items():
    canonical = base+slug+'/'
    title = titles[slug]
    document = subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',source/(slug+'.md')],text=True)
    content = document.split('</h1>',1)[1].strip().replace('href="/','href="../')
    content = content.replace('<table>','<div class="table-scroll" role="region" aria-label="Information collected by activity" tabindex="0"><table>').replace('</table>','</table></div>').replace('<th>','<th scope="col">')
    content = re.sub(r"<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>", r'<td>\1</td><td data-label="Information">\2</td><td data-label="Purpose">\3</td>',content)
    headings = re.findall(r'<h2 id="([^"]+)">(.+?)</h2>',content)
    toc = ''.join(f'<a href="#{key}">{name}</a>' for key,name in headings)
    related = ''.join(f'<a href="../{key}/">{name} <span aria-hidden="true">→</span></a>' for key,name in titles.items() if key!=slug)
    updated = 'Pending approval'
    robots = '<meta name="robots" content="noindex">'
    if slug in dates:
        updated = date.fromisoformat(dates[slug]).strftime('%d %B %Y')
        robots = ''
        sitemap.append(canonical)
    settings = '<button class="button button-ocean" data-settings aria-haspopup="dialog">Cookie Settings</button>' if slug=='cookie-policy' else ''
    page = f'''<!doctype html>
<html lang="en-IN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{robots}
<title>{title} | Digital Hope Media</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="../assets/digital-hope-media.svg?v=2">
<link rel="stylesheet" href="../fonts.css">
<link rel="stylesheet" href="../style.css">
<link rel="stylesheet" href="../concept03.css?v=classic1">
<link rel="stylesheet" href="../homepage.css?v=sunlit5">
<link rel="stylesheet" href="../privacy.css">
<link rel="stylesheet" href="../legal/page.css">
<link rel="stylesheet" href="../conversion/site.css"></head><body class="policy" data-page="legal">
{header}
<main id="main">
<div class="policy-hero"><div class="reader">
<nav aria-label="Breadcrumb"><a href="../">Home</a> <span aria-hidden="true">/</span> <span aria-current="page">{title}</span></nav>
<div class="hero-text"><p class="eyebrow">{label}</p><h1>{title}</h1>
<p>{lead}</p><small>Last updated: {updated}</small></div>
<img src="../assets/legal/{slug}.svg" width="280" height="220" alt="">
</div></div>
<div class="reader columns">
<details class="toc" open><summary>On this page</summary><nav aria-label="On this page">{toc}</nav></details>
<article class="clauses">
{content}
{settings}
<section class="policy-contact"><h2>Contact Digital Hope Media</h2>
<p>Rohtak, Haryana, India</p>
<a href="mailto:digitalhopemedia@gmail.com">digitalhopemedia@gmail.com</a>
<a href="tel:+918168418249">+91 81684 18249</a>
<a href="mailto:digitalhopemedia@gmail.com?subject=Privacy%20request">Privacy requests</a>
</section>
<nav class="related" aria-label="Related policies"><h2>Related policies</h2>{related}</nav>
</article></div></main>
{footer}
<script>{nav}</script>
<script src="../privacy.js"></script>
<script src="../legal/page.js"></script>
<script src="../conversion/config.js"></script><script src="../conversion/site.js"></script></body></html>
'''
    (root/slug).mkdir(exist_ok=True)
    (root/slug/'index.html').write_text(page)
if json.loads((root/'insights/collection.json').read_text())['published']:
    sitemap.append(base+'insights/')
sitemap.extend(base.rstrip('/') + row['url'] for row in locations(root)
               if row['published'] and row['indexable'] and row['sitemap'])
(root/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{url}</loc></url>\n' for url in sitemap)+'</urlset>\n')

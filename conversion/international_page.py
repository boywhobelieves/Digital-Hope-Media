"""Build the English international SEO page, including all three example markets."""
from html import escape
import re
from service_page import accordion, heading, read_sections, service_head


def build_international(root, cfg, render, form, call, arrow):
    slug = 'services/seo/international-seo'
    eyebrow, blocks = read_sections((root / slug / 'copy.md').read_text())
    info = dict(key='international-seo', label='International SEO', parent=True, parent_label='SEO',
                serviceType='International search engine optimisation', cover='art/case.webp',
                title='International SEO Services in India | Digital Hope Media',
                description='Planning to sell abroad? Choose your first market, adapt your pages to local searches and fix regional SEO issues with Digital Hope Media.')
    parts = []

    def section(anchor, style, content, layout='split-view', attrs=''):
        parts.append(f'<section class="band block {style}" id="{anchor}" {attrs}><div class="wrap {layout}">{content}</div></section>')

    def prose(lines):
        return ''.join(f'<p>{escape(line)}</p>' for line in lines)

    def link(line, style='button button-ocean', suffix=arrow):
        label, path = re.fullmatch(r'\[(.+)\]\((.+)\)',line).groups()
        target = ' rel="noopener noreferrer" target="_blank"' if path.startswith('https:') else ''
        if path.startswith('/'):
            path = '..' + path
        return f'<a class="{style}" href="{escape(path)}"{target}>{escape(label)}{suffix}</a>'

    def scene(tag=''):
        return f'''<div class="baggage" aria-hidden="true">
          <img class="belt" src="art/belt.webp" width="1440" height="1200" alt="">
          <div class="suitcase"><img src="art/case.webp" width="1440" height="1200" alt="" fetchpriority="high">
          <b>{tag}</b></div></div>'''

    title, body, _ = blocks[0]
    review, demo = body[-1].splitlines()
    section('travel-hero','departures',f'''
      <div><nav aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#services">Services</a> / <a href="../services/seo/">SEO</a> / <span aria-current="page">International SEO</span></nav>
      {heading(title,'closer to home',eyebrow,1)}{prose(body[:2])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link',' ↓')}</div></div>
      <div class="concourse"><img src="../assets/cloud.webp" width="200" height="100" alt="">{scene()}
      <img src="../assets/cloud.webp" width="200" height="100" alt=""></div>''',attrs='data-hero')

    title, body, stories = blocks[1]
    conclusion = stories[-1].pop()
    controls, panels = [], []
    for code,(name,phrase,question,answer) in zip(('UK','US','FR'),stories,strict=True):
        query,*gloss = phrase.splitlines()
        lang = ' lang="fr"' if code=='FR' else ''
        translation = f'<em>{gloss[0].strip("*")}</em>' if gloss else ''
        controls.append(f'<button type="button" aria-pressed="{str(code=="UK").lower()}" aria-controls="story-{code}" data-code="{code}">{name}</button>')
        panels.append(f'''<article id="story-{code}"><h3>{name}</h3>
          <p class="search-phrase"{lang}>{query.strip("*")}</p>{translation}
          <p><strong>{question}</strong></p><p>{answer}</p></article>''')
    section('luggage-lab','cream demonstration',f'''
      <div class="travel-intro">{heading(title,'Three ways')}{prose(body[:1])}</div>
      <div class="check-in"><p>{body[1].strip('*')}</p>
      <div role="group" aria-label="Choose a destination" hidden>{"".join(controls)}</div></div>
      <div role="status" class="market-status"></div>
      <div class="split-view">{scene()}<div class="stories">{"".join(panels)}</div></div>
      <p class="takeaway">{conclusion}</p>''','')

    title, body, rows = blocks[2]
    options = ''.join(f'<article><h3>{name}</h3>{prose(lines)}</article>' for name,*lines in rows)
    section('market-definition','',f'<div>{heading(title,"international SEO")}{prose(body)}</div><div class="routes">{options}</div>')
    title, body, _ = blocks[3]
    questions = ''.join(f'<li>{escape(q.removeprefix("- "))}</li>' for q in body[2].splitlines())
    section('market-choice','soft',f'<div>{heading(title,"go next?")}{prose(body[:2])}</div><div><ul>{questions}</ul>{prose(body[3:])}</div>')

    title, _, rows = blocks[4]
    entries = []
    for name,*lines in rows:
        extra = link(lines.pop(),'text-link') if lines[-1].startswith('[') else ''
        entries.append(f'<article><h3>{name}</h3>{prose(lines)}{extra}</article>')
    section('market-services','',f'<div>{heading(title,"international SEO")}</div><div class="editorial">{"".join(entries)}</div>')

    title, body, _ = blocks[5]
    report = ''.join(f'<div><dt>{name.strip("*")}</dt><dd>{text}</dd></div>' for name,text in zip(body[1::2],body[2::2],strict=True))
    section('market-detour','',f'<div>{heading(title,"a booking")}<p><em>{body[0].strip("*")}</em></p></div><dl>{report}</dl>')
    title, body, _ = blocks[6]
    steps = []
    for line in body[0].splitlines():
        name, detail = re.fullmatch(r'\d+\. \*\*(.+?)\*\* (.+)',line).groups()
        steps.append(f'<li><strong>{name}</strong> {detail}</li>')
    section('market-pilot','cream',f'{heading(title,"one market")}<ol>{"".join(steps)}</ol>','')
    title, body, _ = blocks[7]
    section('market-pricing','',f'''{heading(title,'cost?')}<div>{prose(body)}
      <a class="button button-ocean service-choice" href="../contact-us/?service=international-seo#contact-form">Request an International SEO Proposal{arrow}</a></div>''')
    title, body, _ = blocks[8]
    fields = r'''<label>Target market<input name="target_market" required maxlength="120" pattern=".*\S.*" placeholder="Country or region"></label>
        <label>Priority page (optional)<input name="priority_page" maxlength="500" placeholder="Page name or link"></label>'''
    audit = re.sub('<details>.*?</details>',lambda _: fields,form('audit'),flags=re.S).replace('Get My Free Audit','Get My Free Review')
    section('market-review','service-review',f'''<div>{heading(title,'free')}{prose(body[:2])}{link(body[-1])}</div>
        <div class="paper">{audit}</div>''')
    title, _, faqs = blocks[9]
    section('market-faq','answers',f'''<div>{heading(title,'answered')}</div>
        {accordion([(q,prose(a)) for q,*a in faqs],'faq-list')}''')
    title, body, _ = blocks[10]
    section('market-final','soft',f'''{heading(title,'next customer')}<div>{prose(body[:1])}
        <div class="buttons">{call('Book a Free 30-Minute Call')}{link(body[-1].splitlines()[1])}</div></div>''')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="travel.css">').replace('href="../','href="../../')
    info['scripts'] = '<script src="travel.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

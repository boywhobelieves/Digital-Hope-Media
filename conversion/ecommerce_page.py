"""Static service page. The sample shop is illustrative and never accepts orders."""
from html import escape
import re
from service_page import accordion, heading as service_heading, read_sections, service_head


def build_ecommerce(root, cfg, render, form, call, arrow):
    slug = 'services/seo/ecommerce-seo'
    eyebrow, blocks = read_sections((root / slug / 'copy.md').read_text())
    info = dict(key='ecommerce-seo', label='E-commerce SEO', parent=True, parent_label='SEO',
                serviceType='E-commerce search engine optimisation', cover='art/boutique.webp',
                title='E-commerce SEO Services in India | Digital Hope Media',
                description='Help shoppers find the right collection, compare products and choose a variant. Get an e-commerce SEO audit for your Shopify or WooCommerce store.')
    parts = []

    def section(anchor, style, content, layout='', attrs=''):
        parts.append(f'<section class="band block {style}" id="{anchor}" {attrs}><div class="wrap {layout}">{content}</div></section>')

    def heading(*args):
        return re.sub(r'([Ee]-commerce)',r'<span class="term">\1</span>',service_heading(*args))

    def prose(lines):
        return ''.join('<p>'+re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',escape(line))+'</p>' for line in lines)

    def image(name, alt='', priority='loading="lazy"'):
        return f'<img width="1320" height="1188" src="art/{name}.webp" alt="{escape(alt)}" {priority}>'

    def whatsapp(line):
        label, target = re.fullmatch(r'\[(.+)\]\((.+)\)',line).groups()
        return f'<a class="button button-ocean" href="{escape(target)}" rel="noopener noreferrer" target="_blank">{label}{arrow}</a>'

    title, body, _ = blocks[0]
    shop = image('boutique','A golden loop-handled mug among handmade ceramics on three blue shelves.','fetchpriority="high"')
    section('store-hero','boutique',f'''
      <div><nav aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#services">Services</a> / <a href="../services/seo/">SEO</a> / <span aria-current="page">E-commerce SEO</span></nav>
      {heading(title,'the right shelf',eyebrow,1)}{prose(body[:2])}
      <div class="buttons"><a class="button button-gold" href="#store-review">Get a Free Store Review{arrow}</a>
      <a class="text-link" href="#shop-the-story">Step inside our sample shop ↓</a></div></div>
      <div class="shop-sky"><img src="../assets/cloud.webp" class="puff" alt="" width="200" height="100">
      <div class="window">{shop}</div><img src="../assets/cloud.webp" class="puff" alt="" width="200" height="100"></div>''','split-view','data-hero')

    title, body, scenes = blocks[1]
    controls, panels = [], []
    for i,(name,query,*lines) in enumerate(scenes):
        controls.append(f'<button type="button" aria-pressed="{str(i==0).lower()}" aria-controls="chapter-{i}">{name.split(". ")[1]}</button>')
        panels.append(f'<article id="chapter-{i}"><h3>{name}</h3><p class="shop-query">{query.strip("*")}</p>{prose(lines)}</article>')
    section('shop-the-story','cream demonstration',f'''
      <div class="shop-intro">{heading(title,'checkout')}{prose(body)}</div>
      <div class="story-layout" data-stage="0">
        <div class="shop-stage">
          <div class="scene window">{shop}</div>
          <div class="scene comparison" hidden>{image('pair','A smaller blue cup and the gold mug with its wavy cream glaze.')}
            <span>200 ml</span><span>400 ml</span></div>
          <div class="scene packing" hidden>{image('parcel','The selected mug nestled in tissue in an open parcel.')}
            <div><strong>Sunflower yellow · 400 ml</strong>In stock · Dispatches in 1–2 days</div></div>
        </div>
        <div class="shop-story">
          <div class="shop-controls" role="group" aria-label="Shopping journey" hidden>{"".join(controls)}</div>
          <div role="status" class="chapter-status"></div><div class="chapters">{"".join(panels)}</div>
        </div>
      </div>''')
    title, body, _ = blocks[2]
    section('store-definition','shop-dark',f'''{heading(title,'SEO?')}<div>{prose(body)}</div>''','split-view')

    title, _, areas = blocks[3]
    columns = []
    for i,(name,*lines) in enumerate(areas,1):
        extra = ''
        if lines[-1].startswith('['):
            label, path = re.fullmatch(r'\[(.+)\]\((.+)\)',lines.pop()).groups()
            extra = f'<a class="text-link" href="..{path}">{label}{arrow}</a>'
        columns.append(f'<article><span aria-hidden="true">0{i}</span><h3>{name}</h3>{prose(lines)}{extra}</article>')
    section('store-scope','',f'''<div class="shop-intro">{heading(title,'e-commerce SEO')}</div>
        <div class="editorial"><div>{"".join(columns[:4])}</div><div>{"".join(columns[4:])}</div></div>''')
    title, body, _ = blocks[4]
    section('store-tag','shop-dark',f'''
        <div>{heading(title,'product name')}<p><em>{body[0].strip('*')}</em></p>
        {image('sunday','The Sunday Mug in sunflower yellow.')}</div>
        <div class="swing-tag">{prose(body[1:])}</div>''','split-view')
    title, _, rows = blocks[5]
    decisions = ''.join(f'<li><h3>{name}</h3>{prose(lines)}</li>' for name,*lines in rows)
    section('store-catalogue','cream',f'''<div>{heading(title,'catalogue')}</div><ul>{decisions}</ul>''','split-view')
    title, _, platforms = blocks[6]
    notes = ''.join(f'<article><h3>{name}</h3>{prose(lines)}</article>' for name,*lines in platforms)
    section('store-platforms','soft',f'''{heading(title,'WooCommerce')}<div class="split-view">{notes}</div>''')
    title, body, _ = blocks[7]
    steps = ''.join('<li>'+prose([line])+'</li>' for line in body)
    section('store-process','',f'''<div>{heading(title,'start')}<img src="../services/seo/technical-seo/art/inspect.webp" width="440" height="440" alt="" loading="lazy"></div><ol>{steps}</ol>''','split-view')
    title, body, _ = blocks[8]
    section('store-pricing','cream',f'''{heading(title,'cost?')}<div>{prose(body)}
        <a class="button button-ocean service-choice" href="../contact-us/?service=ecommerce-seo#contact-form">Request an E-commerce SEO Proposal{arrow}</a></div>''','split-view')
    title, body, _ = blocks[9]
    audit = re.sub('<details>.*?</details>', '<label>Priority collection (optional)<input name="notes" maxlength="500" placeholder="Collection name or link"></label>',form('audit'),flags=re.S)
    audit = audit.replace('Website URL','Store URL').replace("Show us what you&#x27;re working on","https://").replace('Get My Free Audit','Get My Free Store Review')
    section('store-review','service-review',f'''<div>{heading(title,'store review')}{prose(body[:2])}{whatsapp(body[-1])}</div>
        <div class="paper">{audit}</div>''','split-view')
    title, _, faqs = blocks[10]
    section('store-faq','answers',f'''<div>{heading(title,'answered')}</div>
        {accordion([(q,prose(a)) for q,*a in faqs],'faq-list')}''','split-view')
    title, body, _ = blocks[11]
    section('store-final','closing-shop',f'''<div>{heading(title,'bigger audience?')}{prose(body[:1])}
        <div class="buttons">{call('Book a Free 30-Minute Call')}{whatsapp(body[-1].splitlines()[1])}</div></div>
        {image('parcel')}''','split-view')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="shop.css">').replace('href="../','href="../../')
    info['scripts'] = '<script src="shop.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

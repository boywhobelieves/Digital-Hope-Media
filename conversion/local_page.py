"""Build the public-safe Local SEO page. Review-only material stays outside the site."""
import re
from html import escape
from service_page import accordion, heading, read_sections, service_head


def build_local(root, cfg, render, form, call, arrow):
    slug = 'services/seo/local-seo'
    eyebrow, blocks = read_sections((root / slug / 'copy.md').read_text())
    info = dict(key='local-seo', label='Local SEO', parent=True, parent_label='SEO',
                serviceType='Local search engine optimisation', cover='art/street.webp',
                title='Local SEO Services in India | Digital Hope Media',
                description='Help nearby customers find your business, check your services and get in touch. Explore Google Business Profile management, local SEO audits and location pages.')
    parts = []

    def section(anchor, style, content, layout='split-view', attrs=''):
        parts.append(f'<section class="band block {style}" id="{anchor}" {attrs}><div class="wrap {layout}">{content}</div></section>')

    def paragraphs(lines):
        return ''.join(f'<p>{escape(line)}</p>' for line in lines)

    def art(name):
        return f'<img class="dhm-search-art" loading="lazy" width="440" height="440" alt="" src="../services/seo/technical-seo/art/{name}.webp">'

    def whatsapp(line):
        label, url = re.fullmatch(r'\[(.+)\]\((.+)\)', line).groups()
        return f'<a class="button button-ocean" href="{escape(url)}" rel="noopener noreferrer" target="_blank">{label}{arrow}</a>'

    def choices(names):
        return '<div class="local-choices" hidden>'+''.join(
            f'<button type="button" aria-pressed="{str(i==0).lower()}">{name}</button>' for i,name in enumerate(names)
        )+'</div><span role="status" class="local-status"></span>'

    def street(hero=False):
        alt = 'A miniature street with a bicycle repair shop, striped flower shop and mobile dog grooming van.'
        loading = 'fetchpriority="high"' if hero else 'loading="lazy"'
        return f'''<div class="district"><div class="local-map">
        <img width="1440" height="1104" src="art/street.webp" alt="{alt}" {loading}>
        <svg viewBox="0 0 720 552" aria-hidden="true">
          <ellipse cx="464" cy="345" rx="137" ry="81"/>
          <path pathLength="1" d="M273 415 Q249 375 307 354 T285 322 Q277 316 283 294"/>
          <path pathLength="1" d="M273 415 Q247 378 307 354 T361 324 Q370 311 386 304"/>
          <path pathLength="1" d="M273 415 Q247 378 307 354 L366 338"/>
        </svg>
        <i class="pin"></i><i class="pin"></i>
        </div></div>'''

    title, body, _ = blocks[0]
    book = call('Book a Free 30-Minute Call')
    section('local_hero','daylight',f'''
    <div><nav aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#services">Services</a> / <a href="../services/seo/">SEO</a> / <span aria-current="page">Local SEO</span></nav>
    {heading(title,'just around the corner',eyebrow,1).replace("just around the corner","just&nbsp;around the&nbsp;corner")}{paragraphs(body[:2])}
    <div class="buttons">{book}<a class="text-link" href="#explore-the-neighbourhood">Explore the neighbourhood ↓</a></div></div>
    <div class="local-sky"><img class="vapour" src="../assets/cloud.webp" alt="" width="200" height="100">{street(True)}
    <img class="vapour" src="../assets/cloud.webp" alt="" width="200" height="100"></div>''',attrs='data-hero')

    title, body, stories = blocks[1]
    panels = ''.join(f'<article><h3>{name}</h3><p class="local-query">{q.strip("*")}</p>{paragraphs(lines)}</article>'
                     for name,q,*lines in stories)
    section('explore-the-neighbourhood','cream demonstration',f'''
    <div class="local-intro">{heading(title,'around you')}<p>{body[0]}</p></div>
    <div class="discovery" data-local data-step="0">{street()}
    <div>{choices([s[0] for s in stories])}{panels}</div></div>
    <p class="example"><em>{body[1].strip('*')}</em></p>''','')

    title, body, _ = blocks[2]
    section('local_definition','deep',f'''{heading(title,'local SEO?')}<div>{paragraphs(body)}</div>''')
    title, _, items = blocks[3]
    section('local_services','',f'''<div>{heading(title,'local SEO services?')}{art('kit')}</div>
    {accordion([(name,paragraphs(lines)) for name,*lines in items],'explore')}''')

    title, body, _ = blocks[4]
    types = [line.split('\n') for line in body]
    panels = ''.join(f'<article>{art(img)}<div><strong>{label.strip("*")}</strong><p>{desc}</p></div></article>'
                     for (label,desc),img in zip(types,['store','van','school']))
    section('local_business','soft demonstration',f'''{heading(title,'fourteen?')}
    <div data-local>{choices([label.strip('*') for label,_ in types])}{panels}</div>''','formats')

    title, body, _ = blocks[5]
    steps = []
    for i,(line,img) in enumerate(zip(body[3].splitlines(),['inspect','repair','date','verify']),1):
        _,label,text = line.split('**')
        steps.append(f'<li>{art(img)}<strong>{label}</strong>{text}</li>')
    section('local_process','',f'''<div class="local-intro">{heading(title,'fix first?')}
    <p>{body[0]}</p><p><strong>{body[1]}</strong> {body[2]}</p></div>
    <ol class="checks">{"".join(steps)}</ol><p class="example">{body[4]}</p>''','')

    title, body, (review,) = blocks[6]
    section('local_pricing','cream',f'''<div>{heading(title,'cost?')}{paragraphs(body)}
    <a class="button button-ocean service-choice" href="../contact-us/?service=local-seo#contact-form">Request a Local SEO Proposal{arrow}</a></div>{art('proposal')}''')
    audit = form('audit').replace('<option>Local visibility','<option selected>Local visibility').replace(
        'Additional information','Google Maps link and the service you’d like more enquiries for (optional)').replace(
        'Get My Free Audit','Get My Free Review')
    section('local_review','service-review',f'''<div>{heading(review[0],level=3)}{paragraphs(review[1:3])}
    {whatsapp(review[3])}</div><div class="paper">{audit}</div>''')
    title, _, items = blocks[7]
    section('local_faq','answers',f'''<div>{heading(title,'answered')}{art('question')}</div>
    {accordion([(name,paragraphs(lines)) for name,*lines in items],'faq-list')}''')
    title, body, _ = blocks[8]
    section('local_final','local-last',f'''<div>{heading(title,'nearby')}{paragraphs(body[:2])}
    <div class="buttons">{book}{whatsapp(body[2].splitlines()[1])}</div></div>
    <img src="../services/seo/technical-seo/art/store.webp" alt="" width="440" height="440" loading="lazy">''')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="local.css">').replace('href="../','href="../../')
    info['scripts'] = '<script src="local.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

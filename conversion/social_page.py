"""Social media hub. Keep every storyboard frame in the initial document."""
from html import escape
import re
from florist import NOTE, definitions, drawing
from service_page import accordion, heading, read_sections, service_head


def rich(text):
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', escape(text)).replace('\n','<br>')


def prose(lines):
    return ''.join(f'<p>{rich(line)}</p>' for line in lines)


def calendar(days):
    labels = ['Mon · Reel','Wed · Carousel','Fri · Story','Sun · Campaign']
    controls = ''.join(f'<button aria-controls="day-{i}" aria-pressed="false">{label}</button>'
                       for i,label in enumerate(labels))
    monday, wed, fri, sun = days
    slides = []
    for line, key in zip(wed[2].splitlines(), ('photo','neck','scale','shop'), strict=True):
        slides.append(f'<li>{drawing(key)}<p>{rich(line[3:])}</p></li>')
    choices, replies = [], []
    for item in fri[3].splitlines():
        label, reply = item[2:].split(' — ')
        choices.append(f'<button aria-pressed="false">{escape(label.strip("*"))}</button>')
        replies.append(f'<li>{rich(label)}<br>{escape(reply)}</li>')
    frames = [
        f'''<div class="reel"><figure>{drawing("before")}<figcaption>One wide vase</figcaption></figure>
          <figure>{drawing("after")}<figcaption>Three little jars</figcaption></figure></div>
          <div class="frame-tools" hidden><button aria-pressed="false">Before</button>
          <button aria-pressed="false">After</button><button>Replay</button></div>''',
        f'''<ol class="folio">{"".join(slides)}</ol><div class="slide-tools" hidden>
          <button>Back</button><span>1 of 4</span><button>Next</button></div>''',
        f'''{drawing("poll")}<div class="vase-picker" role="group" aria-label="Choose a vase" hidden>
          {"".join(choices)}</div><ul class="replies">{"".join(replies)}</ul>''',
        f'''<div class="shop-window">{drawing("shop")}<strong>Bring Your Own Vase Saturday</strong></div>'''
    ]
    notes = [monday[2:-1],[],fri[2:3],sun[2:-1]]
    panels = []
    for i, (day, frame, copy) in enumerate(zip(days,frames,notes,strict=True)):
        panels.append(f'''<article id="day-{i}" aria-labelledby="title-{i}">
            <div class="visual">{frame}</div><div class="editor">
            <h3 id="title-{i}">{escape(day[0])}</h3><blockquote>{rich(day[1])}</blockquote>
            {prose(copy)}<p class="purpose">{rich(day[-1])}</p></div></article>''')
    return f'''{definitions()}<div class="bloom-week">
        <div class="days" role="group" aria-label="Content calendar" hidden>{controls}</div>
        <span class="calendar-status" role="status" aria-live="polite" aria-atomic="true"></span>
        {"".join(panels)}</div>'''


def build_social(root, cfg, render, form, call, arrow):
    slug = 'services/social-media'
    eyebrow, blocks = read_sections((root/slug/'copy.md').read_text())
    info = dict(key='social-media', label='Social Media Marketing', serviceType='Social media marketing and management',
                cover='flowers.webp', title='Social Media Marketing & Management | Digital Hope Media',
                description='Turn customer questions into Reels, carousels and conversations. Explore social media strategy, content creation, scheduling and reporting for your brand.')
    parts = []

    def section(anchor, content, style='', layout='split-view', attrs=''):
        parts.append(f'<section id="{anchor}" class="band block {style}" {attrs}><div class="wrap {layout}">{content}</div></section>')

    def link(line, style='button button-ocean'):
        name, path = re.fullmatch(r'\[(.+)\]\((.+)\)',line.strip()).groups()
        if path == cfg['booking']:
            return call(name)
        target = ' target="_blank" rel="noopener noreferrer"' if path.startswith('https:') else ''
        if path.startswith('/'):
            path = '..'+path
        return f'<a class="{style}" href="{escape(path)}"{target}>{escape(name)}{arrow}</a>'

    title, body, _ = blocks[0]
    review, demo = body[-1].splitlines()
    section('florist',f'''<div><nav aria-label="Breadcrumb"><a href="../">Home</a> /
      <a href="../#services">Services</a> / <span aria-current="page">Social Media Marketing</span></nav>
      {heading(title,'worth following',eyebrow,1)}{prose(body[:-1])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link')}</div></div>
      <div class="stall"><img src="flowers.webp" width="1254" height="1254" fetchpriority="high"
      alt="Three vases of golden blooms under a striped flower stall awning. A note asks why the flowers look sad at home.">{NOTE}</div>''',attrs='data-hero')
    title, body, days = blocks[1]
    section('content-studio',f'''<div class="brief"><div>{heading(title,'A week of content')}
      <span>{body[0].strip('*')}</span></div><div>{prose(body[1:])}</div></div>
      {calendar(days)}''','demonstration','')
    title, body, _ = blocks[2]
    script = ''.join(f'<dt>{rich(body[i])}</dt><dd>{rich(body[i+1])}</dd>' for i in (2,4,6))
    section('social-b2b',f'<div>{heading(title,"can’t photograph")}{prose(body[:2])}</div><dl>{script}</dl>','ocean')
    title, _, items = blocks[3]
    services = ''.join(f'<article><h3>{escape(name)}</h3>{prose(lines)}</article>' for name,*lines in items)
    section('social-scope',heading(title,'social media marketing')+f'<div>{services}</div>','cream','')
    title, body, _ = blocks[4]
    rows = [[escape(c.strip()) for c in line.strip('|').split('|')] for line in body[0].splitlines()]
    heads = ''.join(f'<th scope="col">{x}</th>' for x in rows[0])
    cells = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a,b,c in rows[2:])
    section('platforms',heading(title,'your time').replace('<h2>','<h2 id="platform-title">')+
            f'<table aria-labelledby="platform-title"><thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>{prose(body[1:])}',layout='')
    title, body, _ = blocks[5]
    steps = ''.join(f'<li>{rich(line[3:])}</li>' for line in body[0].splitlines())
    section('month',heading(title,'month together')+f'<ol>{steps}</ol>','soft','')
    title, body, _ = blocks[6]
    section('enquiries',heading(title,'no enquiries')+f'<div>{prose(body)}</div>')
    title, body, _ = blocks[7]
    section('social-fees',heading(title,'cost?')+f'<div>{prose(body[:-1])}{link(body[-1])}</div>','cream')
    title, body, _ = blocks[8]
    fields = '''<label>Service<select name="service"><option selected>Social Media Marketing</option></select></label>
      <label>Goal (optional)<textarea name="notes" rows="3" maxlength="2500" placeholder="Who would you like to reach?"></textarea></label>'''
    audit = re.sub('<details>.*?</details>',fields,form('audit'),flags=re.S)
    audit = audit.replace('Website URL','Social profile or website URL').replace('public website','public profile or website').replace('Get My Free Audit','Request a Free Social Media Review')
    section('social-review',f'<div>{heading(title,"social media review")}{prose(body[:-1])}{link(body[-1])}</div><div class="paper">{audit}</div>','service-review')
    title, _, items = blocks[9]
    related = link(items[-1].pop(),'text-link')
    section('social-faq','<div>'+heading(title,'answered')+related+'</div>'+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title, body, _ = blocks[10]
    section('social-final',f'''<div>{heading(title,'today?')}{prose(body[:-1])}
        <div class="buttons">{''.join(link(line) for line in body[-1].splitlines())}</div></div>
        <div class="sign-off">{drawing("shop")}</div>''','soft')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="florist.css">')
    info['scripts'] = '<script src="calendar.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

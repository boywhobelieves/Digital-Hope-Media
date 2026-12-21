"""Render the approved public advertising copy. Results are excluded from the build."""
from html import escape
import re
from service_page import read_sections, heading, accordion, service_head


def build_paid(root, cfg, render, form, call, arrow):
    slug = 'services/paid-advertising'
    eyebrow, blocks = read_sections((root/slug/'copy.md').read_text())
    info = dict(key='paid-advertising', label='Paid Advertising', serviceType='Paid advertising management',
                cover='art/studio.webp', title='Paid Advertising Services | Google & Meta Ads | Digital Hope Media',
                description='Decide where to spend your ad budget. Get Google Ads and Meta Ads management, creative testing, landing page reviews and reporting tied to leads and sales.')
    parts = []

    def section(anchor, style, content, layout='', attrs=''):
        parts.append(f'<section id="{anchor}" class="band block {style}" {attrs}><div class="wrap {layout}">{content}</div></section>')

    def link(line, style='button button-ocean'):
        name, path = re.fullmatch(r'\[(.+)\]\((.+)\)',line).groups()
        target = ' target="_blank" rel="noopener noreferrer"' if path.startswith('https:') else ''
        if path.startswith('/'):
            path = '..'+path
        return f'<a class="{style}" href="{escape(path)}"{target}>{escape(name)}{arrow}</a>'

    def prose(lines):
        return ''.join(link(line,'text-link') if line.startswith('[') else
                       '<p>'+re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',escape(line))+'</p>' for line in lines)

    photo = '<div class="instant"><img src="art/tart.webp" width="620" height="620" alt=""></div>'
    scene = '<img src="art/studio.webp" width="1320" height="1100" alt="A golden instant camera facing a lemon tart on a blue studio table." fetchpriority="high">'
    title, body, _ = blocks[0]
    review, demo = body[-1].splitlines()
    section('campaign-hero','',f'''
      <div><nav aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#services">Services</a> / <span aria-current="page">Paid Advertising</span></nav>
      {heading(title,'after the click',eyebrow,1)}{prose(body[:2])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link')}</div></div>
      <div class="set">{scene}<div class="slot">{photo}</div></div>''','split-view','data-hero')

    title, body, rows = blocks[1]
    takeaway = rows[-1].pop()
    slip = f'''<div class="schedule"><small>Saturday</small>Food photography<br>Beginner workshop<hr>12 seats</div>
        <div class="query"><span>{rows[0][1].strip('*')}</span></div>'''
    ticket = '''<div class="admit"><small>Saturday · Admit one</small>Food photography<hr>Bring your phone</div>'''
    buttons, frames, stories = [], [], []
    for i, (name,*text) in enumerate(rows):
        buttons.append(f'<button type="button" data-frame="{name}" aria-pressed="{str(i==0).lower()}" aria-controls="exposure-{i}"><span aria-hidden="true">0{i+1}</span>{name}</button>')
        frames.append(f'<div class="exposure shot-{i}" aria-hidden="true">{(slip,scene,ticket)[i]}{photo}</div>')
        stories.append(f'<article id="exposure-{i}"><h3>{name}</h3>{prose(text)}</article>')
    intro = heading(title,'fill the room').replace('<h2>', '<h2 id="studio">')
    section('contact-sheet','demonstration',f'''
        <div class="split-view"><div><p class="eyebrow">{body[0].strip('*')}</p>{intro}</div><div>{prose(body[1:])}</div></div>
        <div class="lightbox">

        <div class="picker" role="group" aria-label="Workshop campaign frames" hidden>{"".join(buttons)}</div>
        {"".join(frame+story for frame,story in zip(frames,stories))}</div>
        <div class="verdict">{prose([takeaway])}</div>''')

    title, _, rows = blocks[2]
    columns = []
    for channel,(name,headline,one,two,cta) in zip(('google','meta'),rows[:2],strict=True):
        if not cta.endswith('(#campaign-review)'):
            raise ValueError('Channel review link missing')
        if channel == 'google':
            action = link('[Explore Google Ads Management](/services/paid-advertising/google-ads/)','text-link')
        else:
            action = f'<a class="text-link" href="#campaign-review" data-channel="{channel}">Ask about {name}{arrow}</a>'
        columns.append(f'''<article><h3>{name}</h3>{prose([headline,one,two])}
        {action}</article>''')
    both,*lines = rows[-1]
    section('channels','',f'''{heading(title,'ad budget')}<div class="spread">{"".join(columns)}</div>
        <div class="both"><h3>{both}</h3><div>{prose(lines)}</div></div>''')

    title, body, _ = blocks[3]
    rows = [line.strip('|').split('|') for line in body[2].splitlines()]
    headers = ''.join(f'<th scope="col">{cell.strip()}</th>' for cell in rows[0])
    metrics = ''.join(f'<tr><th scope="row">{label.strip()}</th><td>{a.strip()}</td><td>{b.strip()}</td></tr>' for label,a,b in rows[2:])
    section('lead-cost','cream',f'''<div>{heading(title,'expensive')}{prose(body[1:2])}</div>
       <table><caption>{body[0].strip('*')}</caption><thead><tr>{headers}</tr></thead><tbody>{metrics}</tbody></table>
       <div class="decision">{prose(body[3:])}</div>''','cost-grid')
    title, _, items = blocks[4]
    scope = ''.join(f'<article><h3>{title}</h3>{prose(lines)}</article>' for title,*lines in items)
    section('campaign-scope','',heading(title,'paid advertising')+f'<div>{scope}</div>','split-view')
    parts.append('<!-- review-insert -->')
    title, body, _ = blocks[5]
    steps = []
    for line in body[0].splitlines():
        name, detail = re.fullmatch(r'\d+\. \*\*(.+?)\*\* (.+)',line).groups()
        steps.append(f'<li><strong>{name}</strong> {detail}</li>')
    section('takeover','soft',heading(title,'existing account')+f'<ol>{"".join(steps)}</ol>')
    title, body, _ = blocks[6]
    section('ad-pricing','',heading(title,'cost?')+'<div>'+prose(body)+'</div>','split-view')
    title, body, _ = blocks[7]
    fields = r'''<label>Campaign goal<input name="campaign_goal" required maxlength="500" pattern=".*\S.*" placeholder="What would you like more of?"></label>
    <label>Channel<select name="channel" required><option>Help me choose</option><option>Google Ads</option><option>Meta Ads</option><option>Both</option></select></label>'''
    audit = re.sub('<details>.*?</details>',lambda _:fields,form('audit'),flags=re.S).replace('Get My Free Audit','Get My Free Campaign Review')
    review = heading(title,'campaign review').replace('<h2>', '<h2 id="campaign-review">')
    section('review-band','service-review',f'<div>{review}{prose(body[:-1])}{link(body[-1])}</div><div class="paper">{audit}</div>','split-view')
    title, _, items = blocks[8]
    section('ad-faq','answers','<div>'+heading(title,'answered')+'</div>'+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'split-view')
    title, body, _ = blocks[9]
    section('campaign-final','',f'''<div>{heading(title,'worth it?')}{prose(body[:2])}
      <div class="buttons">{call('Book a Free 30-Minute Call')}{link(body[-1].splitlines()[1])}</div></div>{photo}''','split-view')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="studio.css">')
    info['scripts'] = '<script src="studio.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

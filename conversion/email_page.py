"""Render the email post office with all examples available without scripts."""
import re
from html import escape
from service_page import accordion, heading, read_sections, service_head
from content_page import prose, rich


def build_email(root, cfg, render, form, call, arrow):
    slug = 'services/email-marketing'
    eyebrow, blocks = read_sections((root/slug/'copy.md').read_text())
    info = dict(key='email-marketing', label='Email Marketing', serviceType='Email marketing services and automation',
                cover='post.webp', title='Email Marketing Services & Automation | Digital Hope Media',
                description='Plan newsletters, welcome emails, abandoned cart reminders and win-back campaigns with Digital Hope Media. Explore email strategy, copy, design and automation.')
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
    headline = heading(title,'worth opening',eyebrow,1).replace('mail. ', 'mail. <br>')
    section('mail-day',f'''<div><nav aria-label="Breadcrumb"><a href="../">Home</a> /
      <a href="../#services">Services</a> / <span aria-current="page">Email Marketing</span></nav>
      {headline}{prose(body[:-1])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link')}</div></div>
      <div class="kiosk"><img src="post.webp" width="1254" height="1254" fetchpriority="high"
       alt="Miniature post office with four sorting slots, a basil plant and a golden cart.">
       <i class="envelope" aria-hidden="true"></i></div>''',attrs='data-hero')

    title, body, items = blocks[1]
    slots, examples = [], []
    motifs = [
        ('Welcome','M12 47h56M22 46a18 18 0 0 1 36 0M40 19V9M20 25l-7-8M60 25l7-8M24 57h32'),
        ('Cart','M10 14h9l8 31h32l7-22H23M33 57a3 3 0 1 1-6 0 3 3 0 1 1 6 0M59 57a3 3 0 1 1-6 0 3 3 0 1 1 6 0'),
        ('Newsletter','M15 16h49v42H15zM24 26h12v11H24zM45 26h10M45 36h10M24 47h31'),
        ('Win-back','M40 60V34Q13 36 14 12Q40 9 40 34Q40 11 66 12Q64 36 40 34M22 60q18-20 36 0'),
    ]
    for (name,*lines),(label,path) in zip(items,motifs,strict=True):
        key = label.lower()
        slots.append(f'''<button type="button" aria-pressed="false" aria-controls="mail-{key}">
          <span aria-hidden="true"><i class="envelope"></i></span>{label}</button>''')
        switch = held = ''
        if key == 'cart':
            switch = '''<label class="purchase" hidden><input type="checkbox" autocomplete="off">Customer just ordered</label>'''
            held = f'<div class="held">{prose([lines.pop()])}</div>'
        audience, subject, preview, _, *copy, sample, reason = lines
        examples.append(f'''<article id="mail-{key}" aria-labelledby="name-{key}">
          <div class="routing"><h3 id="name-{key}">{escape(name)}</h3>{prose([audience])}{switch}
            <div class="timing">{prose([reason])}</div></div>
          <div class="stationery"><svg class="postal-mark" aria-hidden="true" viewBox="0 0 80 70"><path d="{path}"/></svg>
            <div class="mail-copy"><h4>{rich(subject)}</h4>{prose([preview])}<hr>{prose(copy)}
            <p class="sample-label">{rich(sample)}</p></div>{held}</div></article>''')
    section('post-office',f'''<div class="split-view">{heading(title,'Who gets which one?')}<div>{prose(body[:-1])}</div></div>
      <div class="counter"><em>{escape(body[-1].strip('*'))}</em>
      <div class="slots" role="group" aria-label="Choose a sample email" hidden>{''.join(slots)}</div>
      <div class="mail-status" role="status" aria-atomic="true"></div>{''.join(examples)}</div>''','cream','')

    title, body, _ = blocks[2]
    section('priority',f'<div>{heading(title,"skip")}{prose(body[:2])}</div><div>{prose(body[2:])}</div>','ocean')
    title, body, _ = blocks[3]
    section('webinar',f'''<div>{heading(title,'without a basket?')}{prose(body[:2])}</div>
      <div><div class="plain-mail">{prose(body[2:-1])}</div>{prose(body[-1:])}</div>''','soft')
    title, _, items = blocks[4]
    services = ''.join(f'<li><h3>{escape(name)}</h3>{prose(text)}</li>' for name,*text in items)
    section('mail-services',heading(title,'email marketing')+f'<ul>{services}</ul>',layout='')
    title, body, _ = blocks[5]
    rows = [[escape(c.strip()) for c in line.strip('|').split('|')] for line in body[0].splitlines()]
    heads = ''.join(f'<th scope="col">{x}</th>' for x in rows[0])
    cells = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a,b,c in rows[2:])
    section('report',heading(title,'report')+f'''<table aria-label="Reporting by email type">
      <thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>{prose(body[1:])}''','cream','')
    title, body, _ = blocks[6]
    section('existing-emails',heading(title,'start there.')+'<div>'+prose(body)+'</div>','soft')
    title, body, _ = blocks[7]
    section('email-cost',heading(title,'cost?')+f'<div>{prose(body[:-1])}{link(body[-1])}</div>')
    title, body, _ = blocks[8]
    fields = '''<label>Service<select name="service"><option selected>Email Marketing</option></select></label>
      <label>Goal (optional)<textarea name="notes" rows="3" maxlength="2500" placeholder="What should readers do next?"></textarea></label>'''
    audit = re.sub(r'<details>.*?</details>',fields,form('audit'),flags=re.S)
    audit = audit.replace('review your public website','review your email marketing').replace('Get My Free Audit','Request a Free Email Review')
    review = heading(title,'email review').replace('<h2>', '<h2 id="email-review">')
    section('mail-enquiry',f'<div>{review}{prose(body[:-1])}{link(body[-1])}</div><div class="paper">{audit}</div>','service-review')
    title, _, items = blocks[9]
    faq = [(q,prose(a[:-1])+link(a[-1],'text-link') if a[-1].startswith('[') else prose(a)) for q,*a in items]
    section('email-faq','<div>'+heading(title,'answered')+'</div>'+accordion(faq,'faq-list'),'answers')
    title, body, _ = blocks[10]
    section('last-send',f'''<div>{heading(title,'keep asking for?')}{prose(body[:-1])}</div>
      <div class="buttons">{''.join(link(line) for line in body[-1].splitlines())}</div>''','cream')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="post.css">')
    info['scripts'] = '<script src="post.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

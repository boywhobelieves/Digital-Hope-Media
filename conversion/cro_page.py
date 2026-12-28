"""Pottery workshop and conversion review, rendered from the supplied copy."""
import re
from html import escape
from service_page import accordion, heading, read_sections, service_head
from content_page import prose, rich, numbered


def workshop(body, items):
    caption = escape(body[0].strip('*'))
    name = rich(body[3])
    rows, reasons = [], []
    versions = [[], []]
    for i, ((label, before, after, reason), topic) in enumerate(zip(
            items[:3], ('Price', 'Availability', 'Next step'), strict=True)):
        values = [rich(s.split(' — ', 1)[1]) for s in (before, after)]
        for version, value in zip(versions, values):
            version.append(f'<p>{value}</p>')
        rows.append(f'''<div class="clay-row">
          <label><input type="checkbox" aria-controls="entry{i} test{i}">{escape(label)}</label>
          <div id="entry{i}"><span>{values[0]}</span><span hidden>{values[1]}</span></div></div>''')
        reasons.append(f'<details id="test{i}"><summary>{topic}</summary><p>{rich(reason)}</p></details>')
    fallback = ''.join(f'<article><h3>{state}</h3>{name}{"".join(lines)}</article>'
                       for state,lines in zip(('Before','After'), versions))
    return f'''<div class="clay-desk">
        <div class="clay-head"><em>{caption}</em><div>{name}</div></div>
        <div hidden data-workshop>
          {''.join(rows)}
          <div class="clay-actions"><button type="button" data-all>Show all changes</button>
          <button type="button" data-reset>Reset</button><span role="status"></span></div>
        </div>
        <noscript>{fallback}</noscript>
      </div>
      <div class="clay-notes"><h3>What we’d test</h3>{''.join(reasons)}</div>'''


def build_cro(root, cfg, render, form, call, arrow):
    slug = 'services/conversion-rate-optimisation'
    eyebrow, blocks = read_sections((root/slug/'copy.md').read_text())
    info = dict(key='conversion-rate-optimisation', label='Conversion Rate Optimisation',
                serviceType='Conversion rate optimisation services', cover='pottery.svg',
                title='Conversion Rate Optimisation Services | Digital Hope Media',
                description='Find where visitors leave your website. Explore CRO audits, landing page improvements, checkout reviews and A/B testing for more enquiries and sales.')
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
    hero = heading(title,'hello',escape(eyebrow),1).replace('yes.', '<mark>yes</mark>.')
    section('kiln',f'''<div><nav aria-label="Breadcrumb"><a href="../">Home</a> /
      <a href="../#services">Services</a> / <span aria-current="page">Conversion Rate Optimisation</span></nav>
      {hero}{prose(body[:-1])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link')}</div></div>
      <img src="pottery.svg" width="680" height="620" fetchpriority="high"
        alt="A clay bowl on a potter’s wheel above a class ticket, with two glazed cups and a golden apron.">''',attrs='data-hero')
    title, body, items = blocks[1]
    test, *explanation = items[-1]
    section('booking-lab', f'''<div class="split-view"><div>{heading(title,'for two?')}</div>
        <div>{prose(body[1:3])}</div></div>
        <p class="clay-prompt"><strong>{rich(body[5])}</strong> {rich(body[6])}</p>
        {workshop(body,items)}
        <div class="clay-first"><h3>{escape(test)}</h3>{prose(explanation)}</div>''','cream','')
    title, body, _ = blocks[2]
    section('cro-definition',heading(title,'optimisation?')+'<div>'+prose(body)+'</div>')
    title, body, _ = blocks[3]
    headers, _, *rows = [line.strip('|').split('|') for line in body[1].splitlines()]
    heads = ''.join(f'<th scope="col">{rich(s)}</th>' for s in headers)
    cells = ''.join(f'<tr><th scope="row">{rich(s)}</th><td>{a}</td><td>{b}</td></tr>' for s,a,b in rows)
    section('cro-example',f'''<div>{heading(title,'Fewer')}{prose(body[2:])}</div>
      <table><caption>{rich(body[0].strip('*'))}</caption><thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>''')
    title, _, items = blocks[4]
    services = []
    for name,*lines in items:
        more = link(lines.pop(),'text-link') if lines[-1].startswith('[') else ''
        services.append(f'<li><h3>{escape(name)}</h3>{prose(lines)}{more}</li>')
    section('cro-services',heading(title,'CRO services?')+'<ol>'+''.join(services)+'</ol>')
    title, body, _ = blocks[5]
    section('cro-traffic',heading(title,'little traffic?')+'<div>'+prose(body)+'</div>','cream')
    title, body, _ = blocks[6]
    section('cro-audit',heading(title,'paid CRO audit')+'<div>'+numbered(body[0])+prose(body[1:])+'</div>')
    title, body, _ = blocks[7]
    section('cro-cost',heading(title,'cost?')+f'<div>{prose(body[:-1])}{link(body[-1])}</div>','cream')
    title, body, _ = blocks[8]
    fields = r'''<label>Service<select name="service"><option selected>Conversion Rate Optimisation</option></select></label>
      <label>Desired action<input name="desired_action" maxlength="500" required pattern=".*\S.*" placeholder="e.g. Book a class for two"></label>'''
    audit = re.sub(r'<details>.*?</details>',lambda _:fields,form('audit'),flags=re.S)
    audit = audit.replace('Get My Free Audit','Request a Free Conversion Review').replace('Website URL','Public website URL')
    review = heading(title,'conversion review').replace('<h2>', '<h2 id="cro-review">')
    section('cro-enquiry',f'<div>{review}{prose(body[:-1])}{link(body[-1])}</div><div class="paper">{audit}</div>','service-review')
    title, _, items = blocks[9]
    section('cro-faq','<div>'+heading(title,'answered')+'</div>'+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title, body, _ = blocks[10]
    section('cro-nearly',f'''<div>{heading(title,'“nearly”')}{prose(body[:-1])}</div>
      <div class="buttons">{''.join(link(line) for line in body[-1].splitlines())}</div>''','cream')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="pottery.css">')
    info['scripts'] = '<script src="pottery.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

"""Build Second Sunday from the approved copy, including a static preset comparison."""
import re
from html import escape
from service_page import accordion, heading, read_sections, service_head
from content_page import prose, rich, numbered


def choices(key, label, options):
    buttons = ''.join(f'<button type="button" data-{key}="{i}" aria-pressed="{str(i==0).lower()}">{escape(option)}</button>'
                      for i,option in enumerate(options))
    return f'<fieldset><legend>{escape(label)}</legend><div>{buttons}</div></fieldset>'


def sample(line, preset=0):
    return f'''<div class="tea-stage" data-palette="{preset}" data-type="{preset}" data-surface="0">
      <div class="tea-print">
        <svg class="tea-mark" viewBox="0 0 120 72" aria-hidden="true">
          <path d="M17 48a43 43 0 0 1 86 0M34 48a26 26 0 0 1 52 0M5 58q55 19 110 0"
            stroke="currentColor" fill="none" stroke-width="8"/>
        </svg>
        <span class="tea-name">Second Sunday</span>
        <span class="tea-flavour">Lemon &amp; ginger tea</span>
        <span class="tea-line">{escape(line)}</span>
        <svg class="tea-wave" viewBox="0 0 220 44" preserveAspectRatio="none" aria-hidden="true">
          <path d="M0 5q55 37 110 12t110 0" fill="none" stroke="currentColor" stroke-width="3"/>
          <path d="M0 14q55 37 110 12t110 0v18H0Z" fill="currentColor"/>
        </svg>
      </div></div>'''


def studio(items):
    presets = items[:2]
    (desk, intro, options, instruction),(cover,*explanation) = items[2:]
    lines = [row[2].splitlines()[-1] for row in presets]
    examples = []
    for i,(label,story,line,reason) in enumerate(presets):
        examples.append(f'''<article><h3>{escape(label)}</h3><noscript>{sample(lines[i],i)}</noscript>
          {prose([story,line,reason])}</article>''')
    controls = choices('preset','Start with',[row[0] for row in presets])
    for key, option in zip(('palette','type','tone'),options.splitlines(),strict=True):
        label,values = option[2:].split(' — ')
        controls += choices(key, label.strip('*'), values.split(' or '))
    return f'''<div class="tea-stories">{''.join(examples)}</div>
      <div class="desk-title"><h3>{escape(desk)}</h3>{prose([intro])}</div>
      <noscript><ul>{''.join(f'<li>{rich(t[2:])}</li>' for t in options.splitlines())}</ul></noscript>
      <div class="tea-desk" hidden data-slow="{escape(lines[0])}" data-bright="{escape(lines[1])}">
        <div class="tea-tools">{controls}</div>
        <div class="tea-proof">
          {choices('surface','Fictional tea brand · Preview on',['Carton','Social post','Shelf label'])}
          {sample(lines[0])}
          <div class="tea-actions"><strong class="mix-label">Quiet morning</strong>
            <button type="button" data-cover aria-pressed="false">Cover the name</button>
            <button type="button" data-reset>Reset</button></div>
        </div>
        <div class="tea-status" role="status" aria-atomic="true"></div>
      </div>
      <div class="tea-read"><div>{prose([instruction])}<h3>{escape(cover)}</h3>{prose(explanation[:1])}</div>
      <div>{prose(explanation[1:])}</div></div>'''


def build_branding(root, cfg, render, form, call, arrow):
    slug = 'services/branding-creative'
    eyebrow, blocks = read_sections((root/slug/'copy.md').read_text())
    info = dict(key='branding-creative', label='Branding & Creative Design', serviceType='Branding and creative design services',
                cover='worktable.svg', title='Branding & Creative Design Services | Digital Hope Media',
                description='Build a brand customers recognise across your logo, packaging, website and campaigns. Explore brand strategy, visual identity, design and brand guidelines.')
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
    section('brand-face',f'''<div><nav aria-label="Breadcrumb"><a href="../">Home</a> /
      <a href="../#services">Services</a> / <span aria-current="page">Branding &amp; Creative Design</span></nav>
      {heading(title,'won’t forget',escape(eyebrow),1)}{prose(body[:-1])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link')}</div></div>
      <img src="worktable.svg" width="700" height="580" fetchpriority="high"
        alt="A Second Sunday carton beside colour samples, a pencil and a mug of tea.">''',attrs='data-hero')
    title, body, items = blocks[1]
    section('brand-studio',f'''<div class="split-view"><div>{heading(title,'different invitations.')}
      <em>{escape(body[0].strip('*'))}</em></div><div>{prose(body[1:])}</div></div>{studio(items)}''','cream','')
    title, body, _ = blocks[2]
    section('proposal',f'''<div>{heading(title,'a proposal')}{prose(body[:3])}</div>
      <div><div class="proposal-page">{prose(body[3:6])}</div>{prose(body[6:])}</div>''','ocean')
    title,_,items = blocks[3]
    entries=[]
    for name,*lines in items:
        cta=link(lines.pop(),'text-link') if lines[-1].startswith('[') else ''
        entries.append(f'<li><h3>{escape(name)}</h3><div>{prose(lines)}{cta}</div></li>')
    section('brand-scope',heading(title,'branding')+f'<ul>{"".join(entries)}</ul>', layout='')
    title, body, _ = blocks[4]
    section('tidy',heading(title,'tidying up?')+f'<div>{prose(body)}</div>','soft')
    title, body, _ = blocks[5]
    section('identity',heading(title,'working identity')+numbered(body[0]),layout='')
    title, body, _ = blocks[6]
    rows = [[escape(c.strip()) for c in line.strip('|').split('|')] for line in body[1].splitlines()]
    heads = ''.join(f'<th scope="col">{x}</th>' for x in rows[0])
    cells = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a,b in rows[2:])
    section('handover-kit',f'''<div>{heading(title,'receive?')}{prose(body[:1]+body[2:])}</div>
      <table aria-label="Brand identity deliverables"><thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>''','cream')
    title, body, _ = blocks[7]
    section('brand-cost',heading(title,'cost?')+f'<div>{prose(body[:-1])}{link(body[-1])}</div>')
    title, body, _ = blocks[8]
    fields = '''<label>Service<select name="service"><option selected>Branding &amp; Creative Design</option></select></label>
      <fieldset><legend>Share a public URL or describe your business</legend>
      <label>Public URL<input name="website" type="url" placeholder="https://example.com" maxlength="500"></label>
      <label>Business description or additional link<textarea name="notes" rows="3" maxlength="1000" placeholder="What should customers remember?"></textarea></label></fieldset>'''
    audit = re.sub(r'<label>Website URL.*?</details>',fields,form('audit'),flags=re.S)
    audit = audit.replace('review your public website','review your brand').replace('Get My Free Audit','Request a Free Brand Review')
    review = heading(title,'brand review').replace('<h2>', '<h2 id="brand-review">')
    section('brand-enquiry',f'<div>{review}{prose(body[:-1])}{link(body[-1])}</div><div class="paper">{audit}</div>','service-review')
    title, _, items = blocks[9]
    section('brand-faq','<div>'+heading(title,'answered')+'</div>'+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title, body, _ = blocks[10]
    section('recollection',f'''<div>{heading(title,'forgot the name?')}{prose(body[:-1])}</div>
      <div class="buttons">{''.join(link(line) for line in body[-1].splitlines())}</div>''','cream')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="brand.css">')
    info['scripts'] = '<script src="brand.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

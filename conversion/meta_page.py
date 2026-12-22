"""Static Meta Ads page with a progressively enhanced creative storyboard."""
from html import escape
import re
from service_page import accordion, heading, read_sections, service_head


def build_meta(root, cfg, render, form, call, arrow):
    slug = 'services/paid-advertising/meta-ads'
    eyebrow, blocks = read_sections((root/slug/'copy.md').read_text())
    info = dict(key='meta-ads', label='Meta Ads', parent=True, parent_label='Paid Advertising',
                parent_path='services/paid-advertising/', serviceType='Meta Ads management',
                cover='lamp.webp', title='Meta Ads Management | Facebook & Instagram Ads | Digital Hope Media',
                description='Plan and manage Facebook and Instagram ads with Digital Hope Media. Test creative ideas, improve lead quality and track what happens after the click.')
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

    def prose(lines):
        return ''.join(f'<p>{escape(line)}</p>' for line in lines)

    def scene(hero=False):
        priority = 'fetchpriority="high"' if hero else 'loading="lazy"'
        return f'''<div class="lamp-frame"><img {priority} src="lamp.webp" width="1122" height="1402"
          alt="A golden lamp clipped to an open book lights one side of the bed while a ginger cat sleeps on the other."></div>'''

    title, body, _ = blocks[0]
    review, demo = body[-1].splitlines()
    section('lamp-hero',f'''
      <div><nav aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#services">Services</a> /
      <a href="../services/paid-advertising/">Paid Advertising</a> / <span aria-current="page">Meta Ads</span></nav>
      {heading(title,'thumbs',eyebrow,1)}{prose(body[:2])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link')}</div></div>
      <div class="theatre">{scene(True)}</div>''',attrs='data-hero')

    title, body, (lines, shots, fixed, test) = blocks[1]

    def choices(group, data):
        buttons, notes = [], []
        for i, (label, reason) in enumerate(zip(data[1::2], data[2::2], strict=True)):
            name, text = label.splitlines()
            name = escape(name.strip(' *'))
            buttons.append(f'<button type="button" aria-pressed="{str(i==0).lower()}">{name}</button>')
            notes.append(f'<li><strong>{name}</strong><p>{escape(text)}</p><p>{escape(reason)}</p></li>')
        return f'''<div data-options="{group}"><h3 id="{group}">{data[0]}</h3>
            <div hidden role="group" aria-labelledby="{group}">{"".join(buttons)}</div>
            <ul>{"".join(notes)}</ul></div>'''

    section('creative-studio',f'''
      <div class="studio-intro"><div>{heading(title,'Six ways')}</div><div>{prose(body[:2])}<em>{body[2].strip(' *')}</em></div></div>
      <div class="workbench">
        {scene()}
        <div class="switches">{choices('hook',lines)}{choices('shot',shots)}
          <span role="status" aria-live="polite" aria-atomic="true" class="combination"></span>
        </div>
        <div class="ad-copy" role="group" aria-label="Sample ad preview">
          <h3>{fixed[0]}</h3><p class="opening" hidden></p>{prose(fixed[1:2])}
          <strong>{fixed[2].strip(' *')}</strong>
        </div>
        <div class="director" hidden><p></p><p></p></div>
      </div>
      <div class="method"><h3>{test[0]}</h3>{prose(test[1:])}</div>''','demonstration','')

    def editorial(index, anchor, emphasis, style):
        title, _, items = blocks[index]
        entries = ''.join(f'<article><h3>{escape(label)}</h3>{prose(lines)}</article>' for label,*lines in items)
        section(anchor,heading(title,emphasis)+f'<div class="entries">{entries}</div>',style,'')

    editorial(2,'outcomes','bring in','cream')
    title, body, _ = blocks[3]
    def script(line, extra=''):
        label, text = line.splitlines()
        return f'<dt>{label.strip(" *")}</dt><dd>{escape(text)}{extra}</dd>'
    options = ''.join(f'<li>{escape(line[2:])}</li>' for line in body[5].splitlines())
    section('b2b-script',f'''<div>{heading(title,'first question')}{prose(body[:2])}</div>
      <aside><strong>{body[2].strip(' *')}</strong><dl>{script(body[3])}{script(body[4], '<ul>'+options+'</ul>')}
      {script(body[6])}</dl></aside><div>{prose(body[7:])}</div>''',layout='script-grid')
    editorial(4,'management','Meta Ads','')
    title, body, _ = blocks[5]
    rows = [[escape(cell.strip()) for cell in row.strip('|').split('|')] for row in body[0].splitlines()]
    cells = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a,b in rows[2:])
    section('diagnosis',f'''{heading(title,'different stories').replace('<h2>', '<h2 id="report-title">')}
      <table aria-labelledby="report-title"><thead><tr><th scope="col">{rows[0][0]}</th>
      <th scope="col">{rows[0][1]}</th></tr></thead><tbody>{cells}</tbody></table>{prose(body[1:])}''','soft','')
    title, body, _ = blocks[6]
    section('fees',heading(title,'cost?')+f'<div>{prose(body[:-1])}{link(body[-1])}</div>')
    title, body, _ = blocks[7]
    fields = '''<label>Service<select name="service"><option selected>Meta Ads</option></select></label>
      <label>Campaign goal (optional)<textarea name="notes" rows="3" maxlength="2500" placeholder="Planning your first campaign? Tell us what you’d like it to achieve."></textarea></label>'''
    audit = re.sub('<details>.*?</details>',fields,form('audit'),flags=re.S)
    audit = audit.replace('Website URL','Website or social profile URL').replace('public website','public website or social profile').replace('Get My Free Audit','Request a Free Campaign Review')
    review = heading(title,'campaign review').replace('<h2>', '<h2 id="campaign-review">')
    section('review-band',f'<div>{review}{prose(body[:-1])}{link(body[-1])}</div><div class="paper">{audit}</div>','service-review')
    title, _, items = blocks[8]
    related = ''.join(link(line,'text-link') for line in items[-1].pop().splitlines())
    section('meta-faq','<div>'+heading(title,'answered')+f'<div class="related">{related}</div></div>'+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title, body, _ = blocks[9]
    section('meta-final',f'''{heading(title,'five seconds')}<div>{prose(body[:-1])}
        <div class="buttons">{''.join(link(line) for line in body[-1].splitlines())}</div></div>''','soft')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="theatre.css">').replace('href="../','href="../../')
    info['scripts'] = '<script src="theatre.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

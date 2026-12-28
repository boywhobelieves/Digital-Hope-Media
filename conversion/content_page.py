"""Publish the source note, five ungated samples and a print-only worksheet layout."""
from html import escape
import re
from service_page import accordion, heading, read_sections, service_head


def rich(text):
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', escape(text)).replace('\n','<br>')


def prose(lines):
    return ''.join(f'<p>{rich(text)}</p>' for text in lines)


def numbered(source):
    return '<ol>'+''.join(f'<li>{rich(line.split(". ",1)[1])}</li>' for line in source.splitlines())+'</ol>'


def studio(items):
    controls, formats = [], []
    for (title,*body), key in zip(items, ('blog','newsletter','infographic','linkedin','guide'), strict=True):
        label = title.split()[0]
        controls.append(f'''<button type="button" aria-controls="sample-{key}" aria-pressed="false">
            <span class="mini-{key}" aria-hidden="true"><i></i></span>{label}</button>''')
        reason = rich(body.pop())
        name = escape(body.pop(0).strip('*'))
        if key == 'guide':
            sample = f'''<section id="worksheet" aria-labelledby="brief-title"><h4 id="brief-title">{name}</h4>
              <em>{body[0].strip('*')}</em>{prose(body[1:2])}{numbered(body[2])}</section>
              <button type="button" class="button button-ocean" data-print-brief hidden>Print or Save as PDF</button>
              <noscript>Use your browser’s Print command to print the worksheet.</noscript>'''
        elif key == 'infographic':
            sample = f'<h4>{name}</h4>'+numbered(body[0])
        else:
            sample = f'<h4>{name}</h4>'+prose(body)
        formats.append(f'''<article id="sample-{key}" class="edition {key}" aria-labelledby="name-{key}">
            <div class="margin-note"><h3 id="name-{key}">{escape(title)}</h3><aside>{reason}</aside></div>
            <div class="paper-sample">{sample}</div></article>''')
    return f'''<div class="format-bar" hidden role="group" aria-label="Choose a publishing format">
      {''.join(controls)}</div><div role="status" class="edition-status" aria-live="polite" aria-atomic="true"></div>
      {''.join(formats)}'''


def build_content(root, cfg, render, form, call, arrow):
    slug = 'services/content-marketing'
    eyebrow, blocks = read_sections((root/slug/'copy.md').read_text())
    info = dict(key='content-marketing', label='Content Marketing', serviceType='Content marketing services',
                cover='shelf.webp', title='Content Marketing Services | Strategy & Writing | Digital Hope Media',
                description='Turn your team’s expertise into useful articles, newsletters and guides. Explore content strategy, SEO writing and editorial planning with Digital Hope Media.')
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
    leaves = ''.join(f'<i>{letter}</i>' for letter in 'IDEAS')
    section('shelf-life',f'''<div><nav aria-label="Breadcrumb"><a href="../">Home</a> /
      <a href="../#services">Services</a> / <span aria-current="page">Content Marketing</span></nav>
      {heading(title,'longer shelf life',eyebrow,1)}{prose(body[:-1])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link')}</div></div>
      <div class="bindery"><img src="shelf.webp" width="1254" height="1254" fetchpriority="high"
       alt="A tiny folding machine, an open notebook and a golden pencil on a floating shelf.">
       <div class="folds" aria-hidden="true">{leaves}</div></div>''',attrs='data-hero')
    title, body, items = blocks[1]
    section('publishing-studio',f'''<div class="source-note"><div>{heading(title,'Five useful things')}
      <em>{body[0].strip('*')}</em></div><div>{prose(body[1:2])}
      <blockquote>{escape(body[2].strip('*'))}</blockquote>{prose(body[3:])}</div></div>
      {studio(items)}''','demonstration','')
    title, body, _ = blocks[2]
    section('decision',f'<div>{heading(title,"all five?")}{prose(body[:1])}</div><div>{prose(body[1:])}</div>','soft')
    title, _, items = blocks[3]
    entries = []
    for name,*lines in items:
        cta = link(lines.pop(),'text-link') if lines[-1].startswith('[') else ''
        entries.append(f'<li><h3>{escape(name)}</h3><div>{prose(lines)}{cta}</div></li>')
    section('editorial-services',heading(title,'content marketing')+f'<ul>{"".join(entries)}</ul>','cream','')
    title, body, _ = blocks[4]
    edits = ''.join(f'<li>{escape(line[2:])}</li>' for line in body[2].splitlines())
    section('revision',f'<div>{heading(title,"old ones.")}{prose(body[:1])}</div><div>{prose(body[1:2])}<ul>{edits}</ul>{prose(body[3:])}</div>','ocean')
    title, body, _ = blocks[5]
    section('editorial-process',heading(title,'your team')+numbered(body[0]),layout='')
    title, body, _ = blocks[6]
    rows = [[escape(c.strip()) for c in line.strip('|').split('|')] for line in body[1].splitlines()]
    heads = ''.join(f'<th scope="col">{x}</th>' for x in rows[0])
    cells = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a,b in rows[2:])
    section('measurement',f'''<div>{heading(title,'measure')}{prose(body[:1]+body[2:])}</div>
      <table aria-label="Content performance indicators"><thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>''','soft')
    title, body, _ = blocks[7]
    section('content-fees',heading(title,'cost?')+f'<div>{prose(body[:-1])}{link(body[-1])}</div>')
    title, body, _ = blocks[8]
    fields = r'''<label>Service<select name="service"><option selected>Content Marketing</option></select></label>
      <fieldset><legend>Share a public URL or a topic</legend>
      <label>Public page URL<input name="website" type="url" placeholder="https://example.com/article" maxlength="500"></label>
      <label>Or a topic<input name="topic" placeholder="What do your customers ask?" maxlength="500"></label></fieldset>
      <label>Business goal<input name="business_goal" placeholder="What should readers do next?" maxlength="500" pattern=".*\S.*" required></label>'''
    audit = re.sub(r'<label>Website URL.*?</details>',lambda _:fields,form('audit'),flags=re.S)
    audit = audit.replace('review your public website','review your page or topic').replace('Get My Free Audit','Request a Free Content Review')
    review = heading(title,'content review').replace('<h2>', '<h2 id="content-review">')
    section('content-enquiry',f'<div>{review}{prose(body[:-1])}{link(body[-1])}</div><div class="paper">{audit}</div>','service-review')
    title, _, items = blocks[9]
    section('content-faq','<div>'+heading(title,'answered')+'</div>'+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title, body, _ = blocks[10]
    section('last-page',f'''<div>{heading(title,'for free?')}{prose(body[:-1])}</div>
      <div class="buttons">{''.join(link(line) for line in body[-1].splitlines())}</div>''','cream')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="publishing.css">')
    info['scripts'] = '<script src="publishing.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

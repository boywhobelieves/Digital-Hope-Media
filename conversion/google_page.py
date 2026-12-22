"""Static Google Ads service page and progressive print-shop exercise."""
from html import escape
import re
from service_page import accordion, heading, read_sections, service_head


def table(source, caption):
    rows = [[cell.strip() for cell in line.strip('|').split('|')] for line in source.splitlines()]
    headers = ''.join(f'<th scope="col">{escape(cell)}</th>' for cell in rows[0])
    body = ''.join(f'<tr><th scope="row">{escape(label)}</th><td>{escape(first)}</td><td>{escape(second)}</td></tr>'
                   for label,first,second in rows[2:])
    return f'<table>{caption}<thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table>'


def build_google(root, cfg, render, form, call, arrow):
    slug = 'services/paid-advertising/google-ads'
    eyebrow, blocks = read_sections((root/slug/'copy.md').read_text())
    info = dict(key='google-ads', label='Google Ads', parent=True, parent_label='Paid Advertising',
                parent_path='services/paid-advertising/', serviceType='Google Ads management',
                cover='art/desk.webp', title='Google Ads Management Services | Digital Hope Media',
                description='Get help with Google Search, Shopping and Performance Max campaigns. Review your targeting, conversion tracking and budget with Digital Hope Media.')
    parts = []

    def section(anchor, style, content, layout='split-view', attrs=''):
        parts.append(f'<section id="{anchor}" class="band block {style}" {attrs}><div class="wrap {layout}">{content}</div></section>')

    def link(line, style='button button-ocean'):
        name, path = re.fullmatch(r'\[(.+)\]\((.+)\)',line).groups()
        if path == cfg['booking']:
            return call(name)
        target = ' target="_blank" rel="noopener noreferrer"' if path.startswith('https:') else ''
        if path.startswith('/'):
            path = '..'+path
        return f'<a class="{style}" href="{escape(path)}"{target}>{escape(name)}{arrow}</a>'

    def prose(lines):
        return ''.join(link(line,'text-link') if line.startswith('[') else
                       '<p>'+re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',escape(line))+'</p>' for line in lines)

    title, body, _ = blocks[0]
    review, demo = body[-1].splitlines()
    section('press-hero','',f'''
      <div><nav aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#services">Services</a> /
      <a href="../services/paid-advertising/">Paid Advertising</a> / <span aria-current="page">Google Ads</span></nav>
      {heading(title,'worth paying for',eyebrow,1)}{prose(body[:3])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link')}</div></div>
      <div class="letterpress"><img width="1320" height="1100" src="art/desk.webp" alt="A golden letterpress, a tray of raised letters and a blue sunrise business card." fetchpriority="high">
      <img width="1320" height="1100" src="art/die.webp" alt="" fetchpriority="high"></div>''',attrs='data-hero')

    title, body, items = blocks[1]
    papers = []
    for query, verdict, *lines in items:
        stamp = verdict.strip('*').split(' — ')[1]
        papers.append(f'''<article data-call="{stamp}"><div class="press-proof"><h3>{query}</h3>
          <span class="imprint" aria-hidden="true">{stamp}</span></div>
          <div class="reason"><p class="your-pick"></p>{prose([verdict]+lines)}</div></article>''')
    buttons = ''.join(f'<button type="button" data-decision="{word}" aria-pressed="false">{word}</button>'
                      for word in ('Bid','Investigate','Exclude'))
    section('print-shop','demonstration',f'''
      <div class="shop-brief">{heading(title,'this click?')}{prose(body[:2])}<p><em>{body[2].strip('*')}</em></p></div>
      <div class="press-game">
        <div class="pager" hidden><button type="button" data-step="-1"><span aria-hidden="true">← </span>Previous</button>
        <strong></strong><button type="button" data-step="1">Next<span aria-hidden="true"> →</span></button></div>
        {"".join(papers)}
        <div class="pick-search" hidden><div role="group" aria-label="Your choice">{buttons}</div>
        <button type="button" data-decision="reveal">Show our call</button></div>
        <div class="press-status" role="status" aria-live="polite" aria-atomic="true"></div>
      </div>''')

    title, body, _ = blocks[2]
    section('sample-ad','',f'''<div>{heading(title,'before noon')}{prose(body[3:])}</div>
        <aside><p class="eyebrow">{body[0].strip('*')}</p>{prose(body[1:3])}</aside>''')
    title, _, items = blocks[3]
    scope = ''.join(f'<article><h3>{title}</h3>{prose(lines)}</article>' for title,*lines in items)
    section('ads-services','cream',heading(title,'Google Ads')+f'<div>{scope}</div>','')
    title, body, _ = blocks[4]
    section('campaign-fit','',heading(title,'start with?')+table(body[0],'')+prose(body[1:]),'')
    title, body, _ = blocks[5]
    caption = f'<caption>{body[1].strip("*")}</caption>'
    section('lead-value','soft',f'''<div>{heading(title,'lead worth')}{prose(body[:1])}</div>
      {table(body[2],caption)}<div>{prose(body[3:])}</div>''','lead-layout')
    title, body, _ = blocks[6]
    section('ads-checks','',heading(title,'check first')+f'<div>{prose(body)}</div>')
    title, body, _ = blocks[7]
    section('ads-report','cream',heading(title,'report?')+f'<div>{prose(body)}</div>')
    title, body, _ = blocks[8]
    section('ads-pricing','',heading(title,'cost?')+f'<div>{prose(body[:2])}{link(body[-1])}</div>')
    title, body, _ = blocks[9]
    fields = '''<label>Service<select name="service"><option selected>Google Ads</option></select></label>
      <label>Campaign concern (optional)<textarea name="notes" rows="3" maxlength="2500" placeholder="What would you like to ask or try?"></textarea></label>'''
    audit = re.sub('<details>.*?</details>',fields,form('audit'),flags=re.S).replace('Get My Free Audit','Get My Free Google Ads Review')
    review = heading(title,'Google Ads review').replace('<h2>', '<h2 id="ads-review">')
    section('review-band','service-review',f'<div>{review}{prose(body[:-1])}{link(body[-1])}</div><div class="paper">{audit}</div>')
    title, _, items = blocks[10]
    section('google-faq','answers','<div>'+heading(title,'answered')+link('[Explore Meta Ads Management](/services/paid-advertising/meta-ads/)','text-link')+'</div>'+accordion([(q,prose(a)) for q,*a in items],'faq-list'))
    title, body, _ = blocks[11]
    section('google-final','soft',f'''<div>{heading(title,'a sale?')}{prose(body[:1])}</div>
        <div class="buttons">{''.join(link(line) for line in body[-1].splitlines())}</div>''')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="press.css">').replace('href="../','href="../../')
    info['scripts'] = '<script src="press.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

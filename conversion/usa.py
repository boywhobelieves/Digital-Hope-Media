"""US customer acquisition and the fictional estimate desk."""
from html import escape
import json
import re
from geography import locations
from markets import LINK
from service_page import accordion, heading, read_sections
from content_page import prose, rich, numbered


def build_usa(root, cfg, render, form, call, arrow):
    rows = locations(root)
    usa = next(row for row in rows if row['slug']=='usa')
    slug = usa['url'].strip('/')
    site = cfg['site']
    url = site+slug+'/'
    folder = root/slug
    eye, blocks = read_sections((folder/'copy.md').read_text())
    parts = []

    def band(key, content, theme='', layout='split-view', attributes=''):
        parts.append(f'<section class="block band {theme}" id="{key}" {attributes}><div class="wrap {layout}">{content}</div></section>')

    def links(source, styles=()):
        anchors=[]
        for i,(name,path) in enumerate(LINK.findall(source)):
            if path==cfg['booking']:
                anchors.append(call(name))
                continue
            attrs=''
            if path.startswith('/'):
                if not (root/path.strip('/')/'index.html').is_file():
                    raise ValueError(path)
                path='..'+path
            if path.startswith('https:'):
                attrs=' target="_blank" rel="noopener noreferrer"'
            style=styles[i] if i<len(styles) else 'text-link'
            anchors.append(f'<a class="{style}" href="{escape(path)}"{attrs}>{escape(name)}{arrow}</a>')
        return '<div class="usa-links">'+''.join(anchors)+'</div>'

    crumbs=[('Home',site)]
    if (root/'locations/copy.md').exists() or (root/'locations/index.html').exists():
        crumbs.append(('Locations',site+'locations/'))
    trail=' / '.join(f'<a href="../{href[len(site):]}">{name}</a>' for name,href in crumbs)
    crumbs.append(('United States',url))
    title,body,_=blocks[0]
    band('workshop',f'''<div><nav aria-label="Breadcrumb">{trail} / <span aria-current="page">United States</span></nav>
        {heading(title,'Precise moves.',escape(eye),1)}{prose(body[:-1])}
        {links(body[-1])}</div>
        <img src="kitchen.svg" width="760" height="660" alt="Miniature kitchen, tape measure and an open appointment book." fetchpriority="high">''',attributes='data-hero')

    title,body,items=blocks[1]
    requests,answers,slots=[],[],[]
    for i,((name,quote,*answer),slot) in enumerate(zip(items,['Service list','Coverage note','Friday callback'],strict=True)):
        requests.append(f'''<div class="request">
            <button type="button" hidden aria-pressed="false" aria-describedby="quote-{i}" aria-controls="reply-{i}">{escape(name)}</button>
            <strong>{escape(name)}</strong><p id="quote-{i}">{rich(quote)}</p></div>''')
        slots.append(f'<span>{slot}</span>')
        answers.append(f'''<article id="reply-{i}"><h3>{escape(name)} → {slot}</h3>{prose(answer)}</article>''')
    band('estimate-desk',f'''<div class="desk-lead"><div>{heading(title,'One opening on Friday.')}<em>{escape(body[0].strip('*'))}</em></div>
        <div>{prose(body[1:2])}<p hidden class="pick-request">{escape(body[2])}</p></div></div>
        <div class="dispatch"><div class="requests">{''.join(requests)}</div>
        <div class="ledger"><div class="slots" aria-hidden="true">{''.join(slots)}<i></i></div>
        <div class="sheet"><p class="pending">Friday estimate · Unconfirmed</p>
        <div class="waiting" hidden><div aria-hidden="true">FRI</div>Choose a request to see where it goes.</div>
        {''.join(answers)}</div></div></div><span class="announcement" role="status" aria-live="polite"></span>''',layout='')

    title,body,_=blocks[2]
    labels,_,*values=[list(map(str.strip,line.strip('|').split('|'))) for line in body[2].splitlines()]
    heads=''.join(f'<th scope="col">{escape(label)}</th>' for label in labels)
    cells=''.join(f'<tr><th scope="row">{escape(label)}</th><td>{a}</td><td>{b}</td></tr>' for label,a,b in values)
    band('outcomes',f'''<div>{heading(title,'spreadsheet.')}{prose(body[:1]+body[3:])}</div>
       <table><caption>{escape(body[1].strip('*'))}</caption><thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>''')

    title,_,items=blocks[3]
    services=''.join(f'<section><h3>{escape(label)}</h3>{prose(lines[:-1])}{links(lines[-1])}</section>' for label,*lines in items)
    band('us-services',heading(title,'US customers')+f'<div class="catalog">{services}</div>','cream',layout='')
    title,body,_=blocks[4]
    band('local-answer',heading(title,'a local answer.')+'<div>'+prose(body)+'</div>')
    title,_,items=blocks[5]
    teamwork=''.join(f'<section><h3>{escape(label)}</h3>{prose(lines)}</section>' for label,*lines in items)
    band('remote-team',heading(title,'India-based')+f'<div>{teamwork}</div>')
    title,body,_=blocks[6]
    band('first-project',f'<div>{heading(title,"first project")}{links(body[-1])}</div>'+numbered(body[0]),'cream')
    title,_,items=blocks[7]
    band('us-questions',heading(title,'US digital marketing')+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title,body,_=blocks[8]
    fields='''<input type="hidden" name="services" value="Help me choose">
      <label>Target market<input name="target_market" value="United States" readonly></label>
      <label>Service area or time zone (optional)<input name="target_area" maxlength="250" placeholder="For example, Pacific time"></label>
      <label>Business goal<textarea name="message" required rows="3" maxlength="4000" placeholder="What would a good inquiry look like?"></textarea></label>'''
    inquiry=re.sub(r'<fieldset>.*?(?=<p class="disclosure">)',lambda _:fields,form('contact'),flags=re.S)
    inquiry=re.sub('<label>Phone / WhatsApp.*?</label>','',inquiry)
    inquiry=inquiry.replace('Email address','Reply email').replace('Send My Message','Discuss My Project')
    band('us-plan',f'''<div>{heading(title,'next month’s calendar?')}{prose(body[:-1])}
       {links(body[-1],('','button button-ocean'))}</div><div class="paper">{inquiry}</div>''','service-review')
    seo=usa['seo']
    graph=[{'@type':'Organization','@id':site+'#organization','name':cfg['name'],'url':site},
           {'@type':'WebPage','@id':url+'#page','url':url,'name':seo['title'],'description':seo['description'],
            'publisher':{'@id':site+'#organization'},'breadcrumb':{'@id':url+'#crumbs'}},
           {'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[
              {'@type':'ListItem','position':i,'name':name,'item':href} for i,(name,href) in enumerate(crumbs,1)]}]
    schema=json.dumps({'@context':'https://schema.org','@graph':graph})
    head=f'<link rel="stylesheet" href="../../services/service.css"><link rel="stylesheet" href="usa.css"><script type="application/ld+json">{schema}</script>'
    render(slug,seo['title'],seo['description'],'\n'.join(parts),0,service=dict(key='usa',head=head,cover='kitchen.svg',scripts='<script src="desk.js"></script>'))

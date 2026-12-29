"""Australian customer journeys during and after business hours."""
from html import escape
import json
import re
from geography import locations
from markets import LINK
from service_page import accordion, heading, read_sections
from content_page import prose, rich


def build_australia(root, cfg, render, form, call, arrow):
    rows = locations(root)
    australia = next(row for row in rows if row['slug']=='australia')
    slug = australia['url'].strip('/')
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
        return '<div class="australia-links">'+''.join(anchors)+'</div>'

    crumbs=[('Home',site)]
    if cfg.get('locationsPublished') and (root/'locations/index.html').is_file():
        crumbs.append(('Locations',site+'locations/'))
    trail=' / '.join(f'<a href="../{href[len(site):]}">{name}</a>' for name,href in crumbs)
    crumbs.append(('Australia',url))
    title,body,_=blocks[0]
    band('verandah',f'''<div><nav aria-label="Breadcrumb">{trail} / <span aria-current="page">Australia</span></nav>
        {heading(title,'clock off.',escape(eye),1)}{prose(body[:-1])}
        {links(body[-1])}</div>
        <img src="street.svg" width="800" height="650" alt="A terrier waits by the gate as a golden grooming van pulls up beside a gum tree." fetchpriority="high">''',attributes='data-hero')

    title,body,items=blocks[1]
    controls,stories=[],[]
    for key,(label,query,*lines,action) in zip(('morning','afternoon','evening'),items,strict=True):
        time,name=label.split(' · ')
        controls.append(f'<button type="button" aria-controls="{key}" aria-pressed="false">{escape(time)}</button>')
        text=prose(lines)
        if key=='evening':
            split=lines.index('#### Next morning')
            text=prose(lines[:split])+f'<details><summary>Next morning</summary>{prose(lines[split+1:])}</details>'
        stories.append(f'''<article id="{key}"><h3>{escape(label)}</h3>
        <blockquote>{rich(query)}</blockquote>{text}{links(action)}</article>''')
    street=(folder/'street.svg').read_text()
    band('day-in-business',f'''<div class="day-lead"><div>{heading(title,'answer the phone?')}
        <em>{escape(body[0].strip('*'))}</em></div><div>{prose(body[1:2])}<p hidden>{escape(body[2])}</p></div></div>
        <div class="day-book"><div class="suburb">{street}</div>
        <div class="diary"><div role="group" aria-label="Brisbane local time" hidden>{''.join(controls)}</div>
        <span role="status" aria-live="polite"></span>{''.join(stories)}</div></div>''',layout='')

    title,body,_=blocks[2]
    labels,_,*values=[list(map(str.strip,line.strip('|').split('|'))) for line in body[2].splitlines()]
    heads=''.join(f'<th scope="col">{escape(label)}</th>' for label in labels)
    cells=''.join(f'<tr><th scope="row">{escape(label)}</th><td>{escape(a)}</td><td>{escape(b)}</td></tr>' for label,a,b in values)
    band('after-hours',f'''<div>{heading(title,'after hours?')}{prose(body[:1]+body[3:])}</div>
        <table><caption>{escape(body[1].strip('*'))}</caption><thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>''')

    title,_,items=blocks[3]
    services=[]
    for i,(name,*lines) in enumerate(items,1):
        action=links(lines.pop()) if lines[-1].startswith('[') else ''
        services.append(f'<section><span aria-hidden="true">0{i}</span><h3>{escape(name)}</h3>{prose(lines)}{action}</section>')
    band('au-services',heading(title,'service businesses')+'<div class="run-sheet">'+''.join(services)+'</div>','cream',layout='')
    title,body,_=blocks[4]
    band('dispatch-time',f'''<div>{heading(title,'time zone')}{prose(body[:3])}</div>
        <div><div class="promises">{prose(body[3:5])}</div>{prose(body[5:-1])}{links(body[-1])}</div>''')
    title,body,_=blocks[5]
    band('consultations',f'<div>{heading(title,"three meetings?")}{links(body[-1])}</div><div>{prose(body[:-1])}</div>')
    title,body,_=blocks[6]
    points=''.join(f'<li>{rich(line.removeprefix("- "))}</li>' for line in body[2].splitlines())
    band('working-remotely',f'''<div>{heading(title,'from Australia')}{prose(body[:1])}</div>
        <div>{prose(body[1:2])}<ul>{points}</ul>{prose(body[3:-1])}{links(body[-1])}</div>''','cream')
    title,_,items=blocks[7]
    band('australia-questions',heading(title,'in Australia')+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title,body,_=blocks[8]
    fields='''<input type="hidden" name="services" value="Help me choose">
      <label>Target market<input name="target_market" value="Australia" readonly></label>
      <label>Service area (optional)<input name="target_area" maxlength="250" placeholder="Suburbs, states or Australia-wide"></label>
      <label>Preferred contact hours and time zone (optional)<input name="contact_hours" maxlength="160" placeholder="For example, 9 am to noon Brisbane time"></label>
      <label>Business goal<textarea name="message" required rows="3" maxlength="4000" placeholder="What would a good enquiry look like?"></textarea></label>'''
    enquiry=re.sub(r'<fieldset>.*?(?=<p class="disclosure">)',lambda _:fields,form('contact'),flags=re.S)
    enquiry=re.sub('<label>Phone / WhatsApp.*?</label>','',enquiry)
    enquiry=enquiry.replace('Email address','Reply email').replace('Send My Message','Discuss My Project')
    band('australia-plan',f'''<div>{heading(title,'tomorrow morning?')}{prose(body[:-1])}
       {links(body[-1],('','button button-ocean'))}</div><div class="paper">{enquiry}</div>''','service-review')
    seo=australia['seo']
    graph=[{'@type':'Organization','@id':site+'#organization','name':cfg['name'],'url':site},
           {'@type':'WebPage','@id':url+'#page','url':url,'name':seo['title'],'description':seo['description'],
            'publisher':{'@id':site+'#organization'},'breadcrumb':{'@id':url+'#crumbs'}},
           {'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[
              {'@type':'ListItem','position':i,'name':name,'item':href} for i,(name,href) in enumerate(crumbs,1)]}]
    schema=json.dumps({'@context':'https://schema.org','@graph':graph})
    head=f'<link rel="stylesheet" href="../../services/service.css"><link rel="stylesheet" href="australia.css"><script type="application/ld+json">{schema}</script>'
    render(slug,seo['title'],seo['description'],'\n'.join(parts),0,service=dict(key='australia',head=head,cover='street.svg',scripts='<script src="day.js"></script>'))

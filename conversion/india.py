"""India campaign planning page. All three examples are present in static HTML."""
from html import escape
import json
import re
from geography import locations
from markets import LINK
from service_page import accordion, heading, read_sections
from content_page import prose, rich


def build_india(root, cfg, render, form, call, arrow):
    rows = locations(root)
    india = next(row for row in rows if row['slug']=='india')
    slug = india['url'].strip('/')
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
        return '<div class="india-links">'+''.join(anchors)+'</div>'

    crumbs=[('Home',site)]
    if (root/'locations/copy.md').exists() or (root/'locations/index.html').exists():
        crumbs.append(('Locations',site+'locations/'))
    trail=' / '.join(f'<a href="../{href[len(site):]}">{name}</a>' for name,href in crumbs)
    crumbs.append(('India',url))
    title,body,_=blocks[0]
    band('design-school',f'''<div><nav aria-label="Breadcrumb">{trail} / <span aria-current="page">India</span></nav>
      {heading(title,'where your customers are',escape(eye),1)}{prose(body[:-1])}
      {links(body[-1],('button button-gold','text-link'))}</div>
      <div class="studio-view"><img src="../assets/cloud.webp" width="160" height="80" alt="">
      <img src="studio.svg" width="700" height="540" fetchpriority="high" alt="A small classroom and a golden pencil resting on a sketchbook."></div>''',attributes='data-hero')
    title,body,_=blocks[1]
    band('conversations',heading(title,'different conversations.')+'<div>'+prose(body)+'</div>','cream')
    title,body,items=blocks[2]
    buttons,examples=[],[]
    for state,(label,ad,reason,destination,measure) in zip(('city','region','online'),items,strict=True):
        button=label.split(' · ')[0]
        buttons.append(f'<button type="button" data-scene="{state}" aria-controls="plan-{state}" aria-pressed="false">{escape(button)}</button>')
        examples.append(f'''<article data-example="{state}" id="plan-{state}"><h3>{escape(label)}</h3>
           <blockquote>{rich(ad)}</blockquote>{prose([reason,destination])}<p class="measure">{rich(measure)}</p></article>''')
    art=(folder/'studio.svg').read_text().replace('<svg ', '<svg data-interactive="" ',1)
    band('reach',f'''<div class="lab-title">{heading(title,'travel?')}<em>{escape(body[0].strip('*'))}</em>{prose(body[1:])}</div>
      <div role="group" aria-label="Campaign reach" hidden>{''.join(buttons)}</div>
      <div role="status" aria-live="polite"></div>
      <div class="lab-layout"><div class="lesson">{art}<span class="ticket">Chandigarh</span><span class="ticket">Mohali</span></div>
      <div class="plans">{''.join(examples)}</div></div>''',layout='')
    title,body,_=blocks[3]
    band('language',f'''<div>{heading(title,'say it that way?')}{prose(body[:1])}
        <div class="phrases"><p>{rich(body[1])}</p><p lang="hi-Latn">{rich(body[2])}</p></div></div><div>{prose(body[3:])}</div>''')
    title,body,_=blocks[4]
    headers,_,*figures=[line.strip('|').split('|') for line in body[2].splitlines()]
    heads=''.join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    cells=''.join(f'<tr><th scope="row">{escape(r)}</th><td>{a}</td><td>{b}</td></tr>' for r,a,b in figures)
    band('spend',f'''<div>{heading(title,'₹30,000')}{prose(body[1:2]+body[3:])}</div>
      <table><caption>{escape(body[0].strip('*'))}</caption><thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>''','cream')
    title,_,items=blocks[5]
    offers=''.join(f'<section><h3>{escape(q)}</h3><div>{prose(lines[:-1])}{links(lines[-1])}</div></section>' for q,*lines in items)
    band('india-services',heading(title,'businesses in India')+offers,layout='')
    title,body,_=blocks[6]
    region=prose(body)
    for row in rows:
        if row['parent']=='india' and row['published']:
            name=escape(row['name'])
            region=region.replace(name,f'<a href="..{row["url"]}">{name}</a>',1)
    band('neighbourhoods',heading(title,'one neighbourhood')+'<div>'+region+'</div>')
    title,body,_=blocks[7]
    band('working',f'<div>{heading(title,"Digital Hope Media")}{links(body[-1])}</div><div>{prose(body[:-1])}</div>','cream')
    title,_,items=blocks[8]
    band('india-questions',heading(title,'marketing in India')+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title,body,_=blocks[9]
    fields='''<input type="hidden" name="services" value="Help me choose">
      <label>Target market<input name="target_market" value="India" readonly></label>
      <label>Customer areas or PIN codes (optional)<input name="target_area" maxlength="250" placeholder="Where can you serve customers?"></label>
      <label>Business goal<textarea name="message" required rows="3" maxlength="4000" placeholder="What would a good enquiry look like?"></textarea></label>'''
    enquiry=re.sub(r'<fieldset>.*?(?=<p class="disclosure">)',lambda _:fields,form('contact'),flags=re.S)
    enquiry=re.sub('<label>Phone / WhatsApp.*?</label>','',enquiry)
    enquiry=enquiry.replace('Email address','Reply email').replace('Send My Message','Discuss My Project')
    band('india-plan',f'''<div>{heading(title,'next customer')}{prose(body[:-1])}
       {links(body[-1],('','button button-ocean'))}</div><div class="paper">{enquiry}</div>''','service-review')
    seo=india['seo']
    graph=[{'@type':'Organization','@id':site+'#organization','name':cfg['name'],'url':site},
           {'@type':'WebPage','@id':url+'#page','url':url,'name':seo['title'],'description':seo['description'],
            'publisher':{'@id':site+'#organization'},'breadcrumb':{'@id':url+'#crumbs'}},
           {'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[
              {'@type':'ListItem','position':i,'name':name,'item':href} for i,(name,href) in enumerate(crumbs,1)]}]
    schema=json.dumps({'@context':'https://schema.org','@graph':graph})
    head=f'<link rel="stylesheet" href="../../services/service.css"><link rel="stylesheet" href="india.css"><script type="application/ld+json">{schema}</script>'
    render(slug,seo['title'],seo['description'],'\n'.join(parts),0,service=dict(key='india',head=head,cover='studio.svg',scripts='<script src="reach.js"></script>'))

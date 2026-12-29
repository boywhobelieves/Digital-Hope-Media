"""UAE hospitality enquiry journey."""
from html import escape
import json
import re
from geography import locations
from markets import LINK
from service_page import accordion, heading, read_sections
from content_page import prose, rich


def build_uae(root, cfg, render, form, call, arrow):
    rows = locations(root)
    uae = next(row for row in rows if row['slug']=='uae')
    slug = uae['url'].strip('/')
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
        return '<div class="uae-links">'+''.join(anchors)+'</div>'

    crumbs=[('Home',site)]
    if (root/'locations/index.html').is_file():
        crumbs.append(('Locations',site+'locations/'))
    trail=' / '.join(f'<a href="../{href[len(site):]}">{name}</a>' for name,href in crumbs)
    crumbs.append(('United Arab Emirates',url))
    title,body,_=blocks[0]
    band('waterfront',f'''<div><nav aria-label="Breadcrumb">{trail} / <span aria-current="page">United Arab Emirates</span></nav>
        {heading(title,'first conversation.',escape(eye),1)}
        {prose(body[:-1])}{links(body[-1])}</div>
        <img src="terrace.svg" width="860" height="760" alt="Pendant lights above an empty table overlooking the waterfront at dusk." fetchpriority="high">''',attributes='data-hero')

    def table_rows(text):
        labels,_,*rows=[list(map(str.strip,line.strip('|').split('|'))) for line in text.splitlines()]
        return labels,rows

    title,body,items=blocks[1]
    ad,page,reply=items
    labels,groups=table_rows(page[3])
    buttons,radios,prices,replies=[],[],[],[]
    for key,item in zip(('ad','page','reply'),items,strict=True):
        label=item[0].split(' · ')[0]
        buttons.append(f'<button type="button" aria-controls="venue-{key}" aria-pressed="false">{escape(label)}</button>')
    for i,(party,space,price) in enumerate(groups):
        count=int(party.split()[0])
        selected=' checked' if count==18 else ''
        radios.append(f'<label><input type="radio" name="guests" value="{count}"{selected}><span>{count}</span></label>')
        message=reply[2].replace('for 18 ',f'for {count} ')
        if count>20:
            message=message.replace('Is the Waterfront Room available?', 'Do you have a larger space available?')
            detail='Larger space needed · Quote on request'
        else:
            assert price==f'AED {220*count:,}'
            detail=f'{labels[2]} · {price}'
        prices.append(f'<div data-party="{count}"><strong>{party} · {space}</strong><br>{detail}</div>')
        replies.append(f'<div data-party="{count}">{prose([reply[1],message,reply[3+2*i],reply[4+2*i]])}</div>')
    scene=(folder/'terrace.svg').read_text()
    band('table-demo',f'''<div class="venue-intro"><div>{heading(title,'after the tap?')}
        <em>{escape(body[0].strip('*'))}</em></div>{prose(body[1:])}</div>
        <div class="dining"><div class="dining-model"><div class="view">{scene}</div></div>
        <div class="venue-copy"><div class="choices-dining" hidden>
        <div role="group" aria-label="Enquiry stage">{''.join(buttons)}</div>
        <fieldset><legend>Guests</legend>{''.join(radios)}</fieldset></div>
        <span role="status" aria-live="polite"></span>
        <div class="scenes">
          <article id="venue-ad"><h3>{escape(ad[0])}</h3>{prose(ad[1:])}</article>
          <article id="venue-page"><h3>{escape(page[0])}</h3>{prose(page[1:3])}
          <div class="price-slip">{''.join(prices)}</div>{prose(page[4:])}</article>
          <article id="venue-reply"><h3>{escape(reply[0])}</h3>
          <div class="correspondence">{''.join(replies)}</div>{prose(reply[-1:])}</article>
        </div></div></div>''',layout='')

    title,body,_=blocks[2]
    labels,values=table_rows(body[3])
    heads=''.join(f'<th scope="col">{escape(label)}</th>' for label in labels)
    cells=''.join(f'<tr><th scope="row">{escape(label)}</th><td>{escape(a)}</td><td>{escape(b)}</td></tr>' for label,a,b in values)
    band('dinners',f'''<div>{heading(title,'Did the table fill?')}{prose(body[:2]+body[4:])}</div>
        <table><caption>{escape(body[2].strip('*'))}</caption><thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>''')

    title,_,items=blocks[3]
    offers=''.join(f'<section><h3>{escape(name)}</h3>{prose(lines[:-1])}{links(lines[-1])}</section>' for name,*lines in items[:-1])
    band('uae-services',heading(title,'in the UAE')+f'<div class="venue-services">{offers}</div>','cream',layout='')
    name,*lines=items[-1]
    band('trade-buyers',f'<div>{heading(name,"trade enquiries",level=3)}{links(lines[-1])}</div><div>{prose(lines[:-1])}</div>')
    title,body,_=blocks[4]
    band('language-handoff',heading(title,'language of the ad?')+'<div>'+prose(body)+'</div>')
    title,body,_=blocks[5]
    steps=''.join(f'<li>{rich(line.removeprefix("- "))}</li>' for line in body[1].splitlines())
    band('seasonal',f'<div>{heading(title,"seasonal campaign?")}{prose(body[:1])}</div><ul>{steps}</ul>','cream')
    title,body,_=blocks[6]
    band('uae-team',f'<div>{heading(title,"from the UAE")}{links(body[-1])}</div><div>{prose(body[:-1])}</div>')
    title,_,items=blocks[7]
    band('uae-questions',heading(title,'in the UAE')+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title,body,_=blocks[8]
    fields='''<input type="hidden" name="services" value="Help me choose">
      <label>Target market<input name="target_market" value="United Arab Emirates" readonly></label>
      <label>Service area (optional)<input name="target_area" maxlength="250" placeholder="Where can you serve customers?"></label>
      <label>Business goal<textarea name="message" required rows="3" maxlength="4000" placeholder="What would a good enquiry look like?"></textarea></label>'''
    enquiry=re.sub(r'<fieldset>.*?(?=<p class="disclosure">)',lambda _:fields,form('contact'),flags=re.S)
    enquiry=re.sub('<label>Phone / WhatsApp.*?</label>','',enquiry)
    enquiry=enquiry.replace('Email address','Reply email').replace('Send My Message','Discuss My Project')
    band('uae-plan',f'''<div>{heading(title,'next customer')}{prose(body[:-1])}
       {links(body[-1],('','button button-ocean'))}</div><div class="paper">{enquiry}</div>''','service-review')
    seo=uae['seo']
    graph=[{'@type':'Organization','@id':site+'#organization','name':cfg['name'],'url':site},
           {'@type':'WebPage','@id':url+'#page','url':url,'name':seo['title'],'description':seo['description'],
            'publisher':{'@id':site+'#organization'},'breadcrumb':{'@id':url+'#crumbs'}},
           {'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[
              {'@type':'ListItem','position':i,'name':name,'item':href} for i,(name,href) in enumerate(crumbs,1)]}]
    schema=json.dumps({'@context':'https://schema.org','@graph':graph})
    head=f'<link rel="stylesheet" href="../../services/service.css"><link rel="stylesheet" href="uae.css"><script type="application/ld+json">{schema}</script>'
    render(slug,seo['title'],seo['description'],'\n'.join(parts),0,service=dict(key='uae',head=head,cover='terrace.svg',scripts='<script src="dining.js"></script>'))

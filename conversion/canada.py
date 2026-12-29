"""Canadian customer journeys and bilingual pickup samples."""
from html import escape
import json
import re
from geography import locations
from markets import LINK
from service_page import accordion, heading, read_sections
from content_page import prose, rich


def build_canada(root, cfg, render, form, call, arrow):
    rows = locations(root)
    canada = next(row for row in rows if row['slug']=='canada')
    slug = canada['url'].strip('/')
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
        return '<div class="canada-links">'+''.join(anchors)+'</div>'

    crumbs=[('Home',site)]
    if (root/'locations/index.html').is_file():
        crumbs.append(('Locations',site+'locations/'))
    trail=' / '.join(f'<a href="../{href[len(site):]}">{name}</a>' for name,href in crumbs)
    crumbs.append(('Canada',url))
    title,body,_=blocks[0]
    band('trailhead',f'''<div><nav aria-label="Breadcrumb">{trail} / <span aria-current="page">Canada</span></nav>
        {heading(title,'Shared ambitions.',escape(eye),1)}
        <div class="ca-voices"><p lang="en-CA"><strong>English</strong> {escape(body[0])}</p><p lang="fr-CA"><strong>Français</strong> {escape(body[1])}</p></div>
        {prose(body[2:-1])}{links(body[-1])}</div>
        <img src="trail.svg" width="740" height="670" alt="Golden snowshoes with deep teal straps and a paper reservation tag above a folded trail map." fetchpriority="high">''',attributes='data-hero')

    title,body,items=blocks[1]
    controls,examples=[],[]
    for key,(label,en,fr,note) in zip(('search','reservation','pickup'),items,strict=True):
        name=label.split(' · ')[0]
        controls.append(f'<button type="button" aria-controls="sample-{key}" aria-pressed="false">{escape(name)}</button>')
        examples.append(f'''<article id="sample-{key}"><h3>{escape(label)}</h3>
            <blockquote lang="en-CA">{rich(en)}</blockquote>
            <blockquote lang="fr-CA">{rich(fr)}</blockquote><p>{escape(note)}</p></article>''')
    shop=(folder/'shop.svg').read_text()
    band('pickup-demo',f'''<div class="shop-intro">{heading(title,'two languages?')}
        <em>{escape(body[0].strip('*'))}</em>{prose(body[1:2])}<p hidden>{escape(body[2])}</p></div>
        <div class="shop-tools" hidden><div role="group" aria-label="Order stage" class="steps">{''.join(controls)}</div>
        <div role="group" aria-labelledby="sample-language" class="languages"><span id="sample-language">Sample language</span>
        <button type="button" lang="en-CA" aria-pressed="false">English</button>
        <button type="button" lang="fr-CA" aria-pressed="false">Français</button></div></div>
        <span role="status" aria-live="polite"></span><div class="outfitter"><div class="storefront">{shop}</div>
        <div class="order-notes">{''.join(examples)}</div></div>''',layout='')
    title,body,_=blocks[2]
    band('handoffs',heading(title,'start over?')+'<div>'+prose(body)+'</div>')
    title,_,items=blocks[3]
    offers=''.join(f'<section><h3>{escape(name)}</h3>{prose(lines[:-1])}{links(lines[-1])}</section>' for name,*lines in items)
    band('ca-services',heading(title,'one customer decision')+f'<div class="trail-list">{offers}</div>','cream',layout='')
    title,body,_=blocks[4]
    options=''.join(f'<li>{rich(line.removeprefix("- "))}</li>' for line in body[2].splitlines())
    band('sold-out',f'<div>{heading(title,"Saturday")}{prose(body[:2])}</div><div><ul>{options}</ul>{prose(body[3:])}</div>')
    title,body,_=blocks[5]
    band('selling-services',f'<div>{heading(title,"across Canada?")}{links(body[-1])}</div><div>{prose(body[:-1])}</div>')
    title,body,_=blocks[6]
    labels,_,*values=[list(map(str.strip,line.strip('|').split('|'))) for line in body[0].splitlines()]
    heads=''.join(f'<th scope="col">{escape(label)}</th>' for label in labels)
    cells=''.join(f'<tr><th scope="row">{escape(label)}</th><td>{escape(a)}</td><td>{escape(b)}</td></tr>' for label,a,b in values)
    band('outcomes',f'''{heading(title,'measure?')}<table aria-label="Business goals, first signals and outcomes">
       <thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>{prose(body[1:])}''',layout='')
    title,body,_=blocks[7]
    band('ca-team',f'<div>{heading(title,"from Canada")}{links(body[-1])}</div><div>{prose(body[:-1])}</div>','cream')
    title,_,items=blocks[8]
    band('canada-questions',heading(title,'in Canada')+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title,body,_=blocks[9]
    fields='''<input type="hidden" name="services" value="Help me choose">
      <label>Target market<input name="target_market" value="Canada" readonly></label>
      <label>Target region (optional)<input name="target_area" maxlength="250" placeholder="Province, city or Canada-wide"></label>
      <label>Campaign language preference (optional)<select name="campaign_language">
      <option value="">Choose a preference</option><option>English</option><option>French</option>
      <option>English and French</option><option>Other</option><option>Help me decide</option></select></label>
      <label>Business goal<textarea name="message" required rows="3" maxlength="4000" placeholder="What would a good enquiry look like?"></textarea></label>'''
    enquiry=re.sub(r'<fieldset>.*?(?=<p class="disclosure">)',lambda _:fields,form('contact'),flags=re.S)
    enquiry=re.sub('<label>Phone / WhatsApp.*?</label>','',enquiry)
    enquiry=enquiry.replace('Email address','Reply email').replace('Send My Message','Discuss My Project')
    band('canada-plan',f'''<div>{heading(title,'every language?')}{prose(body[:-1])}
       {links(body[-1],('','button button-ocean'))}</div><div class="paper">{enquiry}</div>''','service-review')
    seo=canada['seo']
    graph=[{'@type':'Organization','@id':site+'#organization','name':cfg['name'],'url':site},
           {'@type':'WebPage','@id':url+'#page','url':url,'name':seo['title'],'description':seo['description'],
            'publisher':{'@id':site+'#organization'},'breadcrumb':{'@id':url+'#crumbs'}},
           {'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[
              {'@type':'ListItem','position':i,'name':name,'item':href} for i,(name,href) in enumerate(crumbs,1)]}]
    schema=json.dumps({'@context':'https://schema.org','@graph':graph})
    head=f'<link rel="stylesheet" href="../../services/service.css"><link rel="stylesheet" href="canada.css"><script type="application/ld+json">{schema}</script>'
    render(slug,seo['title'],seo['description'],'\n'.join(parts),0,service=dict(key='canada',head=head,cover='trail.svg',scripts='<script src="shop.js"></script>'))

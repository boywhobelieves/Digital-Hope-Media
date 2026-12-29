"""UK retail, gifting and wholesale journeys."""
from html import escape
import json
import re
from geography import locations
from markets import LINK
from service_page import accordion, heading, read_sections
from content_page import prose, rich


def build_uk(root, cfg, render, form, call, arrow):
    rows = locations(root)
    uk = next(row for row in rows if row['slug']=='uk')
    slug = uk['url'].strip('/')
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
        return '<div class="uk-links">'+''.join(anchors)+'</div>'

    crumbs=[('Home',site)]
    if (root/'locations/copy.md').exists() or (root/'locations/index.html').exists():
        crumbs.append(('Locations',site+'locations/'))
    trail=' / '.join(f'<a href="../{href[len(site):]}">{name}</a>' for name,href in crumbs)
    crumbs.append(('United Kingdom',url))
    title,body,_=blocks[0]
    band('high-street',f'''<div><nav aria-label="Breadcrumb">{trail} / <span aria-current="page">United Kingdom</span></nav>
        {heading(title,'shopping basket.',escape(eye),1)}{prose(body[:-1])}
        {links(body[-1],('button button-gold','text-link'))}</div>
        <img src="shop.svg" width="720" height="640" alt="A golden biscuit tin in a shop window under a striped awning." fetchpriority="high">''',attributes='data-hero')

    title,body,items=blocks[1]
    controls,stories=[],[]
    for key,(name,query,context,details,action,measure) in zip(('collect','gift','trade'),items,strict=True):
        controls.append(f'<button type="button" aria-controls="{key}" aria-pressed="false">{escape(name)}</button>')
        stories.append(f'''<article id="{key}"><div><h3>{escape(name)}</h3><blockquote>{rich(query)}</blockquote>
        <p class="example">{rich(action)}</p></div><div>{prose([context,details,measure])}</div></article>''')
    street=(folder/'street.svg').read_text()
    band('biscuit-tin',f'''<div class="intro">{heading(title,'lemon biscuits?')}
        <em>{escape(body[0].strip('*'))}</em>{prose(body[1:])}</div>
        <div role="group" aria-label="Choose a customer journey" hidden>{''.join(controls)}</div>
        <div class="street">{street}</div><div role="status" aria-live="polite"></div>
        <div class="buyer-stories">{''.join(stories)}</div>''',layout='')

    title,body,_=blocks[2]
    labels,_,*values=[list(map(str.strip,line.strip('|').split('|'))) for line in body[1].splitlines()]
    heads=''.join(f'<th scope="col">{escape(label)}</th>' for label in labels)
    cells=''.join(f'<tr><th scope="row">{escape(label)}</th><td>{escape(a)}</td><td>{escape(b)}</td></tr>' for label,a,b in values)
    band('search-paths',f'''{heading(title,'Different search results.')}
       <table><caption>{escape(body[0])}</caption><thead><tr>{heads}</tr></thead><tbody>{cells}</tbody></table>
       {prose(body[2:])}''',layout='')

    title,body,_=blocks[3]
    band('stock',f'''<div>{heading(title,'£500')}{prose(body[:2])}</div>
        <div>{prose(body[2:-1])}<em>{escape(body[-1].strip('*'))}</em></div>''','cream')
    title,_,items=blocks[4]
    services=''.join(f'<section><h3>{escape(label)}</h3><div>{prose(lines[:-1])}{links(lines[-1])}</div></section>' for label,*lines in items)
    band('uk-services',heading(title,'retailers and wholesalers')+services,layout='')
    title,body,_=blocks[5]
    band('expertise',f'<div>{heading(title,"expertise")}{links(body[-1])}</div><div>{prose(body[:-1])}</div>')
    title,body,_=blocks[6]
    band('partnership',heading(title,'from the UK')+'<div>'+prose(body)+'</div>','cream')
    title,_,items=blocks[7]
    band('uk-questions',heading(title,'UK marketing')+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title,body,_=blocks[8]
    fields='''<input type="hidden" name="services" value="Help me choose">
      <label>Target market<input name="target_market" value="United Kingdom" readonly></label>
      <label>Business type (optional)<select name="business_type"><option value="">Select a business type</option>
        <option>Retail shop</option><option>Online shop</option><option>Wholesale or distribution</option>
        <option>Professional services</option><option>Other</option></select></label>
      <label>Business goal<textarea name="message" required rows="3" maxlength="4000" placeholder="What would a good enquiry look like?"></textarea></label>'''
    enquiry=re.sub(r'<fieldset>.*?(?=<p class="disclosure">)',lambda _:fields,form('contact'),flags=re.S)
    enquiry=re.sub('<label>Phone / WhatsApp.*?</label>','',enquiry)
    enquiry=enquiry.replace('Email address','Reply email').replace('Send My Message','Discuss My Project')
    band('uk-plan',f'''<div>{heading(title,'more often?')}{prose(body[:-1])}
       {links(body[-1],('','button button-ocean'))}</div><div class="paper">{enquiry}</div>''','service-review')
    seo=uk['seo']
    graph=[{'@type':'Organization','@id':site+'#organization','name':cfg['name'],'url':site},
           {'@type':'WebPage','@id':url+'#page','url':url,'name':seo['title'],'description':seo['description'],
            'publisher':{'@id':site+'#organization'},'breadcrumb':{'@id':url+'#crumbs'}},
           {'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[
              {'@type':'ListItem','position':i,'name':name,'item':href} for i,(name,href) in enumerate(crumbs,1)]}]
    schema=json.dumps({'@context':'https://schema.org','@graph':graph})
    head=f'<link rel="stylesheet" href="../../services/service.css"><link rel="stylesheet" href="uk.css"><script type="application/ld+json">{schema}</script>'
    render(slug,seo['title'],seo['description'],'\n'.join(parts),0,service=dict(key='uk',head=head,cover='shop.svg',scripts='<script src="street.js"></script>'))

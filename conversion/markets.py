"""Single location directory. Regional publication is controlled by geography.py."""
from html import escape
import json
import re
from geography import destination, flag, locations
from service_page import accordion, heading, read_sections
from content_page import prose, rich

LINK = re.compile(r'\[([^]]+)\]\(([^)]+)\)')


def globe():
    return '''<div class="flight" aria-hidden="true">
      <img class="cloud distant" src="../assets/cloud.webp" alt="">
      <div class="atlas-ball">
        <img width="820" height="820" src="earth.webp" alt="">
        <canvas width="820" height="820" hidden></canvas>
      </div>
      <img id="coast" hidden src="land.png" alt="">
      <svg class="airway" viewBox="0 0 620 590">
        <defs><linearGradient id="flight-gold" x2="0.5" y2="1">
          <stop stop-color="#fff9bf"/><stop offset=".45" stop-color="#ffd353"/><stop offset="1" stop-color="#ff990c"/>
        </linearGradient></defs>
        <path class="trail" d="M108 286Q-6 386 83 411C210 451 601 257 565 151Q556 130 518 137"/>
        <path class="trail faint" d="M101 173Q-1 248 171 353T554 439"/>
        <g transform="translate(486 222) rotate(-32)">
          <g class="plane">
            <path fill="url(#flight-gold)" d="M-69-37L70 0 -69 36 -43 0Z"/>
            <path fill="#ce7310" d="M-43 0L70 0 -32 14 -42 38Z"/>
            <path fill="#ffbc23" d="M-42 38L-32 14 -14 19Z"/>
            <path fill="#fff2a0" d="M-69-37L70 0 -46 -5Z"/>
          </g>
        </g>
      </svg>
      <img class="cloud bank" src="../assets/cloud.webp" alt="">
      <img class="cloud near" src="../assets/cloud.webp" alt="">
    </div>'''


def build_markets(root,cfg,render,form,call,arrow):
    rows = [r for r in locations(root) if not r['parent'] and r['navigation']]
    eye, sections = read_sections((root/'locations/copy.md').read_text())
    site = cfg['site']
    url = site+'locations/'
    title = 'Digital Marketing Services by Country | Digital Hope Media'
    desc = 'Explore digital marketing for India, the US, the UK, Australia, Canada and the UAE. Tell us where your customers are and plan your first campaign.'
    def anchor(name,path,style='text-link',attributes=''):
        if path==cfg['booking']:
            return call(name)
        if path.startswith('/'):
            if not (root/path.strip('/')/'index.html').is_file():
                raise ValueError(path)
            path='..'+path
        if path.startswith('https:'):
            attributes='target="_blank" rel="noopener noreferrer"'
        return f'<a class="{style}" href="{escape(path)}" {attributes}>{escape(name)}{arrow}</a>'

    def flag_image(row):
        return f'<img src="../assets/flags/{flag(row)}.svg" alt="" width="32" height="24">'

    intro,body,_=sections[0]
    markets,guide,items=sections[1]
    links=[]
    entries=[]
    for row,(country,prompt,p1,p2,cta),reference in zip(rows,items,LINK.findall(guide[1]),strict=True):
        key=row['section']
        if (country,'#'+key)!=reference or country!=row['name']:
            raise ValueError(country)
        name=escape(country)
        centre=','.join(map(str,row['centre']))
        links.append(f'<a href="#{key}" data-centre="{centre}">{flag_image(row)}{name}{arrow}</a>')
        actions=anchor(*LINK.fullmatch(cta).groups(),attributes=f'data-market="{name}"')
        if row['published'] or row.get('preview'):
            label={'united-arab-emirates':'Explore UAE marketing','canada':'Explore Canadian marketing','australia':'Explore Australian marketing','india':'Explore India','united-states':'Explore US marketing','united-kingdom':'Explore UK marketing'}
            actions+=anchor(label.get(key,'Explore '+country+' services'),destination(row))
        entries.append(f'''<article id="{key}" tabindex="-1">
          <div><h3>{flag_image(row)}{name}</h3><p>{rich(prompt)}</p></div>
          <div>{prose([p1,p2])}<div class="routes">{actions}</div></div>
        </article>''')
    parts=[f'''<section class="band" id="travel" data-hero><div class="wrap">
      <div class="travel-copy"><nav aria-label="Breadcrumb"><a href="../">Home</a> / <span aria-current="page">Locations</span></nav>
      {heading(intro,'travel far',escape(eye),1)}{prose(body[:-1])}
      <div class="buttons">{''.join(anchor(*pair,'button button-cream') for pair in LINK.findall(body[-1]))}</div></div>
      <div id="markets" tabindex="-1">{heading(markets)}{prose(guide[:1])}
        <nav aria-label="Target markets">{''.join(links)}</nav></div>
      {globe()}</div></section>
      <div class="wrap market-list">{''.join(entries)}</div>''']
    theme,body,items=sections[2]
    questions=''.join(f'<section><h3>{escape(q)}</h3>{prose([a])}{anchor(*LINK.fullmatch(link).groups())}</section>' for q,a,link in items)
    parts.append(f'''<section class="block band cream" id="adapt"><div class="wrap">
       <div class="split-view">{heading(theme,'Different questions.')}<div>{prose(body)}</div></div>
       <div class="adapt-steps">{questions}</div></div></section>''')
    theme,body,_=sections[3]
    parts.append(f'''<section class="block band" id="time-zone"><div class="wrap split-view">
        <div><img loading="lazy" src="../assets/dhm-art-2.webp" alt="" width="130" height="130">
        {heading(theme,'time zone?')}</div><div>{prose(body)}</div></div></section>''')
    theme,_,items=sections[4]
    parts.append(f'''<section class="block band answers"><div class="wrap split-view">
        {heading(theme,'across locations')}{accordion([(q,prose(a)) for q,*a in items],'faq-list')}</div></section>''')
    theme,body,_=sections[5]
    options=''.join(f'<option>{escape(row["name"])}</option>' for row in rows)
    fields=f'''<input type="hidden" name="services" value="Help me choose">
      <label>Target market<select required name="target_market"><option value="">Where are your customers?</option>
        {options}<option>Another market / still deciding</option></select></label>
      <span id="market-choice" aria-live="polite" aria-atomic="true"></span>
      <label>Your goal<textarea name="message" required rows="3" maxlength="4000" placeholder="What would you like to achieve in this market?"></textarea></label>'''
    enquiry=re.sub(r'<fieldset>.*?(?=<p class="disclosure">)',lambda _:fields,form('contact'),flags=re.S)
    enquiry=re.sub('<label>Phone / WhatsApp.*?</label>','',enquiry)
    enquiry=enquiry.replace('Email address','Reply email').replace('Send My Message','Discuss My Project')
    parts.append(f'''<section class="block band service-review" id="discuss-market" tabindex="-1">
      <div class="wrap split-view"><div>{heading(theme,'next enquiry')}{prose(body[:-1])}
        <div class="buttons">{''.join(anchor(*pair,'button button-ocean') for pair in LINK.findall(body[-1]))}</div>
        {anchor('Contact Us','/contact-us/')}</div><div class="paper">{enquiry}</div></div></section>''')
    org=site+'#organization'
    graph=[{'@type':'Organization','@id':org,'name':cfg['name'],'url':site},
           {'@type':'CollectionPage','@id':url+'#page','name':title,'description':desc,'url':url,
            'publisher':{'@id':org},'breadcrumb':{'@id':url+'#crumbs'}},
           {'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[
               {'@type':'ListItem','position':1,'name':'Home','item':site},
               {'@type':'ListItem','position':2,'name':'Locations','item':url}]}]
    schema=json.dumps({'@context':'https://schema.org','@graph':graph})
    head=f'<link rel="stylesheet" href="../services/service.css"><link rel="stylesheet" href="travel.css"><script type="application/ld+json">{schema}</script>'
    render('locations',title,desc,'\n'.join(parts),0,service=dict(key='locations',head=head,cover='earth.webp',scripts='<script src="globe.js"></script>'))

"""Render the service directory and its progressively enhanced guide."""
import json
import re
from html import escape
from service_page import accordion, heading, read_sections
from content_page import prose, numbered, rich

WORLDS = dict(seo='SEO', paid='Paid Ads', social='Social', content='Content',
              email='Email', websites='Websites', branding='Branding', cro='CRO')
LINK = re.compile(r'\[([^]]+)\]\(([^)]+)\)')


def model(key):
    return f'''<svg class="mini-model" aria-hidden="true" viewBox="0 0 120 110">
      <use href="#little-island"/><use href="#model-{key}"/></svg>'''


def orbit():
    links = ''.join(f'<a href="#{key}">{model(key)}<span>{label}</span></a>'
                    for key,label in WORLDS.items())
    return f'''<nav class="solar" aria-label="Service categories">
      <svg aria-hidden="true" viewBox="0 0 700 610" class="sun-map">
        <g fill="none" stroke="#fffdf4" stroke-width="3">
          <ellipse cx="350" cy="305" rx="300" ry="236" transform="rotate(-15 350 305)"/>
          <ellipse cx="350" cy="305" rx="225" ry="144" transform="rotate(18 350 305)"/>
        </g>
        <g fill="url(#light)"><circle cx="195" cy="107" r="11"/><circle cx="629" cy="349" r="8"/>
        <circle cx="127" cy="473" r="8"/><circle cx="454" cy="191" r="7"/>
        <circle cx="344" cy="539" r="10"/><circle cx="88" cy="240" r="6"/></g>
        <g transform="translate(350 305)" class="sun-core">
        {''.join(f'<rect transform="rotate({i*30})" x="-6" y="-113" width="12" height="27" rx="6" fill="url(#bronze)"/>' for i in range(12))}
        <circle r="74" fill="url(#light)"/></g>
      </svg>
      <img src="../assets/cloud.webp" alt=""><img src="../assets/cloud.webp" alt="">
      {links}</nav>'''


def build_overview(root,cfg,render,form,call,arrow):
    folder = root/'services'
    eye, sections = read_sections((folder/'overview.md').read_text())
    site = cfg['site']
    url = site+'services/'
    info = dict(key='services', cover=cfg['site']+'assets/dhm-art-1.webp',
                title='Digital Marketing Services | SEO, Ads & Creative | Digital Hope Media',
                description='Explore SEO, Google and Meta Ads, social media, content, email, branding, website design and CRO. Choose a starting point for your next marketing project.')
    paths = []
    def link(match,style='text-link'):
        label,path = match.groups()
        attrs = ''
        if path==cfg['booking']:
            return call(label)
        if path.startswith('/services/'):
            if not (root/path.strip('/')/'index.html').exists():
                raise ValueError(path)
            paths.append(site+path.lstrip('/'))
            path = '..'+path
        elif path=='#discuss-project':
            service = 'SEO Audit'
            attrs = f' data-interest="{service}"'
        elif path.startswith('https://wa.me/'):
            attrs = ' target="_blank" rel="noopener noreferrer"'
        icon = arrow if style else ''
        return f'<a class="{style}" href="{escape(path)}"{attrs}>{escape(label)}{icon}</a>'

    parts = [(folder/'worlds.svg').read_text()]
    def band(key,content,style='',layout='split-view',attrs=''):
        parts.append(f'<section id="{key}" class="block band {style}" {attrs}><div class="wrap {layout}">{content}</div></section>')

    title,body,_ = sections[0]
    choose,explore = LINK.finditer(body[-1])
    band('under-one-sun',f'''<div class="sun-intro">
       <nav aria-label="Breadcrumb"><a href="../">Home</a> / <span aria-current="page">Services</span></nav>
       {heading(title,'one sun',escape(eye),1)}{prose(body[:-1])}
       <div class="buttons">{link(choose,'button button-gold')}{link(explore)}</div></div>
       {orbit()}''',layout='solar-layout',attrs='data-hero')
    title,body,items = sections[1]
    answers = [(q,prose([answer])+'<div class="routes">'+''.join(link(m) for m in LINK.finditer(links))+'</div>')
               for q,answer,links in items]
    band('start-here','<div>'+heading(title,'change?')+prose(body)+'</div>'+accordion(answers,'goals'),'cream')

    title,_,pairs = sections[2]
    directory = [heading(title,'digital marketing services')]
    keys = iter(WORLDS)
    for i,(theme,*lines) in enumerate(pairs):
        columns = []
        for entry in '\n\n'.join(lines).split('#### ')[1:]:
            key = next(keys)
            name,desc,cta,*more = entry.strip().split('\n\n')
            main = link(LINK.fullmatch(cta))
            sub = []
            for line in more[0].splitlines() if more else []:
                item,detail = line[2:].split(' — ')
                anchor = link(LINK.fullmatch(item),'')
                if '#discuss-project' in item:
                    anchor = 'SEO Audit · '+anchor.replace('>SEO Audit<','>Enquire<')
                sub.append(f'<li>{anchor} — {rich(detail)}</li>')
            extra = '<ul>'+''.join(sub)+'</ul>' if sub else ''
            columns.append(f'''<article><h4 tabindex="-1" id="{key}">{model(key)}{escape(name)}</h4>
              <p>{rich(desc)}</p>{main}{extra}</article>''')
        directory.append(f'<section class="duet"><h3><span>0{i+1}</span>{escape(theme)}</h3><div>{"".join(columns)}</div></section>')
    assert len(set(paths))==15
    band('all-services',''.join(directory),layout='')

    title,body,items = sections[3]
    end = items[-1].pop()
    journey = ''.join(f'''<li><img loading="lazy" src="../assets/dhm-art-{n}.webp" alt="" width="112" height="112">
        <h3>{escape(step)}</h3>{prose(lines)}</li>''' for (step,*lines),n in zip(items,[3,2,0,1],strict=True))
    band('training',f'''<div class="split-view"><div>{heading(title,'working together')}<em>{escape(body[0].strip('*'))}</em></div>
        <div>{prose(body[1:])}</div></div><ol>{journey}</ol><p>{rich(end)}</p>''',layout='')
    title,body,_ = sections[4]
    band('priorities',heading(title,'first')+numbered(body[0]))
    title,_,items = sections[5]
    band('hub-answers',heading(title,'working with')+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title,body,_ = sections[6]
    select = ''.join(f'<option>{escape(option)}</option>' for option in cfg['hubServices']+cfg['services'][:-1])
    enquiry = re.sub(r'<fieldset>.*?</fieldset>',f'<label>Service<select name="services">{select}</select></label>',form('contact'),flags=re.S)
    enquiry = re.sub(r'<details>.*?</details>','',enquiry,flags=re.S).replace('Your message','Your goal').replace('Send My Message','Discuss My Project')
    band('discuss-project',f'''<div>{heading(title,'to us')}{prose(body[:-1])}
      <div class="buttons">{''.join(link(m,'button button-ocean') for m in LINK.finditer(body[-1]))}</div></div>
      <div class="paper">{enquiry}</div>''','service-review')
    def listing(kind,links):
        return {'@type':kind,'itemListElement':[{'@type':'ListItem','position':i,'item':href,**({'name':name} if name else {})}
            for i,(name,href) in enumerate(links,1)]}
    org = site+'#organization'
    graph = [{'@type':'Organization','@id':org,'name':cfg['name'],'url':site},
             {'@type':'CollectionPage','url':url,'name':info['title'],'publisher':{'@id':org},
              'breadcrumb':{'@id':url+'#breadcrumbs'},'mainEntity':{'@id':url+'#directory'}},
             {'@id':url+'#breadcrumbs',**listing('BreadcrumbList',[('Home',site),('Services',url)])},
             {'@id':url+'#directory',**listing('ItemList',[('',p) for p in paths])}]
    schema = json.dumps({'@context':'https://schema.org','@graph':graph})
    info['head'] = f'<link rel="stylesheet" href="service.css"><link rel="stylesheet" href="overview.css"><script type="application/ld+json">{schema}</script>'
    info['scripts'] = '<script src="overview.js"></script>'
    render('services',info['title'],info['description'],'\n'.join(parts),1,service=info)

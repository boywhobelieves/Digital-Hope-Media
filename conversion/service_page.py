"""Shared service page sections. Render approved Markdown into static HTML."""
import json
import re
from html import escape
from urllib.parse import quote


def graph(cfg, info, url):
    site = cfg['site']
    org, person = site+'#organization', site+'about-us/#ashish-mehta'
    crumbs = [('Home', site), ('Services', site+'services/')]
    if info.get('parent'):
        crumbs.append((info.get('parent_label','SEO Services'), site+info.get('parent_path','services/seo/')))
    crumbs.append((info['label'],url))
    nodes = [
        {'@type':'Organization','@id':org,'name':cfg['name'],'url':site,
         'logo':site+'assets/digital-hope-media.svg','founder':{'@id':person},
         'address':{'@type':'PostalAddress','addressLocality':'Rohtak','addressRegion':'Haryana','addressCountry':'IN'}},
        {'@type':'Person','@id':person,'name':cfg['founder'],'jobTitle':'Founder','url':site+'about-us/#founder'},
        {'@type':'Service','@id':url+'#service','name':info['label'],'serviceType':info.get('serviceType','Search engine optimisation'),
         'provider':{'@id':org},'areaServed':['India','Worldwide'],'url':url},
        {'@type':'WebPage','@id':url+'#page','url':url,'name':info['title'],'description':info['description'],
         'mainEntity':{'@id':url+'#service'},'breadcrumb':{'@id':url+'#crumbs'}},
        {'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[
            {'@type':'ListItem','position':i,'name':name,'item':href}
            for i,(name,href) in enumerate(crumbs,1)]}]
    return json.dumps({'@context':'https://schema.org','@graph':nodes},ensure_ascii=False)


def read_sections(text):
    clean = re.sub(r'<!--.*?-->', '', text, flags=re.S).strip()
    eye, *sections = re.split(r'^#{1,2} ', clean, flags=re.M)
    result = []
    for section in sections:
        lead, *items = section.strip().split('\n### ')
        title, *body = lead.strip().split('\n\n')
        result.append((title, body, [item.strip().split('\n\n') for item in items]))
    return eye.strip(), result


def art(name, cls=''):
    return f'<img class="dhm-search-art {cls}" src="art/{name}.webp" loading="lazy" width="418" height="418" alt="">'


def heading(text, emphasis='', eyebrow='', level=2):
    title=escape(text)
    if emphasis:
        assert emphasis in text, emphasis
        title=title.replace(escape(emphasis),f'<mark>{escape(emphasis)}</mark>')
    prefix=f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ''
    return prefix+f'<h{level}>{title}</h{level}>'


def accordion(rows, group):
    output=[]
    for i,(title, body) in enumerate(rows):
        anchor=' id="technical-seo"' if title=='Technical SEO services' else ''
        start=' open' if not i and group not in ('faq-list','goals') else ''
        icon=art(f'step-{i+4}') if group=='case' else ''
        number=f'<span>0{i+1}</span>' if group=='explore' else ''
        output.append(f'''<details{anchor} name="{group}"{start}><summary>{icon}{number}<h3>{escape(title)}</h3>
        <svg aria-hidden="true"><use href="#chevron"/></svg></summary><div>{body}</div></details>''')
    return f'<div class="questions {group}">{"".join(output)}</div>'


def build_service(root,key,cfg,render,form,portrait,home,arrow,diagonal):
    slug='services/'+key
    folder=root/slug
    info=json.loads((folder/'page.json').read_text())
    eyebrow, blocks=read_sections((folder/'copy.md').read_text())
    url=cfg['site']+slug+'/'
    specialist=set(info['specialists'])

    def destination(match):
        label,href=match.groups()
        if href in specialist and not (root/href.strip('/')/'index.html').is_file():
            if href == '/services/ai-seo/':
                return f'<a href="../#ai-seo">{label}</a>'
            return f'<strong>{label}</strong>' if label.startswith('Explore') else label
        return f'<a class="text-link" href="..{href}">{label}{arrow}</a>'

    def paragraphs(lines):
        result=[]
        for line in lines:
            text=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',escape(line))
            text=re.sub(r'\[([^]]+)\]\((/[^)]+)\)',destination,text)
            if text.startswith('- '):
                result.append('<ul>'+''.join('<li>'+x[2:]+'</li>' for x in text.splitlines())+'</ul>')
            elif text.startswith('<strong>Explore') and text.endswith('</strong>'):
                continue
            else:
                result.append('<p>'+text+'</p>')
        return ''.join(result)

    def book(label, color='ocean'):
        return f'<a class="button button-{color}" data-book href="{cfg["booking"]}">{label}{diagonal}</a>'

    def section(name, style, contents, layout='', attrs=''):
        return f'<section class="band block {style}" id="{key}_{name}" {attrs}><div class="wrap {layout}">{contents}</div></section>'

    def hills():
        return '''<picture><source media="(max-width:800px)" srcset="art/hills-small.webp">
        <img class="hills" src="art/hills.webp" width="1774" height="887" alt="" fetchpriority="high"></picture>'''

    title, intro, _=blocks[0]
    pages=[section('hero','skyline',f'''
    <div class="scenery" aria-hidden="true">{hills()}
    <img class="scope" src="art/telescope.webp" width="800" height="800" alt="" fetchpriority="high">
    <img class="puff" src="../assets/cloud.webp" width="200" height="100" alt="">
    <span class="floating-query">{art('step-7')}corporate training software</span></div>
    <div class="intro-copy"><nav aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#services">Services</a> / <span aria-current="page">SEO Services</span></nav>
    {heading(title,'the right people find you.',eyebrow,1)}{paragraphs(intro[:2])}
    <div class="buttons"><a class="button button-gold" href="../free-marketing-audit/" data-audit>Get My Free Audit{arrow}</a>{book('Book a Free Call')}</div>
    <small>{intro[-1]}</small></div>''',attrs='data-hero')]

    title, body, _=blocks[1]
    examples=''.join(f'<li><b>{a}</b><span>{b}</span><i>{c}</i><i>{d}</i></li>' for a,b,c,d in info['examples'])
    pages.append(section('intent','cream',f'''
    <div>{heading(title,'Unless you’re the brand.')}{paragraphs(body)}</div>
    <div class="demo"><p class="eyebrow">What a business calls it</p><ol>{examples}</ol>
    <div class="demo-live" hidden><strong></strong><p class="eyebrow">What a customer types</p>
    <div class="query">{art('step-7')}<span aria-hidden="true"></span><button aria-label="Show next customer search">{arrow}</button></div>
    <div class="hints" aria-hidden="true"></div><div class="selectors">{''.join(f'<button aria-label="Example {i+1}, {row[0]}">0{i+1}</button>' for i,row in enumerate(info['examples']))}</div>
    <div class="spoken" aria-live="polite"></div></div></div>''','split-view'))

    title, body, services=blocks[2]
    gallery=''.join(art('piece-'+str(i)) for i in range(len(services)))
    pages.append(section('services','offerings',f'''
    <div class="overview">{heading(title,'SEO services','WHAT WE DO')}{paragraphs(body)}</div>
    <div class="split-view"><div class="gallery" aria-hidden="true">{gallery}</div>
    {accordion([(t,paragraphs(lines)) for t,*lines in services],'explore')}</div>'''))

    title,body,ai=blocks[3]
    query,question=re.findall('“([^”]+)”',body[0])
    acronyms=''.join(f'<div><b>{a}</b><strong>{b}</strong><p>{c}</p></div>' for a,b,c in info['acronyms'])
    platforms=''.join(f'<span>{x}</span>' for x in info['platforms'])
    pages.append(section('ai','ocean',f'''
    {heading(title,'Can your website answer them?','THE WAY WE SEARCH IS CHANGING')}
    <div class="split-view"><div>{paragraphs(body)}</div>
    <div class="ask" aria-hidden="true"><div>{art('step-7')}{query.capitalize()}</div><div>{question}</div></div></div>
    <div class="ai-notes"><div>{heading(ai[0][0],level=3)}{paragraphs(ai[0][1:3])}</div>
    <div>{paragraphs(ai[0][3:])}</div></div>
    <h3>SEO. AEO. GEO.</h3><p>Three acronyms. One increasingly interesting search journey.</p>
    <div class="trio">{acronyms}</div><h3>Search happens in more places than you think.</h3><div class="platforms">{platforms}</div>'''))

    title,body,issues=blocks[4]
    cases=[(row[0],f'<strong>{label}</strong>'+paragraphs(row[1:2])) for row,label in zip(issues,info['challenges'])]
    pages.append(section('challenges','soft',f'''<div>{heading(title,'work on first?','SOUND FAMILIAR?')}{paragraphs(body)}
    <div class="buttons">{book('Talk Through My Website')}</div></div>{accordion(cases,'case')}''','split-view'))

    title,_,steps=blocks[5]
    stages=''.join(f'<li>{art(f"step-{i}")}<h3>{t}</h3>{paragraphs(lines)}</li>' for i,(t,*lines) in enumerate(steps))
    pages.append(section('process','cream',f'''{heading(title+'.','the first conversation.','HOW WE WORK')}
    <div class="trail"><svg aria-hidden="true" viewBox="0 0 1000 100" preserveAspectRatio="none">
    <path pathLength="1" d="M30 50 Q155 -20 280 50 T530 50 T780 50 T990 50"/></svg>
    <ol>{stages}</ol></div>'''))

    title,body,_=blocks[6]
    pages.append(section('report','soft',f'''<div>{heading(title+'.',eyebrow='THE NUMBERS THAT MATTER')}
    <p class="big-quote">“Did <mark>the right people</mark> find us?”</p>
    <figure>{art('piece-6')}<figcaption>Illustrative dashboard</figcaption></figure></div>
    <div>{paragraphs(body[1:])}<small>Google Search Console · Google Analytics 4 · Google Tag Manager</small></div>''','split-view'))

    title,body,_=blocks[7]
    bio=paragraphs(body[:-1]).replace('“What makes an enquiry worth your time?”','<strong>“What makes an enquiry worth your time?”</strong>')
    pages.append(section('founder','cream',f'''<div class="person">{portrait}{art('step-8')}{art('step-7')}</div>
    <div>{heading(title,'who’s doing the work.','THE PERSON BEHIND YOUR STRATEGY')}{bio}
    <a class="button button-gold" href="../about-us/">Meet Our Founder{arrow}</a></div>''','split-view'))

    quote_html=next(q for q in re.findall('<figure>.*?</figure>',home) if 'Alexander Sogliero' in q and 'SEO' in q)
    pages.append(section('proof','proof',f'''<article>{heading('Good people. Good things to say.',eyebrow='KIND WORDS')}</article><div>{quote_html}</div>''','split-view'))

    title,body,_=blocks[8]
    pages.append(section('pricing','pricing',f'''<div>{heading(title,'SEO services in India','LET’S TALK NUMBERS')}
    {paragraphs(body[:2])}<p>We’ll also look at who you’re competing with, the technical fixes and content you need, and how much your team can take on.</p>
    {paragraphs(body[2:3])}<p>We’ll agree on who makes the changes, how often we’ll report back and what the work will cost.</p>
    <a class="button button-ocean" href="../contact-us/?service=seo#contact-form">Request an SEO Proposal{arrow}</a></div>{art('piece-7')}''','split-view'))

    title,body,_=blocks[9]
    benefits=''.join(f'<li>{x}</li>' for x in info['benefits'])
    audit=form('audit').replace('Add more details (optional)','What would you like to improve? (optional)').replace('What would you like to improve?<select','Focus<select')
    pages.append(section('audit','service-review',f'''<div>{art('piece-0')}{heading(title+'.','your website.')}
    {paragraphs(body[:1])}<ul>{benefits}</ul>{paragraphs(body[1:2])}
    <a class="text-link" href="../free-marketing-audit/">Explore the free website review{arrow}</a></div>
    <div class="paper">{audit}<small>{body[-1]}</small></div>''','split-view'))

    title,_,faqs=blocks[10]
    pages.append(section('faq','cream answers',f'''<div>{heading('A few answers worth finding.','answers worth finding.','YOU ASKED. WE SEARCHED.')}
    {art('piece-8')}</div><div><h3 class="faq-label">{title}</h3>{accordion([(t,paragraphs(lines)) for t,*lines in faqs],'faq-list')}</div>''','split-view'))

    title,body,_=blocks[11]
    wa=cfg['whatsapp']+'?text='+quote(cfg['messages'][key],safe='')
    pages.append(section('final_cta','destination',f'''<div class="scenery" aria-hidden="true">{hills()}{art('step-3')}</div>
    <div class="intro-copy">{heading(title,'found you for?')}{paragraphs(body[:1])}
    <div class="buttons">{book('Book a Free Discovery Call','gold')}<a class="button button-ocean" href="{wa}" target="_blank" rel="noopener noreferrer">Ask an SEO Expert on WhatsApp{arrow}</a></div>
    <small>{body[-1]}</small></div>'''))

    service=dict(info,key=key)
    service['head']=service_head(cfg,info,url)
    service['scripts']='<script src="../service.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(pages),0,service=service)


def service_head(cfg,info,url,extra=''):
    return f'''<link rel="preload" as="font" type="font/woff" crossorigin href="../fonts/7.woff">
    <link rel="preload" as="font" type="font/woff" crossorigin href="../fonts/0.woff">
    <link rel="stylesheet" href="../service.css?v=portrait1">
    <script>try{{if(!sessionStorage.getItem('dhm.banner'))document.documentElement.style.setProperty('--promo','40px')}}catch{{}}</script>
    {extra}<script type="application/ld+json">{graph(cfg, info, url)}</script>'''

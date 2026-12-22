"""Build the AI search service from the approved copy and shared components."""
from html import escape
import re
from urllib.parse import quote
from service_page import heading, service_head, read_sections, accordion

def img(n, hidden=False):
    return f'<img {"hidden" if hidden else ""} class="dhm-search-art" loading="lazy" src="art/tile-{n}.webp" width="418" height="418" alt="">'

def para(*lines):
    def inline(text):
        text=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',escape(text))
        return re.sub(r'\[([^]]+)\]\((/[^)]+)\)',r'<a href="..\2">\1</a>',text)
    return ''.join(f'<p>{inline(line)}</p>' for line in lines)

def deck(name, labels, panels, icons=()):
    tabs=''.join(f'<button type="button" aria-controls="{name}-{i}">{img(icons[i]) if icons else ""}<span>{i+1:02}</span>{label}</button>' for i,label in enumerate(labels))
    items=''.join(f'<div class="ai-panel" id="{name}-{i}">{body}</div>' for i,body in enumerate(panels))
    return f'<div class="ai-deck"><div class="ai-switch" hidden>{tabs}</div>{items}</div>'

def build_ai(root,cfg,render,portrait,arrow,diagonal):
    slug='services/ai-seo'
    info=dict(key='ai-seo',label='AI SEO Services',cover='art/islands.webp',
        title='AI SEO Services in India | AEO & GEO | Digital Hope Media',
        description='See how AI search describes your brand. Digital Hope Media reviews answers, checks sources and improves the pages your customers use to make decisions.',
        serviceType=['AI search optimisation','Answer engine optimisation','Generative engine optimisation'])
    eye,blocks=read_sections((root/slug/'copy.md').read_text())
    eye=escape(eye)
    pages=[]
    def section(id,style,html,layout='',attr=''):
        pages.append(f'<section class="band block {style}" id="{id}" {attr}><div class="wrap {layout}">{html}</div></section>')
    def book(label):
        return f'<a class="button button-gold" data-book href="{cfg["booking"]}">{label}{diagonal}</a>'
    def landscape(end=False):
        bubble=img(7) if end else 'Which business would you recommend?'
        priority='loading="lazy"' if end else 'fetchpriority="high"'
        return f'''<div class="isles" aria-hidden="true"><picture><source media="(max-width:700px)" srcset="art/mobile.webp">
        <img src="art/islands.webp" width="1120" height="1120" alt="" {priority}></picture>
        <svg viewBox="0 0 100 100"><path pathLength="1" d="M3 58 Q-3 42 21 48 M77 44 Q108 41 97 63 M33 91 Q52 100 69 90"/></svg>
        <span>{bubble}</span><img class="ai-cloud" src="../assets/cloud.webp" alt="" width="200" height="100"></div>'''
    title,body,_=blocks[0]
    section('ai_seo_hero','ai-sky',f'''<div><nav aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#services">Services</a> / <span aria-current="page">AI SEO Services</span></nav>
    {heading(title+'.','make the shortlist.',eye,1)}{para(*body[:3])}
    <div class="buttons">{book('Book a Free 30-Minute Call')}<a class="text-link" href="#the-chocolate-test">See an Example ↓</a></div></div>
    {landscape()}''','split-view','data-hero')

    title,body,steps=blocks[1]
    panels=[f'<h3>{t}.</h3><blockquote>{q.strip("*")}</blockquote>{para(p)}' for t,q,p,*_ in steps]
    section('the-chocolate-test','cream chocolatier',f'''
    <div>{heading(title+'.','chocolate test.','A LITTLE FOOD FOR THOUGHT')}{para(*body)}</div>
    <div class="ai-shop" aria-hidden="true">{img(0)}{img(1,True)}{img(2,True)}
    <span>Custom sleeves · Bulk orders · Jaipur</span><span hidden>150 boxes · Next Friday</span><span hidden>Insulated packaging</span></div>
    <div><small>Illustrative example</small>{deck('choc',['Search','Compare','Decide'],panels)}</div>
    <div class="ai-lesson">{para(steps[-1][-1])}</div>''','choc-grid')

    title,body,comparison=blocks[2]
    section('ai_definition','ai-definition',f'<div>{heading(title,"AI SEO services")}{para(*body)}</div><div class="ai-emblem">{img(7)}</div>','split-view')
    title,table,closing=comparison[0]
    meanings=['Help search engines discover and index the page a buyer needs.',
        'Put a clear, verifiable answer where a buyer asks the question.',
        'Help AI tools describe your offer accurately by making facts consistent across sources.']
    panels=[]
    labels=[v.strip() for v in table.splitlines()[0].strip('|').split('|')]
    for row,meaning in zip(table.splitlines()[2:],meanings):
        label,question,change=[v.strip() for v in row.strip('|').split('|')]
        panels.append(f'<h3>{label}</h3><p>{meaning}</p><dl><dt>{labels[1]}</dt><dd>{question}</dd><dt>{labels[2]}</dt><dd>{change}</dd></dl>')
    section('ai_comparison','soft ai-compare',f'''<div>{heading(title,'work together?','SEO. AEO. GEO.')}
    <p>Three acronyms. One increasingly interesting customer journey.</p>{para(closing)}
    <a class="text-link" href="../services/seo/">Explore Our SEO Services{arrow}</a></div>
    <div><p class="eyebrow">{labels[0]}</p>{deck("compare",["SEO","AEO","GEO"],panels,[5,6,7])}</div>''','split-view')

    title,body,items=blocks[3]
    rows=[]
    for t,p,deliverable,*link in items:
        extra='<a class="text-link" href="../services/seo/technical-seo/">Explore technical SEO services</a>' if link else ''
        rows.append((t,para(p,deliverable)+extra))
    section('ai_seo_services','cream offerings',f'''<div class="overview"><div>{heading(title,'actually do?','WHAT WE DO')}</div>{para(*body)}</div>
    <div class="split-view"><div class="gallery" aria-hidden="true">{''.join(img(n) for n in range(3,9))}</div>{accordion(rows,'explore')}</div>''')

    title,_,items=blocks[4]
    platforms=['ChatGPT','Google Gemini','Google AI Overviews','Google AI Mode','Perplexity','Microsoft Copilot']
    section('platform_showcase','ocean',f'''{heading(title,'ChatGPT, Google and Perplexity','BEYOND THE SEARCH BAR')}
    <div class="ai-platforms"><div class="ai-emblem">{img(7)}<h3>Search happens in more places than you think.</h3>
    <div class="platforms">{''.join(f'<span>{name}</span>' for name in platforms)}</div></div>
    <div>{''.join(f'<h3>{t}</h3>'+para(*lines) for t,*lines in items)}</div></div>''')

    title,body,_=blocks[5]
    def observation(row):
        label,text=row.split('\n')
        return f'<h3>{label.strip("* ")}</h3>{para(text)}'
    panels=[observation(row) for row in body[1:5]]
    panels[-1]+=observation(body[-1])
    section('visibility_report','soft ai-report',f'''<div>{heading(title,'AI visibility report','A PEEK BEHIND THE CURTAIN')}{para(body[0])}
    <div class="ai-source" aria-hidden="true">{img(7)}{img(6,True)}{img(5,True)}{img(8,True)}
    <span>Regional managers</span><span hidden>Old help article</span><span hidden>Permissions by plan</span><span hidden>Update and recheck</span></div></div>
    <div class="ai-sheet"><strong>Illustrative example — fictional business scenario.</strong>
    {deck("report",["Question","Observation","Opportunity","Recommendation"],panels)}</div>''','split-view')

    title,body,_=blocks[6]
    metrics=''.join('<li>'+img(n)+para(line[2:])+'</li>' for n,line in zip([4,7,6,5,8],body[1].splitlines()))
    section('ai_measure','ai-measure',f'''<div>{heading(title,'walk into a report.','MAKING SENSE OF THE MENTIONS')}{para(body[0])}
    <aside>{para(body[2])}</aside></div><ul>{metrics}</ul>''','split-view')
    title,body,_=blocks[7]
    section('ai_seo_founder','cream',f'''<div class="person">{portrait}<span aria-hidden="true">Do they offer this?</span><span aria-hidden="true">How does it work?</span></div>
    <div>{heading(title,'recommended for?')}{para(*body[:2])}<div class="buttons">{book('Book a Free Discovery Call')}<a class="text-link" href="../about-us/">Meet Our Founder{arrow}</a></div></div>''','split-view')
    title,body,_=blocks[8]
    section('ai_seo_pricing','pricing soft',f'''<div>{heading(title,'AI SEO services','LET’S TALK NUMBERS')}{para(*body[:2])}
    <a class="button button-ocean" href="../contact-us/?service=ai-seo#contact-form">Request a Tailored Proposal{arrow}</a></div>
    <img class="dhm-search-art" loading="lazy" src="../services/seo/art/piece-7.webp" width="418" height="418" alt="">''','split-view')
    title,_,faq=blocks[9]
    section('ai_seo_faq','cream answers',f'''<div>{heading(title+'.','AI SEO agency in India.','CURIOUS MINDS WELCOME')}{img(4)}</div>
    {accordion([(t,para(*lines)) for t,*lines in faq],'faq-list')}''','split-view')
    title,body,_=blocks[10]
    wa=cfg['whatsapp']+'?text='+quote(cfg['messages']['ai-seo'],safe='')
    section('ai_seo_final_cta','ai-sunset',f'''<div>{heading(title,'one good question.')}{para(*body[:2])}
    <div class="buttons">{book('Book My Free 30-Minute Call')}<a class="text-link" href="{wa}" target="_blank" rel="noopener noreferrer">Ask an AI Search Expert on WhatsApp{arrow}</a></div><small>{body[-1]}</small></div>
    {landscape(True)}''','split-view')
    info['head']=service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="ai.css?v=portrait1">')
    info['scripts']='<script src="ai.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(pages),0,service=info)

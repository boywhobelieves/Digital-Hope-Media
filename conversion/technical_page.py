"""Static Technical SEO page. All examples work without a network lookup."""
from html import escape
import re
from urllib.parse import quote
from service_page import accordion, heading, read_sections, service_head


def build_technical(root,cfg,render,form,call,arrow):
    slug='services/seo/technical-seo'
    eyebrow,blocks=read_sections((root/slug/'copy.md').read_text())
    info=dict(key='technical-seo',label='Technical SEO Services',parent=True,
              serviceType='Technical search engine optimisation',cover='art/store.webp',
              title='Technical SEO Services in India | Digital Hope Media',
              description='Lost traffic after a redesign? Get a technical SEO audit covering indexing, redirects, site speed and more, with prioritised fixes and checks after launch.')
    pages=[]
    def section(anchor,style,body,layout='',attrs=''):
        pages.append(f'<section id="{anchor}" class="band block {style}" {attrs}><div class="wrap {layout}">{body}</div></section>')

    def image(name,cls='',priority='loading="lazy"'):
        return f'<img src="art/{name}.webp" class="dhm-search-art {cls}" width="440" height="440" alt="" {priority}>'

    def prose(lines):
        text=''.join('<p>'+escape(line,quote=False)+'</p>' for line in lines)
        text=re.sub(r'`(.*?)`',r'<code>\1</code>',text)
        return re.sub(r'\[(.*?)\]\(/(.*?)/\)',r'<a href="../\2/"><u>\1</u></a>',text)

    def link(path,title):
        return f'<a class="button button-ocean" href="../{path}">{title}{arrow}</a>'

    def tabs(labels,name):
        return f'<div class="switches" hidden aria-label="{name}">'+''.join(
            f'<button type="button"><b>0{i+1}</b> {label}</button>' for i,label in enumerate(labels))+'</div>'

    def model(end=False):
        load='loading="lazy"' if end else 'fetchpriority="high"'
        return f'''<div class="model" aria-hidden="true">
        <i class="clay sun"></i><img src="../assets/cloud.webp" alt="" class="mist" width="200" height="100">
        <div class="works">{image('engine','engine',load)}{image('gear','wheel',load)}{image('gear','wheel small',load)}</div>
        {image('store','store',load)}{image('files','floatfile')}{image('lens','glass')}</div>'''

    callcta=call('Book a Free 30-Minute Call')
    title,body,_=blocks[0]
    section('technical_seo_hero','workshop demonstration',f'''
    <div><nav aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../#services">Services</a> / <a href="../services/seo/">SEO Services</a> <span aria-current="page">/ Technical SEO</span></nav>
    {heading(title+'.','missing pages',eyebrow,1)}
    {prose(body[:2])}<div class="buttons">{callcta}<a class="text-link" href="#the-case-of-the-missing-course">See How We Investigate ↓</a></div></div>
    <div class="machine">{model()}<button class="reveal-engine" aria-pressed="false" hidden>See What’s Underneath →</button></div>''','split-view','data-hero')

    title,body,story=blocks[1]
    scenes=''.join(f'<div class="panel"><h3>{item[0]}</h3>{prose(item[1:])}</div>' for item in story)
    section('the-case-of-the-missing-course','cream demonstration',f'''
    <div class="lead">{heading(title+'.','missing course.','A LITTLE DETECTIVE WORK')}{prose(body)}</div>
    <div class="deck journey-demo" data-step="0">
    {tabs(['The problem','The investigation','The solution'],'Course migration')}
    <div class="case-grid"><div class="campus" aria-hidden="true">
      <div class="addresses"><code>/weekend-design/</code><code>/courses/weekend-design/</code></div>
      {image('closed','old')}{image('school','school')}{image('lens','magnifier')}
      <div class="crossing"></div><div class="sign"><b>404</b> Sorry, we couldn’t find that.</div>
      <div class="sign fixed">301 →</div><div class="visitor"></div><div class="arrived">✓</div>
    </div><div>{scenes}</div></div></div><p class="caption"><em>{story[-1][-1].strip('*')}</em></p>'''.replace('<p>'+story[-1][-1]+'</p>',''))

    def strip(names,items,cls):
        return f'<div class="sequence {cls}">'+''.join(f'<article>{image(name)}<div><h3>{label}</h3>{prose(lines)}</div></article>' for name,(label,*lines) in zip(names,items))+'</div>'

    title,body,_=blocks[2]
    questions=[line[2:].split('**')[1:] for line in body[2].splitlines()]
    section('technical_definition','',f'''<div class="lead">{heading(title,'technical SEO')}{prose(body[:2])}</div>
    {strip(['crawl','index','phone'],questions,'cable')}
    <div class="lead">{prose(body[-1:])}{link('services/seo/','Explore Our Complete SEO Services')}</div>''')

    title,body,items=blocks[3]
    gallery=''.join(image(x) for x in ['crawl','bridge','files','speed','phone','data','van'])
    rows=[(name,prose([p for p in lines if not p.startswith('[')])) for name,*lines in items]
    rows[-1]=(rows[-1][0],rows[-1][1]+call('Discuss Your Site Migration'))
    section('technical_service_explorer','cream',f'''<div class="lead">{heading(title,'technical SEO services','BEHIND THE SCREENS')}{prose(body)}</div>
    <div class="split-view"><div class="gallery">{gallery}</div>{accordion(rows,'explore')}</div>''')

    title,body,items=blocks[4]
    task,table,summary=items[0]
    fields=[row.strip('| ').split(' | ') for row in table.splitlines()[2:]]
    panels=''
    for indexes,route in [([1],'/weekend-design/ → 404'),([0,2],'Design blog → Weekend course'),([3],'/weekend-design/ → 301 → /courses/weekend-design/'),([4,5],'/courses/weekend-design/ → 200 ✓')]:
        notes=''.join(f'<dt>{fields[i][0]}</dt><dd>{fields[i][1]}</dd>' for i in indexes)
        panels+=f'<div class="panel"><code>{route}</code><dl>{notes}</dl></div>'
    section('technical_audit_demo','ticket demonstration',f'''
    <div>{heading(title,'actually give you?','INSIDE THE AUDIT')}{prose(body+[summary])}</div>
    <article class="deck" data-step="0"><small>Illustrative technical SEO audit example.</small>
    <h3>{task}</h3>{tabs(['Issue','Impact','Solution','Verification'],'Developer task')}
    {panels}<button class="copy-task" hidden>Copy developer task</button><span role="status"></span></article>''','split-view')

    title,body,_=blocks[5]
    section('technical_priority','soft',f'''<div class="lead">{heading(title,'fix first?')}{prose(body[:2])}</div>
    {strip(['repair','date','monitor'],[x.split('**')[1:] for x in body[2:]],'priorities')}''')
    title,body,_=blocks[6]
    section('technical_ai','cream',f'''{image('answer','feature')}<div>{heading(title,'AI search?','THE NEXT GENERATION OF SEARCH')}{prose(body)}{link('services/ai-seo/','Explore AI Search Optimisation')}</div>''','split-view')
    title,_,items=blocks[7]
    section('technical_process','',f'''{heading(title+'.','technical SEO agency','HOW WE WORK')}
    {strip(['date','inspect','kit','verify'],items,'cable process-steps')}''')

    tools=[('Google Search Console','Which URLs does Google report as indexed, and when did search clicks change?'),
           ('Google Analytics 4','Where do visitors leave the application journey?'),
           ('Google Tag Manager','Does a completed application trigger the intended event?')]
    section('technical_tools','toolbay',f'''<div>{heading('A little detective work. A very well-equipped toolbox.','well-equipped toolbox.','OUR TOOLBOX')}
    <p>Different technical problems need different ways of investigating them.</p><p>We bring together website crawling, search performance data, browser testing and analytics to understand what’s happening behind the scenes.</p></div>
    <div>{image('kit')}{accordion([(k,prose([v])) for k,v in tools],'tool-list')}</div>''','split-view')

    title,body,_=blocks[8]
    section('technical_pricing','cream',f'''<div>{heading(title,'technical SEO audit','LET’S TALK NUMBERS')}{prose(body[:2])}{link('contact-us/?service=technical-seo#contact-form','Request a Technical SEO Proposal')}</div>{image('proposal','feature')}''','split-view')
    title,body,_=blocks[9]
    options=''.join(f'<option>{escape(item)}</option>' for item in cfg['technicalIssues'])
    audit=re.sub('<details>.*?</details>',f'<label>What seems to be the problem? (Optional)<select name="goal"><option value="">Choose an issue</option>{options}</select></label>',form('audit'),flags=re.S)
    audit=audit.replace('Get My Free Audit','Get My Free Marketing Audit')
    section('technical_review','service-review',f'''<div>{image('inspect')}{heading(title+'.','free website review.')}{prose(body[:2])}<a class="text-link" href="../free-marketing-audit/">What’s included in the free review?{arrow}</a></div><div class="paper">{audit}</div>''','split-view')
    title,_,faqs=blocks[10]
    section('technical_faq','answers',f'''<div>{heading(title+'.','answered.','THE TECHNICAL STUFF, SIMPLIFIED')}{image('question')}</div>
    {accordion([(k,prose(lines)) for k,*lines in faqs],'faq-list')}''','split-view')
    title,body,_=blocks[11]
    wa=cfg['whatsapp']+'?text='+quote(cfg['messages']['technical-seo'])
    section('technical_final_cta','workshop sunset',f'''<div>{heading(title,'keeping you up at night?')}{prose(body[:1])}
    <div class="buttons">{callcta}<a class="button button-ocean" href="{wa}" target="_blank" rel="noopener noreferrer">Ask a Technical SEO Expert on WhatsApp{arrow}</a></div><small>{body[-1]}</small></div>
    <div class="machine">{model(True)}</div>''','split-view')
    info['head']=service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="technical.css">').replace('href="../','href="../../')
    info['scripts']='<script src="technical.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(pages),0,service=info)

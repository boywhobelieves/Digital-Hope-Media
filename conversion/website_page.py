"""Static website design hub and progressively enhanced drafting bench."""
import re
from html import escape
from service_page import accordion, heading, read_sections, service_head
from content_page import prose, rich, numbered


def bench(items):
    controls, notes = [], []
    for i, ((title,*body),label) in enumerate(zip(items,('Wireframe','Design','Interaction','Launch'),strict=True)):
        controls.append(f'<button type="button" aria-controls="plan-{i}" aria-pressed="false"><span aria-hidden="true">0{i+1}</span>{label}</button>')
        if i==0:
            product = body.pop(0).strip('*')
            key = body.pop(0)
        if i==2:
            sizes = body[1].splitlines()
            note = prose(body[:1])+'<ul>'+''.join(f'<li>{rich(line[2:])}</li>' for line in sizes)+'</ul>'+prose(body[2:])
        elif i==3:
            delivery, detail = body[1:3]
            note = prose(body[:1])+f'<noscript>{prose(body[1:3])}</noscript>'+prose(body[3:])
        else:
            note = prose(body)
        notes.append(f'<section id="plan-{i}"><h3>{escape(title)}</h3>{note}</section>')
    return f'''<div class="bench" data-stage="0" data-shape="round" data-view="desktop">
      <div class="stages" role="group" aria-label="Design stage" hidden>{''.join(controls)}</div>
      <div class="bench-grid">
       <div class="canvas">
        <div class="screens" role="group" aria-label="Preview layout" hidden>
         <button type="button" aria-pressed="true" data-screen="desktop">Desktop</button>
         <button type="button" aria-pressed="false" data-screen="phone">Phone</button>
        </div>
        <div class="shop">
         <div class="shop-bar" aria-hidden="true"><i></i><i></i><i></i></div>
         <div class="product">
          <div class="floor" role="img" aria-label="Wireframe placeholder for a dining table.">
           <div class="rug"></div>
           <div class="chairs" aria-hidden="true">{'<i></i>'*6}</div>
           <div class="oak"><i></i></div>
          </div>
          <div class="spec">
           <h4>{product}</h4><div class="swatches" role="group" aria-label="Chair colour" hidden>
            <strong>Chair colour</strong>
            <button type="button" aria-label="Teal" aria-pressed="true" data-finish="teal"></button>
            <button type="button" aria-label="Terracotta" aria-pressed="false" data-finish="terracotta"></button>
            <button type="button" aria-label="Oat" aria-pressed="false" data-finish="oat"></button>
           </div>
           <div class="sizes" role="group" aria-label="Choose a size"><strong>Choose a size</strong>
             <button type="button" aria-pressed="true" data-size="round" disabled>Round</button>
             <button type="button" aria-pressed="false" data-size="rectangle" disabled>Rectangular</button>
           </div>
           <strong>Dimensions</strong>
           <div class="measure">110 cm across · 4 chairs</div>
           <span class="delivery-label">{delivery.strip('*')}</span>
           <details hidden><summary>{delivery.strip('*')}</summary>{prose([detail])}</details>
          </div>
         </div>
        </div>
        <div class="plan-key">{key}</div>
       </div>
       <div class="annotations">{''.join(notes)}</div>
      </div><div class="bench-status" role="status" aria-atomic="true"></div></div>'''


def build_website(root, cfg, render, form, call, arrow):
    slug = 'services/website-design'
    eyebrow, blocks = read_sections((root/slug/'copy.md').read_text())
    info = dict(key='website-design', label='Website Design & Development', serviceType='Website design and development services',
                cover='studio.webp', title='Website Design & Development Services | Digital Hope Media',
                description='Plan, design or rebuild a website your customers can use and your team can update. Explore WordPress, Shopify, landing pages and website redesign services.')
    parts = []
    def section(anchor, content, style='', layout='split-view', attrs=''):
        parts.append(f'<section id="{anchor}" class="band block {style}" {attrs}><div class="wrap {layout}">{content}</div></section>')

    def link(line, style='button button-ocean'):
        name, path = re.fullmatch(r'\[(.+)\]\((.+)\)',line.strip()).groups()
        if path == cfg['booking']:
            return call(name)
        target = ' target="_blank" rel="noopener noreferrer"' if path.startswith('https:') else ''
        if path.startswith('/'):
            path = '..'+path
        return f'<a class="{style}" href="{escape(path)}"{target}>{escape(name)}{arrow}</a>'

    title, body, _ = blocks[0]
    review, demo = body[-1].splitlines()
    section('drawing-board',f'''<div><nav aria-label="Breadcrumb"><a href="../">Home</a> /
      <a href="../#services">Services</a> / <span aria-current="page">Website Design &amp; Development</span></nav>
      {heading(title,'at home',escape(eyebrow),1)}{prose(body[:-1])}
      <div class="buttons">{link(review,'button button-gold')}{link(demo,'text-link')}</div></div>
      <div class="model"><img src="studio.webp" width="1254" height="1254" fetchpriority="high"
       alt="A miniature arched showroom on a drafting table, with four chairs and an oak table under a golden lamp.">
       <svg class="elevation" viewBox="0 0 100 100" aria-hidden="true">
        <path pathLength="1" d="M12 58V35a35 35 0 0 1 70 0v23M19 58V37a27.5 28.5 0 0 1 55 0v21M7 58h82M50 9v16m-6 6q6-13 12 0zM10 34H5V59M86 34h5V59"/>
       </svg><i aria-hidden="true"></i></div>''',attrs='data-hero')
    title, body, items = blocks[1]
    section('design-studio',f'''<div class="split-view"><div>{heading(title,'take shape')}
      <em>{escape(body[0].strip('*'))}</em></div><div>{prose(body[1:])}</div></div>
      {bench(items)}<div class="review-link">{link('[Get a free website review](#website-review)')}</div>''','cream','')
    for index,anchor,focus in [(2,'purposes','to do?'),(3,'scope','website design')]:
        title,_,items = blocks[index]
        entries=[]
        for name,*lines in items:
            cta=link(lines.pop(),'text-link') if lines[-1].startswith('[') else ''
            entries.append(f'<li><h3>{escape(name)}</h3>{prose(lines)}{cta}</li>')
        section(anchor,heading(title,focus)+f'<ul>{"".join(entries)}</ul>', 'soft' if index==2 else '', '')
    title, body, _ = blocks[4]
    section('platforms-web',f'<div>{heading(title,"custom build?")}{prose(body[:1])}</div><div>{prose(body[1:])}</div>','cream')
    title, body, _ = blocks[5]
    section('rebuild',f'<div>{heading(title,"busiest entrance")}{prose(body[:2])}</div>'+numbered(body[2]),'ocean')
    title, body, _ = blocks[6]
    section('handover',heading(title,'change yourself?')+f'<div>{prose(body)}</div>','soft')
    title, body, _ = blocks[7]
    section('web-cost',heading(title,'cost?')+f'<div>{prose(body[:-1])}{link(body[-1])}</div>')
    title, body, _ = blocks[8]
    fields = '''<label>Service<select name="service"><option selected>Website Design &amp; Development</option></select></label>
      <label>Project type<select name="project_type" required><option value="">Choose your project</option>
      <option>New site</option><option>Redesign</option><option>Online store</option><option>Landing page</option></select></label>
      <fieldset><legend>Share a website URL or a project brief</legend>
      <label>Website URL<input name="website" type="url" placeholder="https://example.com" maxlength="500"></label>
      <label>Project brief<textarea name="notes" rows="3" maxlength="2500" placeholder="What should a new visitor understand or do?"></textarea></label></fieldset>'''
    audit = re.sub(r'<label>Website URL.*?</details>',fields,form('audit'),flags=re.S)
    audit = audit.replace('review your public website','review your website or brief').replace('Get My Free Audit','Request a Free Website Review')
    review = heading(title,'website review').replace('<h2>', '<h2 id="website-review">')
    section('web-enquiry',f'<div>{review}{prose(body[:-1])}{link(body[-1])}</div><div class="paper">{audit}</div>','service-review')
    title, _, items = blocks[9]
    section('website-faq','<div>'+heading(title,'answered')+'</div>'+accordion([(q,prose(a)) for q,*a in items],'faq-list'),'answers')
    title, body, _ = blocks[10]
    section('front-door',f'''<div>{heading(title,'one question')}{prose(body[:-1])}</div>
      <div class="buttons">{''.join(link(line) for line in body[-1].splitlines())}</div>''','cream')
    info['head'] = service_head(cfg,info,cfg['site']+slug+'/', '<link rel="stylesheet" href="studio.css">')
    info['scripts'] = '<script src="studio.js"></script>'
    render(slug,info['title'],info['description'],'\n'.join(parts),0,service=info)

"""Build static conversion pages, their shared components and the existing pages."""
from pathlib import Path
from html import escape
from urllib.parse import quote, urljoin
import json, re, subprocess, sys

src=Path(__file__).resolve().parent
root=src.parent
cfg=json.loads((src/'settings.json').read_text())
questions=json.loads((src/'questions.json').read_text())
email,phone,location,booking,site=(cfg[k] for k in ('email','phone','location','booking','site'))
tel=phone.replace(' ','')
arrow='<svg aria-hidden="true"><use href="#arrow"/></svg>'
diagonal=arrow.replace('#arrow','#diagonal')
def call(label='Book a Free Call'):
    return f'<a class="button button-gold" data-book href="{booking}">{label}{diagonal}</a>'
def art(i,lazy=True):
    loading='loading="lazy"' if lazy else ''
    return f'<img class="miniature" src="../assets/dhm-art-{i}.webp" width="512" height="512" {loading} alt="">'
def audit_cta(href='#audit-form'):
    return f'<a class="button button-ocean" href="{href}">Get My Free Audit{arrow}</a>'
def faq(kind):
    html='<div class="questions">'
    for q,a in questions[kind]:
        a=escape(a,quote=False).replace('Privacy Policy','<a href="../privacy-policy/">Privacy Policy</a>')
        html+=f'<details><summary><h3>{q}</h3><svg aria-hidden="true"><use href="#chevron"/></svg></summary><p>{a}</p></details>'
    return html+'</div>'
def form(kind):
    audit=kind=='audit'
    def field(name,label,hint,auto='',typ='text',required=True,limit=180):
        flag='required' if required else ''
        return f'''<label>{label}<input name="{name}" type="{typ}" placeholder="{escape(hint)}" autocomplete="{auto}" maxlength="{limit}" {flag}></label>'''
    name=field('name','Name' if audit else 'Your name','What should we call you?','name',limit=90)
    mail=field('email','Email address','Where can we reach you?','email','email')
    web=field('website','Website URL' if audit else 'Website URL (optional)',"Show us what you're working on",'url','url',audit,500)
    phone_input=field('phone','Phone / WhatsApp (optional)','Include your country code','tel','tel',False,30)
    if audit:
        contents=f'''{name}{mail}{web}
<details><summary>Add more details (optional)</summary>
<label>What would you like to improve?<select name="goal"><option value="">Choose a focus</option>
<option>Search visibility</option><option>Website experience</option><option>Content and messaging</option><option>Conversions</option><option>Local visibility</option><option>I'm not sure yet</option></select></label>
<label>Additional information<textarea rows="3" maxlength="2500" name="notes"></textarea></label></details>'''
        privacy="""We'll use your details to review your public website and email your findings. Please leave out passwords and customer data. <a href="../privacy-policy/">Privacy Policy</a> · <a href="../terms-and-conditions/#website-use-and-free-audits">Audit Terms</a>"""
        submit='Get My Free Audit'
    else:
        checks=''.join(f'<label><input type="checkbox" name="services" value="{escape(v)}">{escape(v)}</label>' for v in cfg['services'])
        contents=f'''<div class="field-pair">{name}{mail}{phone_input}{web}</div>
<fieldset><legend>Services you're interested in</legend><details class="pick"><summary>What can we help you with?</summary><div>{checks}</div></details></fieldset>
<label>Your message<textarea name="message" placeholder="Tell us a little about your goals, challenges or ideas..." rows="4" maxlength="4000" required></textarea></label>
<details><summary>Estimated monthly marketing budget (optional)</summary><div class="field-pair">
<label>Currency<select name="currency"><option>INR</option><option>USD</option><option>GBP</option><option>AUD</option></select></label>
<div><label class="budget-label" for="monthly-budget">Monthly budget</label><select id="monthly-budget" name="budget" aria-label="Monthly budget range"></select><input id="monthly-amount" name="amount" aria-label="Monthly budget amount" type="number" inputmode="decimal" min="0" step=".01" max="999999999" hidden disabled></div></div></details>'''
        privacy="""We'll use these details to reply to your enquiry. Read our <a href="../privacy-policy/">Privacy Policy</a>."""
        submit='Send My Message'
    return f'''<form class="dhm-form" data-kind="{kind}" method="post" action="../api/leads">
<label class="trap" aria-hidden="true">Leave empty<input name="fax" tabindex="-1" autocomplete="off"></label>
{contents}
<p class="disclosure">{privacy}</p>
<div role="status" tabindex="-1"></div>
<button class="button button-ocean" disabled>{submit}{arrow}</button>
<noscript>Enable JavaScript or email {email}.</noscript>
<small>{"Free. Personalised. No strings attached." if audit else "You'll hear back from us "+cfg['response']+"."}</small></form>'''

# Keep home navigation and footer as the shared source for all page builders.
from geography import locations, navigation
home=(root/'index.html').read_text()
if '<!-- countries -->' in home:
    home=navigation(home, locations(root))
home=re.sub('data-book href="[^"]+"',f'data-book href="{booking}"',home)
home=re.sub('<a href="mailto:[^"]+">[^<]+</a>',f'<a href="mailto:{email}">{email}</a>',home)
home=re.sub('<a href="tel:[^"]+">[^<]+</a>',f'<a href="tel:{tel}">{phone}</a>',home)
for network in ('instagram','linkedin'):
    home=re.sub(f'https://www.{network}.com/[^"]+',cfg[network],home)
(root/'index.html').write_text(home)
paid_preview = "--paid-preview" in sys.argv
about=root/'about-us/page.html.in'
if not paid_preview:
    about.write_text(re.sub('data-book href="[^"]+"',f'data-book href="{booking}"',re.sub('https://www.linkedin.com/[^"]+',cfg['linkedin'],about.read_text())))
# A scoped preview rebuild keeps the approved About and Contact files intact.
for folder in (('legal',) if paid_preview else ('about-us','legal')):
    subprocess.run([sys.executable,root/folder/'build.py'],check=True)
    # Older child builders handle only a fixed set of service URLs.
    output = root/folder/'index.html'
    if output.is_file():
        markup = output.read_text()
        fixed = markup.replace('href="services/"','href="../services/"').replace('href="services/#cro"','href="../services/#cro"').replace('href="services/conversion-rate-optimisation/', 'href="../services/conversion-rate-optimisation/').replace('href="services/branding-creative/', 'href="../services/branding-creative/').replace('href="services/website-design/', 'href="../services/website-design/').replace('href="services/email-marketing/', 'href="../services/email-marketing/').replace('href="services/content-marketing/', 'href="../services/content-marketing/').replace('href="services/social-media/', 'href="../services/social-media/').replace('href="services/paid-advertising/', 'href="../services/paid-advertising/')
        if fixed != markup:
            output.write_text(fixed)
sys.path.insert(0,str(root/'about-us'))
from portrait import founder_image
portrait=founder_image()
def shared(a,b):
    part=home[home.index(a):home.index(b,home.index(a))]
    part=part.replace('src="assets/','src="../assets/')
    part=re.sub(r'(<a [^>]*href=")#(?!main")',r'\1../#',part)
    return re.sub(r'href="([a-z-]+)/',r'href="../\1/',part)

header=shared('<svg class="svg-defs"','<main')
footer=shared('<footer>','<dialog')
nav=(root/'script.js').read_text().split('// Local previews')[0]
(src/'navigation.js').write_text(nav.rstrip()+chr(10))
(src/'config.js').write_text('window.DHM = '+json.dumps(cfg,ensure_ascii=False,indent=2)+';\nwindow.auditMarkup = '+json.dumps(form('audit'),ensure_ascii=False)+';\n')
def render(slug,title,desc,body,visual,*,service=None):
    url=site+slug+'/'
    thanks='thank-you' in slug
    meta='<meta name="robots" content="noindex">' if thanks else ''
    pageheader=header
    if slug in ('services/paid-advertising','services/paid-advertising/google-ads','services/paid-advertising/meta-ads'):
        pageheader=header.replace('paid-advertising/?channel=google#campaign-review','paid-advertising/google-ads/')
    if slug=='contact-us':
        pageheader=header.replace('href="../contact-us/#contact-form">Contact','aria-current="page" href="#contact-form">Contact')
        organization=json.loads(re.search('{"@context".*',about.read_text())[0])['about']
        organization.update(email=email,telephone=tel,url=site,name=cfg['name'])
        schema={"@context":"https://schema.org","@type":"ContactPage","url":url,"name":title,"description":desc,"mainEntity":organization}
        meta+='<script type="application/ld+json">'+json.dumps(schema)+'</script>'
    styles=''.join(f'<link rel="stylesheet" href="../{sheet}.css">' for sheet in ['fonts','style','concept03','homepage','privacy','conversion/site'])
    path=root/slug
    path.mkdir(exist_ok=True)
    html=f'''<!doctype html>
<html lang="en-IN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,interactive-widget=resizes-content">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}">
<meta property="og:image" content="{site}assets/dhm-art-{visual}.webp">
<link rel="icon" href="../assets/digital-hope-media.svg">
{meta}{styles}</head><body data-page="{slug}">
{pageheader}
<main id="main" class="conversion">{body}</main>
{footer}
<script src="../conversion/navigation.js"></script><script src="../privacy.js"></script>
<script src="../conversion/config.js"></script><script src="../conversion/site.js"></script>
</body></html>
'''
    if service and service['key'] in ('paid-advertising','google-ads','meta-ads','social-media','content-marketing','email-marketing','website-design','branding-creative','conversion-rate-optimisation') and '<!-- countries -->' not in html:
        # The hub uses country navigation even when built with the legacy header.
        html = re.sub(r'(?:<a data-route="/locations/[^"]*"[^>]*>[^<]*</a>\s*)+',
                      '<!-- countries -->\n<!-- /countries -->', html)
        html = navigation(html, locations(root)).replace('href="locations/', 'href="../locations/')
    if service:
        html=html.replace('href="../#services">Services</a>', 'href="../services/">Services</a>')
        html=html.replace('../','../' * len(slug.split('/'))).replace('data-page="'+slug+'"','data-page="'+service['key']+'"')
        html=re.sub(r'<link rel="stylesheet" href="(\.\./)+fonts.css">','',html).replace('assets/digital-hope-media.svg">','assets/digital-hope-media.svg?v=2">')
        html=html.replace('</head>',service['head']+'</head>').replace('</body>',service['scripts']+'</body>')
        html=html.replace(site+'assets/dhm-art-'+str(visual)+'.webp',urljoin(url,service['cover']))
    if service and service['key']=='canada':
        html=html.replace('lang="en-IN"','lang="en-CA"')
    if service and service['key']=='australia':
        html=html.replace('lang="en-IN"','lang="en-AU"')
    if service and service['key'] in ('uk','uae','insights'):
        html=html.replace('lang="en-IN"','lang="en-GB"')
    if service and service['key']=='usa':
        html=html.replace('lang="en-IN"','lang="en-US"')
        html=re.sub(r'(?<=>)([^<>]+)(?=<)',lambda m:m[0].replace('Optimisation','Optimization').replace('enquiry','inquiry').replace('enquiries','inquiries'),html)
    if not (paid_preview and slug == 'contact-us'):
        (path/'index.html').write_text(html)

wa=cfg['whatsapp']+'?text='+quote(cfg['messages']['contact-us'])
def link(u,label):
    return f'<a class="outside" href="{u}" rel="noopener noreferrer" target="_blank">{label}{diagonal}</a>'
phone_link=f'<a href="tel:{tel}">{phone}</a>'
mail_link=f'<a href="mailto:{email}">{email}</a>'
whatsapp=link(wa,'Chat on WhatsApp')
def journey(steps):
    return '<ol class="route">'+''.join(f'<li>{icon}<h3>{heading}</h3><p>{body}</p></li>' for icon,heading,body in steps)+'</ol>'
process=journey([
 (art(0),'We get to know you.',"We'll take a look at your business, your website and everything you've shared with us."),
 (art(3),'We have a conversation.',"We'll ask a few questions, explore your goals and understand what a good outcome looks like for you."),
 ('<i class="bulb" aria-hidden="true"></i>','We put our thinking caps on.',"If we're a good fit, we'll put together a tailored proposal outlining our recommendations, priorities, timelines and investment."),
 (art(5),'We get to work.',"Once everyone's happy with the plan, it's time to turn those ideas into action.")])
render('contact-us',"Contact Digital Hope Media | Let's Talk Marketing","Have a project in mind? Contact Digital Hope Media for SEO, advertising, social media and digital marketing enquiries. Let's explore your next big idea.",f'''
<section class="hello band" data-hero><div class="wrap duo">
<div><p class="eyebrow">CONTACT DIGITAL HOPE MEDIA</p><h1>Good things start<br>with <mark>a hello.</mark></h1>
<p>A big idea, a little question or a marketing challenge that's been keeping you busy?</p>
<p>Whatever brought you here, we'd love to hear about it.</p>
<p>Tell us what you're hoping for. Let's see what we can make happen together.</p>
<div class="buttons"><a class="button button-ocean" href="#contact-form">Start a Conversation ↓</a>{call()}</div></div>
<div class="letter" aria-hidden="true">{art(0,False)}
<svg viewBox="0 0 540 460"><path d="M56 316C-52 165 210 257 319 104C391 1 218 22 285 78Q355 137 462 52" stroke="#e7a526" stroke-dasharray="3 9" stroke-width="3"/>
<g class="plane"><path fill="#fffcef" stroke="#d99c2b" d="M434 38L520 13L481 78L468 52Z"/><path stroke="#d99c2b" fill="#f7c64d" d="M468 52L520 13L464 71Z"/></g></svg></div>
</div></section>
<div class="reassure"><div class="wrap"><span>{art(2)}Free {cfg['callMinutes']}-minute discovery call.</span><span><i class="clock" aria-hidden="true"></i>Response {cfg['response']}.</span><span>{art(3)}No obligation. Just a conversation.</span></div></div>
<section class="wrap duo block band enquiry" id="contact-form">
<div><p class="eyebrow">GET IN TOUCH</p><h2>Tell us what you're <mark>working on.</mark></h2>
<p>You don't need a perfectly written brief or a 30-slide presentation. A few details about your business and where you'd like to take it are more than enough.</p>
<p>We'll take it from there.</p>
<div class="quick"><a href="tel:{tel}">Call</a><a href="mailto:{email}">Email</a>{link(wa,'WhatsApp')}</div>
{form('contact')}</div>
<aside class="direct"><h2>More of a conversation person?</h2><p>So are we. Pick whatever works best for you.</p>
<div>{art(0)}<h3>Drop us an email.</h3><p>For project enquiries, partnerships and everything in between.</p>{mail_link}</div>
<div>{art(4)}<h3>Give us a ring.</h3><p>Sometimes, it's just easier to talk things through.</p>{phone_link}</div>
<div>{art(3)}<h3>Say hello on WhatsApp.</h3><p>Quick question? Interesting idea? We're just a message away.</p>{whatsapp}</div>
<div><img class="miniature" src="../assets/world-small.webp" alt="" loading="lazy" width="80" height="80"><h3>Where you'll find us.</h3><strong>{location}</strong><p>Working with businesses across India and international markets.</p><p>Good ideas travel well across time zones.</p></div></aside></section>
<section class="calendar block band"><div class="wrap duo">{art(2)}<div>
<p class="eyebrow">LET'S TALK MARKETING</p><h2>Let's put something good <mark>on the calendar.</mark></h2>
<strong>30 minutes. Your business. Our undivided attention.</strong>
<p>Whether you've got a detailed marketing plan or just an idea scribbled somewhere in your notes, we'd love to hear about it.</p>
<h3>What we'll cover</h3><ul><li>Your business and what you're hoping to achieve.</li><li>What's working and what could work better.</li><li>Opportunities worth exploring.</li><li>How we might be able to help.</li><li>Your questions, however big or small.</li></ul>
{call('Book Your Free Discovery Call')}<small>No preparation needed. No obligation.</small></div></div></section>
<section class="wrap block band centered"><p class="eyebrow">AFTER YOU HIT SEND</p><h2>And then what?</h2><p>We don't like being left on read either.</p>
{process}<strong>Simple, transparent and refreshingly human.</strong></section>
<section class="wrap invite">{art(1)}<div><p class="eyebrow">A LITTLE HELP TO GET STARTED</p><h2>Not sure what to ask us yet?</h2><h3>Let's start with your website.</h3><p>Get a free digital marketing audit and discover opportunities to improve your online visibility, website experience and customer journey.</p><p>We'll help you understand where you stand and what might be worth exploring next.</p></div><div><button class="button button-ocean" data-audit>Get My Free Audit{arrow}</button><small>Free, personalised and jargon-free.</small></div></section>
<section class="wrap duo block band answers"><div><p class="eyebrow">BEFORE WE SAY HELLO</p><h2>A few things you might be wondering.</h2></div>{faq('contact')}</section>
<section class="elsewhere block centered"><div class="wrap"><p class="eyebrow">ELSEWHERE ON THE INTERNET</p><h2>Let's make this a little more social.</h2><p>Marketing thoughts, creative experiments, things we're learning and the occasional peek behind the scenes.</p><strong>Come say hello.</strong><div class="buttons">{link(cfg['instagram'],'Follow us on Instagram')}{link(cfg['linkedin'],'Connect With Our Founder on LinkedIn')}</div></div></section>''',0)
areas=[
 ('Search visibility','How easily potential customers can discover your website through search.'),
 ('Website experience','How clearly visitors can navigate your website and understand what you offer.'),
 ('Content and messaging','Whether your website communicates the right message to the right audience.'),
 ('Conversion opportunities','What might be getting in the way of more enquiries, bookings or purchases.'),
 ('Local visibility','Publicly visible opportunities to improve your local search presence, where relevant.'),
 ('Next steps','Practical recommendations to help you decide what deserves your attention first.')]
reviews=''.join(re.findall('<figure>.*?</figure>',home)[:3])
steps=journey([(art(0),'Share your website.',"Tell us a little about your business and what you'd like to improve."),(art(1),'We take a closer look.',"We'll review your publicly available website and digital presence to identify potential opportunities."),(art(5),'You get a clearer direction.',"We'll share our observations and recommended next steps in plain English.")])
render('free-marketing-audit','Free Digital Marketing Audit | Digital Hope Media','Request a free digital marketing audit from Digital Hope Media. Discover opportunities to improve your SEO, website experience and online visibility.',f'''
<section class="audit-intro band" data-hero><div class="wrap duo"><div>
<p class="eyebrow">A LITTLE SOMETHING FROM US</p><h1>Free Digital Marketing Audit</h1>
<h2>A fresh pair of eyes can spot <mark>a world of opportunity.</mark></h2>
<p>Your website might be doing more right than you think. There might also be a few things standing between you and your next customer.</p><p>Let's take a closer look.</p>{art(1,False)}</div>
<div class="paper" id="audit-form">{form('audit')}</div></div></section>
<section class="wrap band block"><h2>A little digging.<br>A lot to <mark>discover.</mark></h2>
<p>We'll take a closer look at the parts of your digital presence that shape how people discover, experience and interact with your business.</p>
<ol class="areas">{''.join(f'<li><h3>{h}</h3><p>{p}</p></li>' for h,p in areas)}</ol></section>
<section class="review-steps block centered"><div class="wrap"><h2>Three little steps towards a clearer picture.</h2>{steps}</div></section>
<section class="wrap duo reviewer band block">{portrait}<div><h2>A real person behind <mark>your review.</mark></h2>
<strong>Hi, I'm Ashish, founder of Digital Hope Media.</strong>
<p>I've spent years exploring how people discover businesses, interact with websites and decide what to do next.</p>
<p>I'd love to take a closer look at yours.</p>{audit_cta()}</div></section>
<section class="proof block"><div class="wrap"><h2>Good people. Good things to say.</h2><div>{reviews}</div></div></section>
<section class="wrap duo block answers"><h2>Frequently asked questions</h2>{faq('audit')}</section>
<section class="centered block last"><div class="wrap"><h2>Curious what we might find?</h2><div class="buttons">{audit_cta()}{call('Prefer to talk? Book a Free Call')}</div></div></section>''',1)
for audit in (False,True):
    slug='audit-thank-you' if audit else 'thank-you'
    heading="You're on our radar!" if audit else 'Well, hello there!'
    copy="""<p>Your free marketing audit request is in.</p><p>We'll get back to you within one business day to confirm the next steps.</p><h2>Want to give us a little more context?</h2><p>Book a free 30-minute discovery call and tell us about your business, your challenges and what you're hoping to achieve.</p>""" if audit else """<p>Your message has landed safely in our inbox.</p><p>We'll get back to you within one business day.</p><p>If you'd prefer to get a conversation in the calendar, you're welcome to book a free discovery call.</p>"""
    secondary="""<a href="../">I'll wait for my audit.</a>""" if audit else '<a href="../services/">Explore Our Services →</a>'
    render(slug,heading+' | Digital Hope Media','Next steps with Digital Hope Media.',f'''
<section class="thanks wrap duo"><div><div id="receipt" hidden><h1>{heading}</h1>{copy}<div class="buttons">{call("Book My Free Discovery Call" if audit else "Book a Free Discovery Call")}{secondary}</div></div>
<div id="neutral"><h1>Looking for Digital Hope Media?</h1><p>This page confirms a recent submission. If you haven't sent one, you can start here.</p><a class="button button-ocean" href="../{"free-marketing-audit/" if audit else "contact-us/#contact-form"}">{"Request an audit" if audit else "Contact us"}</a></div></div>
<div class="success-art">{art(int(audit),False)}{"<b>✓</b>" if audit else '<i>➤</i>'}</div></section>''',int(audit))

from technical_page import build_technical
build_technical(root,cfg,render,form,call,arrow)
from local_page import build_local
build_local(root,cfg,render,form,call,arrow)
from ecommerce_page import build_ecommerce
build_ecommerce(root,cfg,render,form,call,arrow)
from cro_page import build_cro
build_cro(root,cfg,render,form,call,arrow)
from branding_page import build_branding
build_branding(root,cfg,render,form,call,arrow)
from website_page import build_website
build_website(root,cfg,render,form,call,arrow)
from email_page import build_email
build_email(root,cfg,render,form,call,arrow)
from content_page import build_content
build_content(root,cfg,render,form,call,arrow)
from social_page import build_social
build_social(root,cfg,render,form,call,arrow)
from meta_page import build_meta
build_meta(root,cfg,render,form,call,arrow)
from google_page import build_google
build_google(root,cfg,render,form,call,arrow)
from paid_page import build_paid
build_paid(root,cfg,render,form,call,arrow)
from international_page import build_international
build_international(root,cfg,render,form,call,arrow)
from service_page import build_service
build_service(root, 'seo', cfg, render, form, portrait, home, arrow, diagonal)

from ai_page import build_ai
build_ai(root, cfg, render, portrait, arrow, diagonal)

from overview import build_overview
build_overview(root,cfg,render,form,call,arrow)

from uae import build_uae
build_uae(root,cfg,render,form,call,arrow)
from canada import build_canada
build_canada(root,cfg,render,form,call,arrow)
from australia import build_australia
build_australia(root,cfg,render,form,call,arrow)
from uk import build_uk
build_uk(root,cfg,render,form,call,arrow)
from usa import build_usa
build_usa(root,cfg,render,form,call,arrow)
from india import build_india
build_india(root,cfg,render,form,call,arrow)
from markets import build_markets
build_markets(root,cfg,render,form,call,arrow)

from insights import build_insights
build_insights(root, cfg, render, call, arrow)

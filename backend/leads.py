"""Same-origin WSGI POST endpoint. Private configuration comes from the environment."""
from datetime import datetime, timezone
from email.message import EmailMessage
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import json, os, re, secrets, smtplib, sqlite3, ssl, time, uuid

ENV=os.environ
cfg=json.loads((Path(__file__).resolve().parents[1]/'conversion/settings.json').read_text())
recipient=cfg['email']
goals={'Search visibility','Website experience','Content and messaging','Conversions','Local visibility',"I'm not sure yet",''}
pages={'uae','canada','australia','uk','usa','india','locations','services','conversion-rate-optimisation','branding-creative','website-design','email-marketing','content-marketing','google-ads','paid-advertising','home','seo','ai-seo','technical-seo','local-seo','ecommerce-seo','international-seo','about-us','contact-us','free-marketing-audit','legal','thank-you','audit-thank-you'}
def require(ok):
    if not ok: raise ValueError()

def validate(payload):
    require(isinstance(payload,dict))
    kind=payload.get('kind')
    require(kind in ('contact','audit'))
    data=payload.get('data')
    require(isinstance(data,dict) and not data.get('fax'))
    limits={'name':90,'email':180,'website':500}
    limits.update({'notes':2500,'goal':80} if kind=='audit' else {'message':4000,'phone':30,'currency':3,'budget':50,'amount':20})
    cro = kind=='audit' and data.get('service')=='Conversion Rate Optimisation'
    if kind=='contact' and 'target_market' in data:
        limits.update(target_market=120, target_area=250)
        if data.get('target_market')=='Canada':
            limits.update(campaign_language=60)
        if data.get('target_market')=='Australia':
            limits.update(contact_hours=160)
        if data.get('target_market')=='United Kingdom':
            limits.update(business_type=60)
    if cro:
        limits.update(desired_action=500)
    branding = kind=='audit' and data.get('service')=='Branding & Creative Design'
    design = kind=='audit' and data.get('service')=='Website Design & Development'
    if design:
        limits.update(project_type=30)
    content = kind=='audit' and data.get('service')=='Content Marketing'
    if content:
        limits.update(topic=500, business_goal=500)
    paid = kind=='audit' and data.get('service')=='Paid Advertising'
    if paid:
        limits.update(channel=24, campaign_goal=500)
    international = kind=='audit' and data.get('service')=='International SEO'
    if international:
        limits.update(target_market=120, priority_page=500)
    clean={}
    for k,limit in limits.items():
        v=data.get(k,'')
        require(isinstance(v,str) and len(v)<=limit)
        v=v.replace('\r\n','\n').strip()
        require(not re.search(r'[\x00-\x09\x0b-\x1f\x7f]',v) and ('\n' not in v or k in ('notes','message')))
        if v: clean[k]=v
    require(clean.get('name') and re.fullmatch(r"[a-zA-Z0-9_+.%'-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,63}",clean.get('email','')))
    if content:
        require((clean.get('topic') or clean.get('website')) and clean.get('business_goal'))
        clean['service']='Content Marketing'
    if design:
        require(clean.get('website') or clean.get('notes'))
        require(clean.get('project_type') in ('New site','Redesign','Online store','Landing page'))
        clean['service']='Website Design & Development'
    if cro:
        require(clean.get('desired_action'))
        clean['service']='Conversion Rate Optimisation'
    if branding:
        require(clean.get('website') or clean.get('notes'))
        clean['service']='Branding & Creative Design'
    if (kind=='audit' and not (content or design or branding)) or 'website' in clean:
        u=urlsplit(clean.get('website',''))
        require(u.scheme in ('https','http') and u.hostname and '.' in u.hostname and not u.username and not re.search(r'\s',u.netloc))
        _=u.port
    if kind=='audit':
        require(clean.get('goal','') in goals or clean.get('goal') in cfg['technicalIssues'])
        if paid:
            require(clean.get('channel') in ('Google Ads','Meta Ads','Both','Help me choose'))
            require(clean.get('campaign_goal'))
            clean['service']='Paid Advertising'
        elif international:
            require(clean.get('target_market'))
            clean['service']='International SEO'
        elif data.get('service') in ('SEO','AI SEO','Technical SEO','Local SEO','E-commerce SEO','Google Ads','Meta Ads','Email Marketing','Social Media Marketing'): clean['service']=data['service']
    else:
        require(clean.get('message'))
        if 'target_market' in data:
            countries=json.loads((Path(__file__).resolve().parents[1]/'conversion/locations.json').read_text())
            require(clean.get('target_market') in {r['name'] for r in countries if not r['parent']} | {'Another market / still deciding'})
        choices=data.get('services')
        require(isinstance(choices,list) and 1<=len(choices)<=len(cfg['services']) and all(v in cfg['services'] or v in cfg['hubServices'] for v in choices))
        clean['services']=', '.join(dict.fromkeys(choices))
        if 'phone' in clean: require(re.fullmatch(r'[+0-9() .-]{6,30}',clean['phone']))
        currency=clean.get('currency')
        if 'budget' in clean: require(clean['budget'] in cfg['ranges'].get(currency,[]))
        if 'amount' in clean: require(currency in ('GBP','AUD') and re.fullmatch(r'\d{1,9}(?:\.\d{1,2})?',clean['amount']))
        if 'budget' not in clean and 'amount' not in clean: clean.pop('currency',None)
    source=payload.get('attribution',{})
    require(isinstance(source,dict))
    for key in ('landing','submission','cta','utm_source','utm_medium','utm_campaign','utm_content','utm_term'):
        value=source.get(key)
        if not isinstance(value,str):continue
        if key.startswith('utm_'):
            if not re.fullmatch(r'[a-zA-Z0-9_-]{1,64}',value) or re.search(r'\d{7}',value):continue
        elif key=='cta':
            if value not in ('form','inline','announcement','mobile_invite','scroll_time'):continue
        elif value not in pages:continue
        clean[key]=value
    return kind,clean

def messages(kind,clean):
    audit=kind=='audit'
    sender=ENV['MAIL_FROM']
    owner=EmailMessage()
    owner['From']=sender
    owner['To']=recipient
    owner['Subject']=('New Free Audit Request' if audit else 'New Website Enquiry')+' — '+cfg['name']
    owner['Reply-To']=clean['email']
    owner.set_content('Received (UTC): '+datetime.now(timezone.utc).isoformat()+'\n\n'+'\n\n'.join(k.replace('_',' ').title()+': '+v for k,v in clean.items()))
    first=clean['name'].split()[0]
    response=EmailMessage()
    response['From']=sender
    response['To']=clean['email']
    response['Reply-To']=recipient
    response['Subject']="Your free marketing audit request is in!" if audit else f"We've received your message, {first}!"
    if audit:
        copy=['Thanks for sharing your website with Digital Hope Media.',"We've received your free marketing audit request and will get back to you within one business day to confirm the next steps.","If you'd like to share more about your business and goals, you can also book a free 30-minute discovery call."]
        if clean.get('service') == 'Conversion Rate Optimisation':
            response.replace_header('Subject', 'Your conversion review request is in!')
            copy[0] = 'Thanks for getting in touch with Digital Hope Media.'
            copy[1] = 'We’ve received your conversion review request and will get back to you within one business day to confirm the next steps.'
        if clean.get('service') == 'Branding & Creative Design':
            response.replace_header('Subject', 'Your brand review request is in!')
            copy[0] = 'Thanks for getting in touch with Digital Hope Media.'
            copy[1] = 'We’ve received your brand review request and will get back to you within one business day to confirm the next steps.'
        if clean.get('service') == 'Website Design & Development':
            response.replace_header('Subject', 'Your website review request is in!')
            copy[0] = 'Thanks for getting in touch with Digital Hope Media.'
            copy[1] = 'We’ve received your website review request and will get back to you within one business day to confirm the next steps.'
        if clean.get('service') == 'Email Marketing':
            response.replace_header('Subject', 'Your email review request is in!')
            copy[0] = 'Thanks for getting in touch with Digital Hope Media.'
            copy[1] = 'We’ve received your email marketing review request and will get back to you within one business day to confirm the next steps.'
        if clean.get('service') == 'Content Marketing':
            response.replace_header('Subject', 'Your content review request is in!')
            copy[0] = 'Thanks for getting in touch with Digital Hope Media.'
            copy[1] = 'We’ve received your content review request and will get back to you within one business day to confirm the next steps.'
        if clean.get('service') == 'Social Media Marketing':
            response.replace_header('Subject', 'Your social media review request is in!')
            copy[0] = 'Thanks for getting in touch with Digital Hope Media.'
            copy[1] = 'We’ve received your social media review request and will get back to you within one business day to confirm the next steps.'
        if clean.get('service') == 'Meta Ads':
            response.replace_header('Subject', 'Your Meta Ads review request is in!')
            copy[0] = 'Thanks for getting in touch with Digital Hope Media.'
            copy[1] = 'We’ve received your Meta Ads campaign review request and will get back to you within one business day to confirm the next steps.'
        if clean.get('service') == 'Google Ads':
            response.replace_header('Subject', 'Your Google Ads review request is in!')
            copy[1] = "We’ve received your Google Ads review request and will get back to you within one business day to confirm the next steps."
        if clean.get('service') == 'Paid Advertising':
            response.replace_header('Subject', 'Your campaign review request is in!')
            copy[1] = "We’ve received your campaign review request and will get back to you within one business day to confirm the next steps."
        if clean.get('service') == 'International SEO':
            response.replace_header('Subject', 'Your international SEO review request is in!')
            copy[1] = "We’ve received your international SEO review request and will get back to you within one business day to confirm the next steps."
        button='Book a Free Discovery Call'
        end='Looking forward to discovering what opportunities might be waiting for you.'
    else:
        copy=['Thanks for reaching out to Digital Hope Media.',"Your message has landed safely in our inbox, and we'll get back to you within one business day.","If you'd prefer to get a conversation in the calendar, you're welcome to book a free 30-minute discovery call."]
        button='Book Your Free Call'
        end='Looking forward to hearing more about your business.'
    lines=[f'Hi {first},']+copy
    signature=cfg['founder']+'\nFounder, '+cfg['name']
    tagline='For Brands That Hope for More.'
    response.set_content('\n\n'.join(lines+[button+': '+cfg['booking'],end,signature,tagline]))
    body=''.join(f'<p>{escape(v)}</p>' for v in lines)
    response.add_alternative(f"""<!doctype html><html lang="en"><meta name="viewport" content="width=device-width,initial-scale=1"><body style="background:#e3f4f2;margin:0;padding:18px;font:16px/1.65 Arial,sans-serif;color:#28383d">
<div style="max-width:560px;margin:auto;background:#fff8e9;padding:6%;border-radius:22px">
<strong style="color:#245466;font-size:22px">☀ {cfg['name']}</strong>{body}
<a style="display:inline-block;background:#f7c64d;color:#28383d;font-weight:bold;text-decoration:none;border-radius:30px;padding:12px 20px" href="{cfg['booking']}">{button} ↗</a>
<p>{end}</p><b>{cfg['founder']}</b><br>Founder, {cfg['name']}
<p style="color:#245466;font-weight:bold">{tagline}</p></div></body></html>""",subtype='html')
    return owner,response

def deliver(kind,clean):
    owner,reply=messages(kind,clean)
    local=ENV.get('LOCAL_CATCHER')=='1'
    with smtplib.SMTP('127.0.0.1' if local else ENV['SMTP_HOST'],int(ENV.get('SMTP_PORT',587)),timeout=8) as smtp:
        if not local:
            smtp.starttls(context=ssl.create_default_context())
            smtp.login(ENV['SMTP_USER'],ENV['SMTP_PASSWORD'])
        smtp.send_message(owner)
        try: smtp.send_message(reply)
        except (OSError,smtplib.SMTPException):
            print('Acknowledgement delivery failed',flush=True)

def submit(env):
    require(env['REQUEST_METHOD']=='POST' and env.get('CONTENT_TYPE','').split(';')[0]=='application/json')
    require(env.get('HTTP_ORIGIN') and env['HTTP_ORIGIN']==ENV['PUBLIC_ORIGIN'])
    length=int(env.get('CONTENT_LENGTH') or 0)
    require(0<length<=24576)
    payload=json.loads(env['wsgi.input'].read(length))
    kind,clean=validate(payload)
    uid=str(uuid.UUID(payload['id']))
    now=time.time()
    # One atomic reservation prevents concurrent double clicks and replay across workers.
    with sqlite3.connect(ENV['LEAD_DB'],isolation_level='IMMEDIATE') as db:
        db.execute('CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY, client TEXT, stamp REAL, sent INTEGER)')
        db.execute('DELETE FROM requests WHERE stamp<?',(now-86400,))
        client=sha256((ENV['RATE_SECRET']+env['REMOTE_ADDR']).encode()).hexdigest()
        row=db.execute('SELECT sent FROM requests WHERE id=?',(uid,)).fetchone()
        if row:return (200,True) if row[0] else (409,False)
        if db.execute('SELECT count(*) FROM requests WHERE client=? AND stamp>?',(client,now-600)).fetchone()[0]>=5:return 429,False
        db.execute('INSERT INTO requests VALUES (?,?,?,0)',(uid,client,now))
        db.commit()
        try:deliver(kind,clean)
        except Exception:
            db.execute('DELETE FROM requests WHERE id=?',(uid,))
            return 503,False
        db.execute('UPDATE requests SET sent=1 WHERE id=?',(uid,))
    return 200,False

def application(env,start_response):
    try:
        if env.get('PATH_INFO')!='/api/leads':code,dup=404,False
        elif not all(ENV.get(k) for k in ['PUBLIC_ORIGIN','LEAD_DB','MAIL_FROM','RATE_SECRET']):code,dup=503,False
        else:code,dup=submit(env)
    except (ValueError,TypeError,KeyError,AttributeError):code,dup=400,False
    except Exception:code,dup=503,False
    start_response(str(code)+(' OK' if code==200 else ' Error'),[('Content-Type','application/json'),('Cache-Control','no-store')])
    return [json.dumps({'received':code==200,'duplicate':dup}).encode()]

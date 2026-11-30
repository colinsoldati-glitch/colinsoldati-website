from pathlib import Path
from html import escape
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit, quote, unquote
import json, shutil, os, posixpath
from xml.sax.saxutils import escape as xml_escape
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'dist'; BASE='https://colinsoldati.com'; LANGS=('fr','en','de'); PAGES=('home','bio','events','media','contact')
def read(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def h(x): return escape(str(x or ''),quote=True)
def safe(x):
 x=str(x or ''); return quote(unquote(x),safe='/') if x.startswith('/assets/') and '..' not in unquote(x) and (ROOT/unquote(x).lstrip('/')).is_file() else (x if urlsplit(x).scheme=='https' and urlsplit(x).netloc else '')
def loc(d,l):
 d=d or {}; return d.get(l) or d.get('fr','')
labels=read('labels.json'); texts={l:read(f'content/{l}.json') for l in LANGS}; settings=read('content/settings.json'); events=[read(f.relative_to(ROOT)) for f in sorted((ROOT/'content/concerts').glob('*.json'))]; media=read('content/media.json')['items']; today=datetime.now(ZoneInfo('Europe/Zurich')).date().isoformat();
# Override only for deterministic local preview, never in the workflow.
today=os.environ.get('SITE_DATE',today)
valid=sorted([e for e in events if e.get('published') and e.get('date')],key=lambda e:(e['date'],e.get('time') or '')); upcoming=[e for e in valid if e['date']>=today]; past=[e for e in valid if e['date']<today][::-1]
slugs={'fr':['','biographie/','concerts/','medias/','contact/'],'en':['en/','en/biography/','en/concerts/','en/media/','en/contact/'],'de':['de/','de/biografie/','de/konzerte/','de/medien/','de/kontakt/']}
def route(l,p): return '/'+slugs[l][PAGES.index(p)]
def gallery_items():
 portrait=safe(settings.get('portrait') or '/assets/portrait.webp')
 initial={'type':'photo','image':portrait,'caption':{l:labels[l]['photo'] for l in LANGS},'alt':{'fr':'Portrait en noir et blanc de Colin Soldati tenant son violon.','en':'Black-and-white portrait of Colin Soldati holding his violin.','de':'Schwarzweissporträt von Colin Soldati mit seiner Violine.'},'credit':settings.get('credit','')}
 items=[m for m in media if m.get('published') and m.get('type') in ('photo','video') and safe(m.get('image') if m.get('type')=='photo' else m.get('url'))]
 if portrait and not any(m.get('type')=='photo' and m.get('image')==portrait for m in items): items.insert(0,initial)
 return items
def render(l,p):
 t=labels[l]; c=texts[l]; path=route(l,p); prefix=posixpath.relpath('/',path); prefix='' if prefix=='.' else prefix+'/'
 def rel(x): return prefix+x.lstrip('/') if x.startswith('/') else x
 def link(page,lang=l): return rel(route(lang,page)) or './'
 def asset(x): return rel(safe(x))
 def img(hero=False):
  return f'<figure class="portrait{" bio-image" if not hero else ""}"><img class="hero-img" src="{h(asset(settings.get("portrait") or "/assets/portrait.webp"))}" alt="{h(t["photo"])}" width="1101" height="1376" {"fetchpriority=high" if hero else "loading=lazy"} decoding="async">'+(f'<figcaption>{h(settings["credit"])}</figcaption>' if settings.get('credit') else '')+'</figure>'
 def brand(): return f'<a class="brand" href="{h(link("home"))}"><img class="brand-mark" src="{rel("/assets/logo.png")}" alt="" width="36" height="50"><span class="brand-name">COLIN SOLDATI<small>VIOLIN</small></span></a>'
 def external(url,txt,cls=''):
  return f'<a class="{cls}" href="{h(safe(url))}" target="_blank" rel="noopener noreferrer">{h(txt)} ↗</a>' if safe(url) else ''
 def social(): return ''.join(external(settings.get(k),v,'text-link social') for k,v in [('instagram','Instagram'),('youtube','YouTube')])
 def listing(items):
  months={'fr':'jan. fév. mars avr. mai juin juil. août sept. oct. nov. déc.'.split(),'en':'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(),'de':'Jan. Feb. März Apr. Mai Juni Juli Aug. Sept. Okt. Nov. Dez.'.split()}[l]
  if not items:return f'<p class="muted">{h(t["empty"])}</p>'
  out=[]
  for e in items:
   d=e['date']; meta=' · '.join(str(e.get(k)) for k in ('venue','city','time') if e.get(k)); details=loc(e.get('details',{}),l); out.append(f'<article class="event"><div class="event-date"><time datetime="{h(d)}"><strong>{h(d[8:10])}</strong><span>{months[int(d[5:7])-1]} {h(d[:4])}</span></time></div><div><h3>{h(loc(e["title"],l))}</h3><p>{h(meta)}</p>'+ (f'<p class="event-detail">{h(details)}</p>' if details else '')+'</div>'+external(e.get('url'),t['more'],'event-link')+'</article>')
  return ''.join(out)
 def gallery():
  entries=[]
  for m in gallery_items():
   cap=loc(m.get('caption',{}),l); credit=m.get('credit'); source=asset(m.get('image') if m.get('type')=='photo' else m.get('url'))
   alt_text=loc(m.get('alt',{}),l) or cap or t['photo']
   if m.get('type')=='photo':
    tile=f'<a class="gallery-photo" href="{h(source)}"><img loading="lazy" decoding="async" src="{h(source)}" alt="{h(alt_text)}"></a>'
   else: tile=external(m['url'],t['watch'],'video-tile')
   entries.append(f'<figure>{tile}<figcaption><strong>{h(cap)}</strong>'+ (f'<span>{h(t["credit"])} : {h(credit)}</span>' if credit else '')+'</figcaption></figure>')
  return '<section class="section gallery-section"><div class="media-grid">'+''.join(entries)+'</div></section>' if entries else ''
 nav=''.join(f'<a {"aria-current=page" if q==p else ""} href="{h(link(q))}">{h(t[q])}</a>' for q in PAGES)+external(settings.get('cadenza'),'Cadenza')
 langs=''.join(f'<a lang="{ll}" hreflang="{ll}" {"aria-current=true" if ll==l else ""} href="{h(link(p,ll))}">{ll.upper()}</a>' for ll in LANGS)
 header=f'<a class="skip" href="#main">↓ {h(t[p])}</a><header class="header"><div class="nav-wrap">{brand()}<button class="menu-toggle" aria-expanded="false" aria-controls="main-nav">{h(t["menu"])} <span>+</span></button><nav id="main-nav" aria-label="Navigation">{nav}</nav><div class="languages" aria-label="Language">{langs}</div></div></header>'
 heading=lambda title: f'<section class="page-heading"><h1>{h(title)}<span class="period">.</span></h1></section>'
 if p=='home':
  body=f'<section class="hero"><div class="hero-copy"><p class="eyebrow"><span class="dot"></span>{h(c["tag"])}</p><h1>Colin<br>Soldati<span class="period">.</span></h1><div class="actions"><a class="button" href="{h(link("events"))}">{h(t["all"])} ↗</a><a class="text-link" href="{h(link("bio"))}">{h(t["bio"])} →</a></div></div>{img(True)}</section><section class="section concerts"><div class="section-heading"><h2>{h(t["next"])}<span class="period">.</span></h2><a class="text-link" href="{h(link("events"))}">{h(t["all"])} ↗</a></div>{listing(upcoming[:3])}</section><section class="section about"><div><h2>{h(t["bio"])}<span class="period">.</span></h2></div><div><p class="lead">{h(c["intro"])}</p><a class="text-link" href="{h(link("bio"))}">{h(t["read"])} →</a></div></section>'
 elif p=='bio': body=heading(t['bio'])+f'<section class="bio-layout">{img()}<div class="prose">'+''.join(f'<p>{h(x)}</p>' for x in c['bio'].split('\n\n'))+'</div></section>'
 elif p=='events':body=heading(t['events'])+f'<section class="section event-page"><h2>{h(t["next"])}</h2>{listing(upcoming)}</section><section class="section event-page"><h2>{h(t["past"])}</h2>{listing(past)}</section>'
 elif p=='media':body=heading(t['media'])+f'<p class="lead media-intro">{h(t["media_intro"])}</p>'+gallery()
 else:
  endpoint=safe(settings.get('contact_endpoint')); disabled='' if endpoint else ' disabled'; notice='' if endpoint else '<p class="notice">'+h({'fr':'Le formulaire sera activé lors de la mise en ligne.','en':'The contact form will be enabled at launch.','de':'Das Kontaktformular wird bei der Veröffentlichung aktiviert.'}[l])+'</p>'
  privacy={'fr':'Vos informations servent uniquement à répondre à votre message.','en':'Your information is used only to reply to your message.','de':'Ihre Angaben werden nur zur Beantwortung Ihrer Nachricht verwendet.'}[l]
  body=heading(t['contact'])+f'<section class="contact-layout"><div><p class="lead">{h(c["contact"])}</p>{social()}</div><form class="contact-form" method="post"'+(f' action="{h(endpoint)}"' if endpoint else '')+f'>{notice}<label>{h(t["name"])}<input name="name" autocomplete="name" required maxlength="200"{disabled}></label><label>{h(t["email"])}<input type="email" name="email" autocomplete="email" required maxlength="254"{disabled}></label><label>{h(t["subject"])}<input name="subject" maxlength="200"{disabled}></label><label>{h(t["message"])}<textarea name="message" required rows="6" maxlength="6000"{disabled}></textarea></label><div class="trap" aria-hidden="true"><label>Website<input name="_gotcha" tabindex="-1" autocomplete="off"></label></div><button class="button" type="submit"{disabled}>{h(t["send"])} ↗</button><p class="fineprint">{h(privacy)}</p></form></section>'
 if p!='contact':body+=f'<section class="contact-strip"><p>{h(t["contact"])}</p><a class="text-link" href="{h(link("contact"))}">{h(t["contact_cta"])} ↗</a></section>'
  from privacy import privacy_section, privacy_link
 if p=='contact': body+=privacy_section(l)
 footer=f'<footer><div class="wrap footer-inner">{brand()}<p>© {today[:4]} Colin Soldati. {h(t["rights"])}</p><div>{social()}{privacy_link(l,link("contact"))}</div></div></footer>'
 title=f'Colin Soldati — {c["tag"]}' if p=='home' else f'{t[p]} — Colin Soldati | {c["tag"]}'
 desc={'home':{'fr':'Site officiel de Colin Soldati, violoniste suisse. Biographie, prochains concerts et contact.','en':'Official website of Swiss violinist Colin Soldati. Biography, upcoming concerts and contact.','de':'Offizielle Website des Schweizer Geigers Colin Soldati. Biografie, nächste Konzerte und Kontakt.'}[l],'bio':c['intro'],'events':{'fr':'Découvrez les prochaines dates de concerts de Colin Soldati, violoniste suisse, et les archives.','en':'Discover Swiss violinist Colin Soldati’s upcoming concerts and concert archive.','de':'Entdecken Sie die nächsten Konzerte des Schweizer Geigers Colin Soldati und das Konzertarchiv.'}[l],'media':t['media_intro'],'contact':c['contact']}[p]
 canonical=BASE+path; alt=''.join(f'<link rel="alternate" hreflang="{ll}" href="{BASE+route(ll,p)}">' for ll in LANGS)+f'<link rel="alternate" hreflang="x-default" href="{BASE+route("fr",p)}">'
 portrait=safe(settings.get('portrait') or '/assets/portrait.webp'); og=BASE+portrait if portrait.startswith('/') else portrait
 person={'@context':'https://schema.org','@type':'Person','@id':BASE+'/#person','name':'Colin Soldati','jobTitle':c['tag'],'url':BASE+'/','image':og}; same=[safe(settings.get(k)) for k in ('instagram','youtube') if safe(settings.get(k))];
 if same:person['sameAs']=same
 schema=person if p in ('home','bio') else {'@context':'https://schema.org','@type':'WebPage','name':title,'url':canonical,'about':{'@id':BASE+'/#person'}}
 if p=='media':
  schema['primaryImageOfPage']={'@type':'ImageObject','contentUrl':og}
  schema['image']=[{'@type':'ImageObject','contentUrl':BASE+safe(m['image']) if safe(m['image']).startswith('/') else safe(m['image']),'caption':loc(m.get('caption',{}),l),**({'creditText':m['credit']} if m.get('credit') else {})} for m in gallery_items() if m.get('type')=='photo']
 person.pop('@context', None)

 website = {
  '@type': 'WebSite',
  '@id': BASE + '/#website',
  'url': BASE + '/',
  'name': 'Colin Soldati',
  'inLanguage': list(LANGS),
  'publisher': {'@id': BASE + '/#person'}
 }

 if p in ('home', 'bio'):
  schema = {
   '@type': 'ProfilePage' if p == 'bio' else 'WebPage',
   'name': title,
   'url': canonical,
   'mainEntity': {'@id': BASE + '/#person'}
  }

 schema.pop('@context', None)
 schema['@id'] = canonical + '#webpage'
 schema['inLanguage'] = l
 schema['isPartOf'] = {'@id': BASE + '/#website'}

 schema = {
  '@context': 'https://schema.org',
  '@graph': [website, person, schema]
 }
 ld=json.dumps(schema,ensure_ascii=False).replace('<','\\u003c'); token=settings.get('analytics_token',''); analytics=f'<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon="{h(json.dumps({"token":token}))}"></script>' if token else ''
 return f'<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)}</title><meta name="description" content="{h(desc)}"><link rel="canonical" href="{canonical}">{alt}<meta property="og:type" content="website"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{h(og)}"><meta property="og:image:alt" content="{h(t["photo"])}"><meta name="twitter:card" content="summary_large_image"><link rel="icon" type="image/png" href="{rel("/assets/favicon.png")}"><link rel="stylesheet" href="{rel("/assets/style.css")}"><script type="application/ld+json">{ld}</script><script defer src="{rel("/assets/site.js")}"></script>{analytics}</head><body>{header}<main id="main" class="wrap">{body}</main>{footer}</body></html>'
if OUT.exists():shutil.rmtree(OUT)
OUT.mkdir();shutil.copytree(ROOT/'assets',OUT/'assets');(OUT/'.nojekyll').touch();
urls=[]
for l in LANGS:
 for p in PAGES:
  target=OUT/route(l,p).strip('/')/'index.html';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(render(l,p),encoding='utf-8');urls.append((l,p))
def sitemap_entry(l,p):
 images=[]
 if p in ('home','bio'): images=[safe(settings.get('portrait') or '/assets/portrait.webp')]
 if p=='media': images=[safe(m['image']) for m in gallery_items() if m.get('type')=='photo']
 images=list(dict.fromkeys(x for x in images if x.startswith('/assets/')))
 return '<url><loc>'+xml_escape(BASE+route(l,p))+'</loc>'+''.join('<image:image><image:loc>'+xml_escape(BASE+x)+'</image:loc></image:image>' for x in images)+'</url>'
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'+''.join(sitemap_entry(l,p) for l,p in urls)+'</urlset>',encoding='utf-8');(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n');(OUT/'404.html').write_text('<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="robots" content="noindex"><title>Page introuvable — Colin Soldati</title><h1>Page introuvable</h1><p><a href="/">Accueil / Home / Start</a></p></html>');print(f'Built {len(urls)} pages; {len(upcoming)} upcoming, {len(past)} archived.')

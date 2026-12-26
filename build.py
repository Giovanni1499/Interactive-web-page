import json,re,shutil,unicodedata,pathlib,html
BASE='https://www.example.com'   # <- il tuo dominio
NOINDEX=False                     # <- False quando le notizie saranno vere
R=pathlib.Path(__file__).parent; OUT=R/'public'
D=json.loads((R/'data.json').read_text('utf-8')); F=json.loads((R/'flags.json').read_text('utf-8'))
L=['en','it','es','fr']; COL={'en':1,'it':2,'es':3,'fr':4}
SECS=[k for k in D['SEC'] if k not in D['HIDDEN']]
ITEMS=[(i,n) for i,n in enumerate(D['NEWS']) if n[0] in SECS]
e=html.escape
for n in D['NEWS']:
    for c in COL.values(): n[c]=(n[c]+['',''])[:3]   # titolo, sommario, testo (gli ultimi due facoltativi)
def br(t): return e(t).replace('&lt;br&gt;','<br>')
def slug(t): return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower()).strip('-')
def path(l,sec=None,i=None,about=False):
    p=l+'/'
    if about: return p+'about/'
    if sec: p+=sec+'/'
    if i is not None: p+=slug(D['NEWS'][i][COL[l]][0])+'/'
    return p
def page(l,key,title,desc,main,sec=None,story=None):
    here=path(l,**key); up='../'*here.count('/'); u=D['UI'][l]
    href=lambda p:up+p+'index.html'
    name=lambda k:{'football':u['foot']}.get(k,D['SEC'][k][0])
    nav=''.join(f'<a style="--c:{D["SEC"][k][1]}" href="{href(path(l,sec=k))}"{" aria-current=\"page\"" if k==sec else ""}>{D["ICON"][k]} {e(name(k))}</a>' for k in SECS)
    langs=''.join(f'<a href="{href(path(x,**key))}">{F[x]}</a>' for x in L)
    alt=''.join(f'<link rel="alternate" hreflang="{x}" href="{BASE}/{path(x,**key)}">' for x in L)
    tick=''.join(f'<a href="{href(path(l,sec=n[0],i=i))}">{D["ICON"][n[0]]} {e(n[COL[l]][0])}</a>' for i,n in ITEMS)
    copy=tick.replace('<a ','<a aria-hidden="true" tabindex="-1" ')
    robots='<meta name="robots" content="noindex">' if NOINDEX else ''
    ctx=json.dumps({'story':story,'loc':D['LOC'][l],'u':u,'c':D['CTX'][l]},ensure_ascii=False).replace('<','\\u003c')
    f=OUT/here/'index.html'; f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(f'''<!doctype html>
<html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}
<link rel="canonical" href="{BASE}/{here}">{alt}
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}style.css"></head><body><div id="bar"></div><div class="page"><header>
<div class="top"><a href="{href(path(l,about=True))}">{e(u['about'])}</a><details id="lang"><summary>{F[l]} ▾</summary><div>{langs}</div></details></div>
<h1><a href="{href(path(l))}">{e(u['title'])}</a></h1><nav>{nav}</nav>
<div class="ticker"><b>{D['LATEST'][l]}</b><div class="track"><div id="ticker">{tick}{copy}</div></div></div></header>
<main>{main}</main></div><script>const PAGE={ctx};</script><script src="{up}app.js"></script></body></html>''','utf-8')
    return here
shutil.rmtree(OUT,ignore_errors=True); OUT.mkdir()
urls=[]
for l in L:
    u=D['UI'][l]; intro=D['INTRO'][l]
    urls.append(page(l,{},u['title'],intro[:155],f'<div class="narrow intro">{e(intro)}</div>'))
    urls.append(page(l,{'about':True},f"{u['about']} | {u['title']}",u['aboutText'].replace('<br>',' ')[:155],f'<section class="narrow"><h2>{e(u["about"])}</h2><p>{br(u["aboutText"])}</p></section>'))
    for sec in SECS:
        items=[(i,n) for i,n in ITEMS if n[0]==sec]; c=D['SEC'][sec][1]
        cards=''.join(f'<a class="card" style="--c:{c}" data-id="{i}" data-new="{D["MORE"][l][0]}" href="{slug(n[COL[l]][0])}/index.html"><div class="art"><span>{D["ICON"][sec]}</span></div><h2>{e(n[COL[l]][0])}</h2>{"<p>"+e(n[COL[l]][1])+"</p>" if n[COL[l]][1] else ""}<p class="note">{e(u["fake"])}</p></a>' for i,n in items)
        label=u['foot'] if sec=='football' else D['SEC'][sec][0]
        urls.append(page(l,{'sec':sec},f"{label} | {u['title']}",' '.join(n[COL[l]][0] for _,n in items),f'<div class="grid">{cards}</div>',sec))
        for k,(i,n) in enumerate(items):
            t=n[COL[l]]; j,m=items[(k+1)%len(items)]
            body=''.join(f'<p>{e(p)}</p>' for p in t[2].split('\n\n') if p)
            lead=f'<p><strong>{e(t[1])}</strong></p>' if t[1] else ''
            nxt=f'<a class="next" href="../{slug(m[COL[l]][0])}/index.html">{D["MORE"][l][1]}: {e(m[COL[l]][0])} →</a>' if len(items)>1 else ''
            main=f'<article class="narrow" style="--c:{c}"><div class="art"><span>{D["ICON"][sec]}</span></div><h2>{e(t[0])}</h2><p class="note">{e(u["fake"])}</p>{lead}{body}{nxt}<section class="comments" id="comments"></section></article>'
            urls.append(page(l,{'sec':sec,'i':i},f"{t[0]} | {u['title']}",t[1] or t[0],main,sec,i))
shutil.copy(R/'style.css',OUT); shutil.copy(R/'app.js',OUT)
(OUT/'index.html').write_text(f'<!doctype html><meta charset="utf-8"><title>{e(D["UI"]["en"]["title"])}</title><meta http-equiv="refresh" content="0;url=en/index.html"><a href="en/index.html">English</a>','utf-8')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}/{p}</loc></url>' for p in urls)+'</urlset>','utf-8')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
print(len(urls),'pagine')

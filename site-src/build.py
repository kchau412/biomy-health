#!/usr/bin/env python3
"""Builds the Biomy website from site-src/tpl (the approved designs) and kit.json (recipes, swaps).
  python3 site-src/build.py            -> the real site, into the repo root
  python3 site-src/build.py --test DIR -> a private test copy, into DIR
Each page is drawn once in Chrome so it can be read by search engines and without scripts."""
import re, json, sys, os, shutil, html, subprocess, time
SRC=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(SRC)
TEST='--test' in sys.argv; OUT=sys.argv[sys.argv.index('--test')+1] if TEST else ROOT
IDX='index.html' if TEST else ''
K=json.load(open(SRC+'/kit.json'))
ids={}
def reg(s): 
    for p in s.split():
        a,b=p.split('='); ids[b]=a+'.svg'
reg('milk=fc521f9c7f596964d44c17d8f2e565f2 bowl-jollof=3fdb260b3ccd049d8bd998cf424533c9 bowl-butter=52c32497e2117dbd48f956ba90f77832 bowl-tacos=7a9f993dba3134a21598053bafaebfd0 bowl-mapo=dcf467d42e11e25adcf7912993442483 yacht=83f638b92c7ce477a530a8783680831a ollie=aa549154028c362f2b5f9fa862783d51 hing=ed8a5dc07c595421b8c31321bc03c677 oil=0874bc1998255b4994058904b8a0bae8 spring=63bf04b516d1f43a87d3cb4fa0674851 onion=f11828b0ac91a73d2502a2d245500646 garlic=559b5f8a7f5a8ffc7ac04f7fc89531d5 chicken=10c28964eb070b49efdb019cd423eed6 beef=f9f5416b058dfdc5ac83810b5f5a2509 lamb=0e57512d628e70df54d3aa6ee86383d9 fish=487a1652c58cbc2a1e1c3a909e59bf6e prawns=11e6782e985df0eedaa926380cb0ff34 tofu=f2633d4dfa6955cc930d98c2e6d1b58f chickpeas=81d0aa65af7c9f344c454773365d6996 lentils=013ad51186c7bb06d9b55f3f2286f71e rice=ca391592830fde9ccb4d516fc635c579 noodles=658c0bfe7ecf8021d741cab1882bee2f quinoa=95c6fa5b662cbe4a74dd08f601dc1d76 potato=af6e75b233e0fe2bebc7a4d561cdcdb1 roti=b57a972b4a1fdf2e80cd3a4fd28833be carrot=f5a72cec99ef17e1e4b8929b3645d216 greens=8520b66da736d77103212e0f64c2ef74 cucumber=eca2e7898f0392329d2479a6fe2b1ac5 broccoli=4de381394375ab9792587380f98fc1a9 greenbeans=53d74a62aa04065ea0beb2b397e7e51f courgette=4a3a7c2b6b9159769da2a44bc3c2cf4e')
ids['c0f1c0f1c0f1c0f1c0f1c0f1c0f1c0f1']='cornflour.svg'
reg('buckwheat=b0b00000000000000000000000000001 oats=b0b00000000000000000000000000002 congee=b0b00000000000000000000000000003 mackerel=b0b00000000000000000000000000004 sardines=b0b00000000000000000000000000005 toast=b0b00000000000000000000000000006 blueberries=b0b00000000000000000000000000007 strawberries=b0b00000000000000000000000000008 raspberries=b0b00000000000000000000000000009 kiwi=b0b0000000000000000000000000000a orange=b0b0000000000000000000000000000b pineapple=b0b0000000000000000000000000000c walnuts=b0b0000000000000000000000000000d seeds=b0b0000000000000000000000000000e chia=b0b0000000000000000000000000000f')
reg('pork=44b0a7e226972b11039e3d0b9ad80af9 turkey=31a3db17a55edc61839afbabaf927a9e duck=9e3064e3ed8d91d66842911b9323dbc0 salmon=79948758950fc0895aaa095bc2b64740 paneer=a671ee1117fac6b5d96810ae46566887 edamame=34b46a1131c44ac7c446c1d6379740e3 sweetpotato=26aff321a7276c10d92f7820d8b9a83f plantain=cb4d3198c7161ba80b822a47cb334a21 polenta=87ce9d2aaf59d3f0a9e360307974ae74 millet=1f61102e87d322235bd2f8bbde8c51e0 yam=96c8caa1355f5a26caf750b5ace2ea89 pasta=54d44f13d9de4527ca0e12d4c1518f7c aubergine=298d011360af3dfb2655bba9a7cdc915 okra=adf435eb8c251b2fe72bc3abd7a1a09b kale=cc3b410f5bcb76daea53df8d7b0da279 cabbage=2750737748b0488eca1e1d9cefa7a285 parsnip=af83fa64bec5f8a9f6f37ad4d1e2a0d4 beansprouts=adce84b4889eeea27ec264dbffb6b300')
# the kitchen page names the rest itself: read "name": "/_blob/id" pairs from it
_k=open(SRC+'/tpl/Recipe.dc.html').read()
FILE={'b-':'bowl-','yog':'yog','beans':'beans','carrot':'carrot'}
for n,i in re.findall(r'"([\w-]+)": "/_blob/([0-9a-f]{32})"',_k):
    if i in ids: continue
    ids[i]=(('bowl-'+n[2:]) if n.startswith('b-') else {'mustard':'spice','cuminseed':'spice','paprika':'spice','h-coriander':'methi','h-parsley':'methi'}.get(n,n))+'.svg'
_m=open(SRC+'/tpl/Main.dc.html').read()
for i,n in zip(['b8b6cdababa45aaf369e1d4779b0e896','aa7b7a79a573c49a04270bf4c15aab65','37dcc033b2ab2d4e8513f88081890c62'],['beer','apple','mushroom']): ids[i]=n+'.svg'
used=set()
def art(i):
    f=ids[i]; assert os.path.exists(SRC+'/art/'+f),f; used.add(f); return f

P="M0-7C15-13 17-31 0-43C-17-31-15-13 0-7z"
def bloom(cols): return '<svg aria-hidden="true" viewBox="-48 -48 96 96"><g stroke="#1A1512" stroke-width="6" stroke-linejoin="round">'+''.join(f'<path{"" if i==0 else f" transform=\"rotate({i*60})\""} fill="{cols[i%len(cols)]}" d="{P}"/>' for i in range(6))+'<circle r="9" fill="#fff"/></g></svg>'
LOGO=bloom(["#CC452D","#F9D967","#F1A2BA","#6FB66F","#9AC9F3","#F19F51"]); FLORA=bloom(["#9AC9F3"])
NAV=[('What can I eat?','fodmap/'),("What's in my fridge?",'fridge/'),('Recipes','recipes/'),('Ask Flora','flora/')]

def split(name):
    s=open(f'{SRC}/tpl/{name}.dc.html').read()
    t=s[s.index('</helmet>')+9:s.index('</x-dc>')].strip()
    t=t[t.index('>')+1:t.rindex('</div>')]                       # inside the root div
    t=re.sub(r'<!--flora-->.*?<!--/flora-->','',t,flags=re.S)
    t=re.sub(r'<header style="background:.*?</header>','',t,flags=re.S)
    t=re.sub(r'<footer .*?</footer>','',t,flags=re.S)
    # phones: two dishes a row, stickers that clear the arrows, poster words that fit
    two='repeat(auto-fill, minmax(max(120px, 20%), 1fr))'
    t=t.replace('repeat(auto-fill, minmax(min(100%, 220px), 1fr))',two)
    if name=='Main':
        i=t.index('The cultural gap'); k=t.index('grid-template-columns: ',i); e=t.index(';',k); t=t[:k]+'grid-template-columns: '+two+t[e:]
    t=t.replace('height: min(146px, 13vw)','height: clamp(72px, 13vw, 146px)').replace('width: 104px; height: 104px;','width: clamp(66px, 9vw, 104px); height: clamp(66px, 9vw, 104px);').replace('font: 900 30px/1 Anybody','font: 900 clamp(19px, 2.6vw, 30px)/1 Anybody').replace("font: 700 17px/1.05 'DM Sans'","font: 700 clamp(14px, 1.6vw, 17px)/1.05 'DM Sans'")
    t=t.replace('text-transform: uppercase; font-size: 76px','text-transform: uppercase; font-size: clamp(50px, 13vw, 76px)').replace('text-transform: uppercase; font-size: 58px','text-transform: uppercase; font-size: clamp(44px, 12vw, 58px)')
    t=re.sub(r'<svg role="img" aria-label="Help yourself" viewBox="0 0 100 100" style="width: (1[01]\d|\d\d)px; height: \1px;',lambda m:f'<svg role="img" aria-label="Help yourself" viewBox="0 0 100 100" style="width: clamp(72px, {int(m[1])/11.6:.1f}vw, {m[1]}px); height: clamp(72px, {int(m[1])/11.6:.1f}vw, {m[1]}px);',t)
    t=t.replace('font-weight: 800; font-size: 32px; line-height: 1.1; letter-spacing: -0.01em','font-weight: 800; font-size: clamp(24px, 7.6vw, 32px); line-height: 1.1; letter-spacing: -0.01em')
    t=t.replace('right: -10px; bottom: -8px; width: 38px; height: 38px','right: -10px; bottom: -10px; width: clamp(24px, 3.2vw, 38px); height: clamp(24px, 3.2vw, 38px)')
    t=t.replace('minmax(220px, 1fr)','minmax(min(100%, 220px), 1fr)')
    t=re.sub(r' hint-placeholder-(val|count)="[^"]*"','',t)
    j=s[s.index('data-dc-script'):]; j=j[j.index('>')+1:j.index('</script>')]
    return t,j
class Page:
    def __init__(s,path,title,desc,body,js='',pink=True,nav='',prompt='Got a food question?',extra=''):
        s.__dict__.update(locals()); s.root='../'*path.count('/')
def link(p,t):
    """design links -> real links, relative so any copy of the site works"""
    r=p.root; h=lambda path,x='': (r+path+IDX or './')+x
    home=h('')
    for a,b in {'Main.dc.html#about':home+'#about','Dish.dc.html':h('flora/'),'Recipes.dc.html':h('recipes/'),'Mix.dc.html':h('fridge/'),'Learn.dc.html':h('fodmap/'),'Privacy.dc.html':h('privacy/'),'Main.dc.html':home}.items(): t=t.replace(f'href="{a}"',f'href="{b}"')
    t=re.sub(r'\{\{url:([\w/-]*)(#[\w-]+)?\}\}',lambda m:h(m[1],m[2] or ''),t)
    t=re.sub(r'/_blob/([0-9a-f]{32})',lambda m:r+'assets/art/'+art(m[1]),t)
    t=re.sub(r'art:([\w-]+\.svg)',lambda m:(used.add(m[1]),r+'assets/art/'+m[1])[1],t)
    assert '.dc.html' not in t,(p.path,re.findall(r'.{40}\.dc\.html',t)[:3]); return t
STARTERS=['How do I start a curry without onion?','Can I have chickpeas?','What do I use instead of garlic?']
def shell(p,drawn=None):
    r=p.root; home=(r+IDX) or './'; canon='https://biomy.health/'+p.path; e=html.escape
    nav=''.join(f'<a href="{r+u+IDX}"{" aria-current=\"page\"" if u==p.nav else ""}>{t}</a>' for t,u in NAV)+f'<a href="{home}#about">About</a><a class="cta" href="{home}#waitlist">Join the waitlist</a>'
    body=link(p,p.body); app=bool(p.js)
    main=(f'<div id="page">{drawn or ""}</div>\n<template id="page-tpl">{body}</template>') if app else f'<div id="page">{body}</div>'
    chat=f'''<div id="flora-starters">{''.join(f'<button type="button">{x}</button>' for x in STARTERS)}</div><div id="flora-stream" aria-live="polite"></div>
<form id="flora-form" class="askrow"><label class="sr" for="flora-q">Ask Flora</label><input id="flora-q" type="text" maxlength="500" autocomplete="off" placeholder="Ask about food"><button type="submit">Ask</button></form>
<small>What you ask is shared with a third-party AI service. Food guidance, not medical advice.</small>'''
    inline=p.path=='flora/' # this page has the chat on the page itself, so no pop-up, bar or button
    popup='' if inline else f'''<div class="bar"><div class="wrap">{e(p.prompt)}</div></div>
<div class="pillrow"><button class="pill" type="button" aria-expanded="false" aria-controls="flora-panel">{FLORA}<span>Ask Flora</span></button></div>
<section id="flora-panel" role="dialog" aria-label="Ask Flora" hidden><div class="fhead">{FLORA}<div><h2>I'm Flora, your AI kitchen friend.</h2><p>{e(p.prompt)}</p></div><button id="flora-close" type="button" aria-label="Close"><svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
{chat}</section>
'''
    if inline: main=f'''<section class="askpage" id="ask"><div class="wrap"><div class="askintro">{FLORA}<h1>Ask Flora</h1><p>{e(p.prompt)}</p></div>
<div id="flora-panel" class="inline">{chat}</div></div></section>
<script>if(location.hash.length>1)document.body.classList.add("has-dish")</script>
'''+main
    scripts=''
    if app: scripts=f'<script src="{r}assets/dc.js"></script>\n<script>\n{link(p,p.js)}\n</script>\n'
    return f'''<!DOCTYPE html>
<html lang="en" data-root="{r or './'}" data-index="{IDX}"{" data-test" if TEST else ""}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p.title)}</title>
{'<meta name="robots" content="noindex">' if TEST or p.extra=='noindex' else f'<link rel="canonical" href="{canon}">'}
{'<meta name="claude:search" content="Private test copy of the new Biomy website: low-FODMAP recipes, a fridge meal mixer, a food look-up and an Ask Flora chat box. Pink, white and dark green with drawn bowls of food.">' if TEST and not p.path else ''}<meta name="description" content="{e(p.desc)}">
<meta property="og:title" content="{e(p.title)}"><meta property="og:description" content="{e(p.desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}"><meta property="og:image" content="https://biomy.health/assets/share.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="{r}favicon.svg"><link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="preload" as="font" type="font/woff2" href="{r}assets/fonts/dm-sans.woff2" crossorigin><link rel="preload" as="font" type="font/woff2" href="{r}assets/fonts/anybody.woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/site.css">
<!-- Google loads only after a yes: see assets/consent.js -->
<script src="{r}assets/consent.js"></script>
</head>
<body>
<a class="skip" href="#page">Skip to the page</a>
{'<div class="testbar">Private test copy. Not the live site.</div>' if TEST else ''}
<header class="top{' pink' if p.pink else ''}"><div class="wrap"><a class="brand" href="{home}" aria-label="Biomy home">{LOGO}<span>biomy</span></a>
<button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav"><svg aria-hidden="true" viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
<nav id="nav" aria-label="Main">{nav}</nav></div></header>
{main}
<footer class="foot"><div class="wrap"><p>Biomy is a wellness platform. It does not provide medical advice, diagnosis, or treatment. In an emergency, call 999 in the UK or 911 in the US.</p>
<nav aria-label="Footer"><a href="{home}#about">About</a><a href="{r}privacy/{IDX}">Privacy</a><button type="button" data-cookies>Cookie choices</button><a href="https://instagram.com/biomy.health">Instagram</a><a href="mailto:hello@biomy.health">hello@biomy.health</a></nav></div></footer>
{popup}<script src="{r}assets/site.js"></script>
{scripts}</body>
</html>
'''
pages=[]
def one(s,a,b,n=1):
    assert s.count(a)==n,(a[:70],s.count(a)); return s.replace(a,b)
def tag(s,at,frm,to):
    """turn the element that contains text `at` from one tag into another"""
    i=s.index(at); a=s.rindex('<'+frm,0,i); b=s.index('</'+frm+'>',i); return s[:a]+'<'+to+s[a+len(frm)+1:b]+'</'+to+'>'+s[b+len(frm)+3:]

# ---- How many meals the mixer can make, counted from its own lists so the claim stays true when they change
_mix=open(SRC+'/tpl/Mix.dc.html').read(); _d=_mix[_mix.index('const DATA'):_mix.index('const KEYS')]
_ks=['spice','protein','grain','side']; _at=[_d.index(k+': [') for k in _ks]+[len(_d)]
COUNT=dict(zip(_ks,[len(re.findall(r"\{ id:'",_d[a:b])) for a,b in zip(_at,_at[1:])]))
MEALS=COUNT['spice']*COUNT['protein']*COUNT['grain']*COUNT['side']; _r=1000 if MEALS>10000 else 100; IDEAS=f'{MEALS//_r*_r:,}'; assert MEALS>MEALS//_r*_r
def callout(t,after,size):
    h="What's in your fridge?</h2>"; i=t.index(h)+len(h); assert t[i:].startswith('<p'),t[i:i+40]
    e=t.index('</p>',i); a=t.index('>',i)+1
    big=f'<p style="margin: 8px 0 0; font-family: Anybody, sans-serif; font-weight: 800; font-stretch: 84%; text-transform: uppercase; font-size: {size}; line-height: .98; color: #C9341C">More than {IDEAS} meal ideas</p>'
    return t[:i]+big+t[i:a]+after+t[e:]

# ---- Home
t,j=split('Main')
t=callout(t,"Swipe a row or use the arrows. Or shuffle, and I'll mix you a meal.",'clamp(27px, 4.4vw, 54px)')
a=t.index('<label for="dish"'); d0=t.rindex('<div',0,a); d1=t.index('</div>',a)+6
box=t[d0:d1]; box=box.replace('<div','<form id="home-dish"',1)[:-6]+'</form>'
box=re.sub(r'<a href="Dish.dc.html" (style="[^"]*)">Ask Flora</a>',r'<button type="submit" \1; border: 0; font-family: inherit; cursor: pointer">Ask Flora</button>',box); box=box.replace('type="text"','type="text" maxlength="80" autocomplete="off"')
t=t[:d0]+box+t[d1:]
for n,i in [('Jollof','jollof'),('Rajma','rajma'),('Biryani','biryani'),('Mapo tofu','mapo-tofu')]:
    t,c=re.subn(r'<a href="Dish.dc.html"( style="[^"]*">)'+n+'</a>',rf'<a href="{{{{url:flora/#{i}}}}}" data-track="suggestion_tap" data-k="dish" data-v="{i}"\1{n}</a>',t); assert c==1,n
# the four cultural-gap dishes open their own recipe
for n,i in [('Butter chicken','butter-chicken'),('Jollof-style rice','jollof'),('Beef tacos','beef-tacos'),('Mapo tofu','mapo-tofu')]:
    k=t.index('>'+n+'<',t.index('The cultural gap')); a=t.rindex('href="Recipes.dc.html"',0,k); t=t[:a]+f'href="{{{{url:recipes/{i}/}}}}"'+t[a+22:]
t=one(t,'See all the swaps','See all the swaps'); a=t.rindex('href="Learn.dc.html"',0,t.index('See all the swaps')); t=t[:a]+'href="{{url:fodmap/#swaps}}"'+t[a+20:]
k=t.index('>Cook this<'); a=t.rindex('href="Mix.dc.html"',0,k); t=t[:a]+'href="{{ cookHref }}"'+t[a+18:]
t=one(t,'Free to ask, a few times a day.','Free to ask.')
a=t.index('<label for="ask"'); d0=t.rindex('<div',0,a); d1=t.index('</div>',a)+6
t=t[:d0]+'<form id="home-ask" class="askrow" style="margin-top: 22px"><label class="sr" for="ask">Ask Flora</label><input id="ask" type="text" maxlength="500" autocomplete="off" placeholder="Ask about food"><button type="submit">Ask</button></form>'+t[d1:]
a=t.index('<label for="email"'); d1=t.index('</div>',a)
t=t[:a]+('<p style="margin: 0; font-weight: 700">The sign-up form goes here.</p><p style="margin: 8px 0 0">It can\'t load in this private test copy. On the real site it is your Tally form: name, email and what people want most.</p>' if TEST else '<iframe src="https://tally.so/embed/xXyy45?alignLeft=1&amp;hideTitle=1&amp;transparentBackground=1&amp;dynamicHeight=1" id="tally" loading="lazy" title="Join the Biomy waitlist" style="display: block; width: 100%; height: 760px; border: 0"></iframe>')+t[d1:]
j+='''
class Page extends Component { renderVals() { const a = this.state.at; return { ...super.renderVals(), cookHref: siteUrl('fridge/', KEYS.map((k) => a[k]).join('-')) }; } }
window.DISHES = '''+json.dumps([[d,v['r'],1] for d,v in K['DISH'].items()]+[[r['title'],r['id'],0] for r in K['REC'] if not r.get('link')])+''';
mountPage(new Page());'''
if not TEST: j+='\n{ const s = document.createElement("script"); s.async = true; s.src = "https://tally.so/widgets/embed.js"; document.body.appendChild(s); }'
HOME=t
pages.append(Page('','Biomy | Get your food back, low-FODMAP','Low-FODMAP recipes, swaps and an AI kitchen friend for the food you grew up with: Indian, West African, Chinese, Mexican and more.',t,j,prompt='Miss a dish? Tell me which one.'))

# ---- Cooking view gets a way to ask Flora
ASKBTN='<span style="display: flex; gap: 8px"><button type="button" data-ask aria-label="Ask Flora" style="width: 48px; height: 48px; border: 1.5px solid #14231C; border-radius: 50%; background: #fff; padding: 3px; cursor: pointer; flex: none">'+FLORA+'</button>'
def cookbar(t):
    i=t.index('See the full recipe'); a=t.rindex('<button',0,i); b=t.index('</button>',i)+9
    btn=t[a:b].replace('See the full recipe','Full recipe').replace('style="','style="white-space: nowrap; flex: none; ',1)
    t=t[:a]+ASKBTN+btn+'</span>'+t[b:]
    t=one(t,'font-weight: 700"><span>{{ title }}</span>','font-weight: 700"><span class="ctitle">{{ title }}</span>')
    assert 'style="flex: 1; height: 76px; ' in t
    return t.replace('style="flex: 1; height: 76px; ','class="nextstep" style="flex: 1; min-width: 0; min-height: 76px; ').replace('clamp(76px, 12vw, 160px)','clamp(62px, 12vw, 160px)')
# ---- Fridge
t,j=split('Mix'); t=cookbar(t)
# phones: each food group is two short rows you slide sideways, instead of one very long list
a=t.index('<sc-for list="{{ g.items }}"'); z=t.index('</sc-for>',a)+9; t=t[:a]+'<div class="chips">'+t[a:z]+'</div>'+t[z:]
_o='<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px">\n<span style="width: 66px; font-weight: 700">{{ g.label }}</span>'
t=one(t,_o,_o.replace('<div style','<div class="shelf" role="group" aria-label="{{ g.label }}" style'))
t=one(t,'<button type="button" aria-pressed="{{ vegan }}"','<button class="vegan" type="button" aria-pressed="{{ vegan }}"')
t=one(t,'<section aria-label="Your fridge"','<section class="fridge" aria-label="Your fridge"')
t=callout(t,f"{COUNT['spice']} seasonings, {COUNT['protein']} proteins, {COUNT['grain']} carbs, {COUNT['side']} sides. Tap everything you've got and I'll make a meal from it.",'clamp(27px, 4vw, 48px)')
t=one(t,f'More than {IDEAS} meal ideas','{{ ideasL }}'); _a=t.index(f"{COUNT['spice']} seasonings, "); t=t[:_a]+'{{ subL }}'+t[t.index('</p>',_a):]
j+='''
class Page extends Component {
  constructor() { super(); const h = location.hash.slice(1).split('-'); if (['soup', 'stew'].includes(h[4])) this.state.form = h.pop(); if (h.length === 4 && KEYS.every((k, i) => DATA[k].some((x) => x.id === h[i]))) { this.linked = true; this.state.at = Object.fromEntries(KEYS.map((k, i) => [k, h[i]])); } }
  goCook(on) { super.goCook(on); document.body.classList.toggle('cooking', on); track(on ? 'cook_start' : 'cook_finish', { recipe: 'fridge-mix' }); }
}
window.RECIPES = '''+json.dumps({r['id']:{'id':r['id'],'t':r['title'] if r['title'] in('Rajma','Jollof','Biryani') else r['title'][0].lower()+r['title'][1:],'src':'/_blob/'+next(k for k,v in ids.items() if v=='bowl-'+r['b']+'.svg'),'href':'../recipes/'+r['id']+'/'+IDX} for r in K['REC'] if not r.get('link')})+''';
const page = mountPage(new Page());
/* came from a link to one dish: start at the dish, not the ingredient list */
if (page.linked) requestAnimationFrame(() => document.querySelector('.yours').scrollIntoView());'''
t=one(t,'<section aria-label="{{ yours }}"','<section class="yours" aria-label="{{ yours }}"')
pages.append(Page('fridge/',"What's in my fridge? | Biomy",f'More than {IDEAS} low-FODMAP meal ideas. Tap what you have and get a meal for two, with amounts and steps.',t,j,nav='fridge/',prompt="Got something that's not on the list?"))

# ---- Kitchen: recipes, one page per recipe, and the taste question
kt,kj=split('Recipe'); kt=cookbar(kt)
i=kt.index('{{ x.meta }}'); a=kt.rindex('<button type="button" onClick="{{ x.tap }}"',0,i); b=kt.index('</button>',i)
kt=kt[:a]+'<a href="{{ x.href }}"'+kt[a+len('<button type="button" onClick="{{ x.tap }}"'):b]+'</a>'+kt[b+9:]
kt=kt.replace('cursor: pointer"><img src="{{ x.src }}" alt="" style="display: block; width: 100%; max-width: 250px">','text-decoration: none; display: block"><img src="{{ x.src }}" alt="" style="display: block; width: 100%; max-width: 250px">')
kt=one(kt,'No recipes for that yet. <a href="Dish.dc.html">Ask Flora</a>','No recipes for that yet. <a href="{{url:flora/}}" data-ask>Ask Flora</a>')
def section(cond):
    """the longest block shown when `cond` is true"""
    k='<sc-if value="{{ '+cond+' }}">'; out=[]
    for st in re.finditer(re.escape(k),kt):
        i=st.start(); d=0
        for m in re.finditer(r'<sc-if|</sc-if>',kt[i:]):
            d+=1 if m[0]=='<sc-if' else -1
            if d==0: out.append(kt[i:i+m.end()]); break
    return max(out,key=len)
PAGEJS='''
class Page extends Component {
  constructor(start) { super(); Object.assign(this.state, start); const h = location.hash.slice(1); if (KIND === 'recipe' && K.TASTE[h] && K.TW[start.id] && K.TW[start.id][h]) this.state.taste = h; if (KIND === 'recipe' && h === 'cook') this.state.view = 'cook'; if (KIND === 'taste') { const d = Object.values(K.DISH).find((x) => x.r === h); if (d) this.state.id = d.r; } this.state.people = this.rec().serves || 4; }
  open(id, view, taste) { if (view === 'taste') { if (KIND === 'taste') { super.open(id, view, taste); return; } location.href = siteUrl('flora/', id); return; } location.href = siteUrl('recipes/' + id + '/', taste); }
  go(view) { if (view === 'list') { location.href = siteUrl('recipes/'); return; } if (view === 'taste') { location.href = siteUrl('flora/', this.state.id); return; } super.go(view); document.body.classList.toggle('cooking', view === 'cook'); if (view === 'cook') track('cook_start', { recipe: this.state.id }); if (view === 'done') track('cook_finish', { recipe: this.state.id }); }
  renderVals() { const v = super.renderVals(); v.found = v.found.map((x) => { const r = K.REC.find((y) => y.title === x.title); return { ...x, href: r.link || siteUrl('recipes/' + r.id + '/') }; }); return v; }
}
'''
def kitchen(kind,start): return kj+f"\nconst KIND = '{kind}';"+PAGEJS+f"const page = mountPage(new Page({json.dumps(start)}));\n"
base=dict(view='list',id='jollof',q='',cui='All',taste='',step=0,people=4,left=0,run=False,up=False)
pages.append(Page('recipes/','Low-FODMAP recipes | Biomy','Butter chicken, jollof, tacos, mapo tofu: low-FODMAP versions of the dishes you miss, with onion and garlic swapped out.',section('isList').replace('Early version. No dietitian has checked it yet.','Early versions. No dietitian has checked them yet.'),kitchen('list',base),pink=False,nav='recipes/',prompt="Can't find your dish?"))
taste=tag(section('isTaste'),'{{ title }}','h1','h2')
taste=one(taste,'Oh, good one.','<span class="yes-dish">Oh, good one.</span><span class="no-dish">Or start with a dish</span>')
pages.append(Page('flora/','Ask Flora | Biomy','Tell Flora which dish you miss and what you want to taste. Get it back low-FODMAP.',taste,kitchen('taste',dict(base,view='taste')),nav='flora/',prompt="Tell me what you miss, what's in your kitchen, or what needs swapping. I'll help you keep the flavour."))
MIXES={'rajma':'garam-chickpeas-rice-tomatoes','jollof':'jollof-prawns-rice-okra','biryani':'garam-lamb-rice-aubergine','ginger-scallion-chicken':'fivespice-tofu-rice-bokchoy','chicken-tikka-masala':'tandoori-paneer-rice-spinach-stew','butter-chicken':'garam-paneer-rice-spinach-stew','tandoori-chicken':'tandoori-salmon-rice-cucumber','tarka-dal':'garam-lentils-millet-spinach-soup','jeera-aloo':'garam-paneer-potatoes-okra','beef-tacos':'taco-prawns-tortillas-tomatoes','kung-pao-chicken':'fivespice-duck-rice-greenpepper','mapo-tofu':'fivespice-pork-rice-bokchoy','beef-and-broccoli':'fivespice-tempeh-rice-broccoli','szechuan-beef':'fivespice-pork-rice-carrots','dan-dan-noodles':'fivespice-beef-noodles-beansprouts','lemon-chicken':'lemonherb-fish-potatoes-greenbeans','egg-drop-soup':'fivespice-chicken-noodles-bokchoy-soup','lemon-herb-roast-chicken':'lemonherb-salmon-potatoes-parsnips'}
def mixname(m):
    """what the fridge page will call this mix"""
    p=m.split('-'); form=p.pop() if p[-1] in('soup','stew') else ''; o=[]
    for k,i in zip(_ks,p):
        x=re.search(r"\{ id:'"+i+r"', w:'([^']+)'(?:, (?:pre|n):'([^']+)')?",_d[_at[_ks.index(k)]:_at[_ks.index(k)+1]]); assert x,(m,i); o.append(x[2] or x[1].lower())
    if form: pot={'chickpeas':'chickpea','lentils':'lentil','prawns':'prawn'}; x=re.search(r"\{ id:'"+p[3]+r"', w:'([^']+)'",_d[_at[3]:]); return f"{o[0]} {pot.get(o[1],o[1])} {form} with {o[2]} and {x[1].lower()}"
    return f'{o[0]} {o[1]} with {o[2]} and {o[3]}'
def withmix(t,rid):
    m=MIXES[rid]; k=t.index('Early version. No dietitian'); e=t.index('</div>',k)+6
    return t[:e]+f'<a class="link-card" style="margin-top: 26px" href="{{{{url:fridge/#{m}}}}}" data-track="recipe_to_mix" data-k="recipe" data-v="{rid}"><img src="/_blob/3d8dad2c3ba4572cd41eb2b665bf4b1a" alt=""><span><b>Got something else in the fridge?</b> Mix it. Start with {mixname(m)}, then change anything</span></a>'+t[e:]
rec=section('isRec')+section('isCook')+section('isDone')
for r in K['REC']:
    if r.get('link'): continue
    p=Page(f"recipes/{r['id']}/",f"Low-FODMAP {r['title'][0].lower()+r['title'][1:] if r['title'] not in ('Rajma','Jollof','Biryani') else r['title'].lower()} recipe | Biomy",f"{r['title']} made low-FODMAP, without onion or garlic. {r['cuisine']}, {r['minutes']} minutes, with step-by-step cooking.",withmix(rec,r['id']),kitchen('recipe',dict(base,view='recipe',id=r['id']))+f"track('recipe_view', {{ recipe: '{r['id']}' }}); if (page.state.view === 'cook') document.body.classList.add('cooking');",nav='recipes/',prompt='Missing an ingredient?')
    pages.append(p)

# ---- What can I eat?
t,j=split('Learn')
t=one(t,'Not in here yet. That doesn\'t mean it\'s fine to eat. <a href="Main.dc.html">Ask Flora</a>','Not in here yet. That doesn\'t mean it\'s fine to eat. <a href="{{url:flora/}}" data-ask>Ask Flora</a>')
def card(t,text,target):
    k=t.index('>'+text+'<'); a=max(t.rindex('href="#flags"',0,k) if 'href="#flags"' in t[:k] else -1,t.rindex('href="Main.dc.html"',0,k) if 'href="Main.dc.html"' in t[:k] else -1); e=t.index('"',a+6)+1
    return t[:a]+f'href="#{target}" data-track="learn_view" data-k="topic" data-v="{target}"'+t[e:]
for x,y in [("What's a FODMAP?",'fodmap'),('Flavour','flavour'),('Freebies','freebies'),('Portions','portions'),('Swaps','swaps')]: t=card(t,x,y)
H2='margin: 0; font-weight: 800; font-size: clamp(32px, 4.4vw, 52px); line-height: 1.06; letter-spacing: -0.02em; color: #0C4A35'
SEC=lambda i,h,sub,b: f'<section id="{i}" style="max-width: 1160px; margin: 0 auto; padding: 88px 28px 0"><h2 style="{H2}">{h}</h2><p style="margin: 14px 0 0; max-width: 34em; font-size: 19px">{sub}</p>{b}</section>\n'
a=HOME.index('<section id="learn"'); letters=HOME[a:HOME.index('</section>',a)+10].replace('id="learn"','id="fodmap"').replace('padding: 92px 28px 0','padding: 88px 28px 0'); letters=re.sub(r'<a href="Learn.dc.html".*?</a>','',letters,flags=re.S)
data=j
def items(): 
    out=[]
    for m in re.finditer(r"\{ id:'(\w+)', w:'([^']+)'([^}]*)\}",data[data.index('protein: ['):]): out.append((m[1],m[2],(re.search(r"max:'([^']+)'",m[3]) or [0,''])[1],(re.search(r"eq:'([^']+)'",m[3]) or [0,''])[1]))
    return out
IT=items(); ART={'tempeh':'tofu','potatoes':'potato','tortillas':'roti','carrots':'carrot','spinach':'greens','bokchoy':'greens','greenpepper':'pepper','tomatoes':'tomato','parsnips':'parsnip'}
HERBS=json.loads(re.search(r'const HERBS = (\[.*?\]);',j)[1])
free=[x for x in IT if not x[2]]; port=[x for x in IT if x[2]]; assert len(free)+len(HERBS)+len(port)==len(IT)+len(HERBS) and len(IT)==43,(len(free),len(port))
GRID='margin-top: 28px; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, {}px), 1fr)); gap: 12px'
pic=lambda i,s=54:f'<img src="art:{ART.get(i,i)}.svg" alt="" width="{s}" height="{s}">'
flav=f'<div style="{GRID.format(330)}">'+''.join(f'<div style="background: #F1F4F2; border-radius: 22px; padding: 16px 20px; display: flex; align-items: center; gap: 16px"><img src="art:{({"curryleaf":"spring","paprika":"spice","h-coriander":"methi"}).get(v[2],v[2])}.svg" alt="" width="64" height="64"><span><b style="display: block; font-size: 21px; line-height: 1.2">{v[0]}</b>{v[1]}</span></div>' for v in K['TASTE'].values())+'</div><a href="{{url:flora/}}" style="display: inline-block; margin-top: 24px; background: #0C4A35; color: #fff; text-decoration: none; font-weight: 700; border-radius: 16px; padding: 15px 24px">Try one on a dish</a>'
fr=f'<div style="{GRID.format(160)}">'+''.join(f'<div style="background: #DDF0E5; border-radius: 18px; padding: 10px 12px; display: flex; align-items: center; gap: 8px; font-weight: 700">{pic(i,44)}{w}</div>' for i,w,_,_ in free)+''.join(f'<div style="background: #DDF0E5; border-radius: 18px; padding: 10px 12px; display: flex; align-items: center; gap: 8px; font-weight: 700">{pic("methi",44)}{w}</div>' for w in HERBS)+'</div>'
po=f'<div style="{GRID.format(330)}">'+''.join(f'<div style="background: #FFF1BF; border-radius: 18px; padding: 12px 18px 12px 14px; display: flex; align-items: center; gap: 14px">{pic(i)}<span style="flex: 1; min-width: 0"><b style="display: block; font-size: 19px; line-height: 1.25">{w}</b>{q}</span><b style="font: 800 25px/1 Anybody, sans-serif; color: #0C4A35">{m}</b></div>' for i,w,m,q in port)+'</div>'
SWA={'cube':'cube'}
sw=f'<div style="{GRID.format(330)}">'+''.join(f'<div style="background: #FFF; border: 1.5px solid #DCE3DF; border-radius: 18px; padding: 12px 18px; display: flex; align-items: center; gap: 14px"><img src="art:{ {"greens":"greens","tortillas":"roti","carrots":"carrot"}.get(x["ta"],x["ta"])}.svg" alt="" width="54" height="54"><span><span style="color: #4A5A52">Instead of {x["w"][0].lower()+x["w"][1:]}</span><b style="display: block; font-size: 20px; line-height: 1.25">{x["to"]}</b></span></div>' for x in K['SW'])+'</div><p style="margin: 18px 0 0; font-weight: 600">Hing often contains wheat. Check the label if you avoid gluten.</p>'
# ---- Portions note. The full source list is kept privately in the project doc `claude/content-sources.md`.
po+='<p id="sources" style="margin: 22px 0 0; max-width: 40em; color: #4A5A52; font-size: 16px">We check our portions against NHS hospital guidance. Biomy isn\'t connected to the NHS, and no dietitian has checked our recipes yet. If your dietitian tells you something different, go with them.</p>'
new=letters+SEC('flavour','Get the flavour back','When a recipe says fry an onion, start here instead.',flav)+SEC('freebies','Freebies','Eat a normal plateful. Herbs included.',fr)+SEC('portions','Portions','Fine in small amounts. This is how much for one person, and what it looks like.',po)+SEC('swaps','This for that','11 swaps for the things you can\'t have.',sw)
i=t.index('<section id="flags"'); t=t[:i]+new+t[i:]
j+='''
let lookT;
class Page extends Component { setState(p) { super.setState(p); if ('q' in p && p.q.trim().length > 1) { clearTimeout(lookT); lookT = setTimeout(() => track('food_lookup', { found: this.renderVals().some ? 'yes' : 'no' }), 900); } } }
mountPage(new Page());'''
pages.append(Page('fodmap/','What can I eat? A plain low-FODMAP guide | Biomy',"Look up a food, see portions you can picture, and learn what a FODMAP is in two minutes.",t,j,pink=False,nav='fodmap/',prompt="Can't find a food?"))

# ---- Privacy (words match the live page of 28 December 2026, minus Google fonts, which are now our own files)
t,_=split('Privacy')
t=t.replace('Draft. Last updated: [DATE]','Draft for testing' if TEST else 'Last updated: '+time.strftime('%d %B %Y').lstrip('0'))
t=one(t,"<b>Google</b> supplies the fonts and, if you say yes, counts visits and ad clicks. GitHub and Google's font service see your IP address when a page loads.","<b>Google</b> counts visits and ad clicks, if you say yes. GitHub sees your IP address when a page loads.")
t=one(t,'<b>Google Analytics:</b> up to 14 months.','<b>Google Analytics:</b> up to 14 months.</p><p style="margin: 0 0 12px"><b>Your cookie choice:</b> saved in your browser for about six months, then we ask again.')
pages.append(Page('privacy/','Privacy | Biomy',"Biomy's privacy page. Plain English, no legalese.",t))
big=lambda h,p,extra='':f'<main style="background: #FFC2D1"><div class="wrap" style="padding-block: 60px 110px"><h1 style="margin: 0; font-family: Anybody, sans-serif; font-stretch: 78%; font-weight: 800; text-transform: uppercase; font-size: clamp(60px, 11vw, 148px); line-height: .9; color: #0C4A35">{h}</h1><p style="margin: 24px 0 0; max-width: 30em; font-size: 22px">{p}</p>{extra}</div></main>'
CTA=lambda u,x:f'<a href="{{{{url:{u}}}}}" style="display: inline-block; margin-top: 26px; background: #0C4A35; color: #fff; text-decoration: none; font-weight: 700; border-radius: 16px; padding: 15px 24px">{x}</a>'
pages.append(Page('thanks/',"You're on the list | Biomy","Thanks for joining the Biomy waitlist.",big("You're on the list.","Thanks for joining. We'll email you when the app is ready to try.",CTA('recipes/','Find something to cook')),extra='noindex'))
nf=Page('404.html','Page not found | Biomy','That page is not here.',big('Not here.',"That page has moved or never existed. Dinner's still on.",CTA('','Go to the homepage')),extra='noindex'); nf.root='/' if not TEST else ''; pages.append(nf)
MOVED={'about/':'#about','recipes/jollof-style-rice/':'recipes/jollof/','recipes/ginger-scallion-chicken-stir-fry/':'recipes/ginger-scallion-chicken/','recipes/chicken-tinga-style-rice-bowl/':'recipes/','recipes/moong-dal-khichdi/':'recipes/'}

def write(path,s):
    f=os.path.join(OUT,path+('index.html' if path=='' or path.endswith('/') else '')); os.makedirs(os.path.dirname(f) or '.',exist_ok=True); open(f,'w').write(s)
for p in pages:
    s=shell(p)
    if p.path=='thanks/': s=s.replace('<script src="../assets/site.js">',"<script>\n  gtag('config', 'AW-977348193');\n  gtag('event', 'sign_up', { method: 'waitlist' });\n  gtag('event', 'conversion', { send_to: 'AW-977348193/IeceCLidjcocEOHMhNID', value: 1.0, currency: 'USD' });\n</script>\n<script src=\"../assets/site.js\">")
    p.src=s; write(p.path,s)
for a,b in ({} if TEST else MOVED).items():
    r='../'*a.count('/'); u=r+(b if b.startswith('#') else b+IDX); u=(r+IDX+b) if b.startswith('#') else u
    write(a,f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>This page has moved | Biomy</title><link rel="canonical" href="https://biomy.health/{b}"><meta http-equiv="refresh" content="0; url={u}"></head><body><p>This page has moved. <a href="{u}">Go to the new page</a></p></body></html>\n')
for f in ['yacht.svg','ollie.svg']: used.add(f)
os.makedirs(OUT+'/assets/art',exist_ok=True)
for f in used: shutil.copy(SRC+'/art/'+f,OUT+'/assets/art/'+f)
if TEST:
    for f in ['dc.js','site.js','site.css','consent.js']: shutil.copy(ROOT+'/assets/'+f,OUT+'/assets/'+f)
    shutil.copytree(ROOT+'/assets/fonts',OUT+'/assets/fonts',dirs_exist_ok=True); shutil.copy(ROOT+'/favicon.svg',OUT)
else:
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>https://biomy.health/{p.path}</loc></url>\n' for p in pages if p.extra!='noindex')+'</urlset>\n')
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: https://biomy.health/sitemap.xml\n')
# draw each page once and save the result inside it
from playwright.sync_api import sync_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8123','-d',OUT],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context()
        c.route('**/*',lambda r: r.continue_() if 'localhost:8123' in r.request.url else r.abort()); g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append((g.url,str(e))))
        for p in pages:
            if not p.js: continue
            g.goto('http://localhost:8123/'+p.path+'index.html'); g.wait_for_selector('#page[data-ready]',state='attached',timeout=8000)
            inner=g.evaluate("document.getElementById('page').innerHTML"); assert '{{' not in inner,p.path
            write(p.path,p.src.replace('<div id="page"></div>','<div id="page">'+inner+'</div>',1))
        b.close(); assert not errs,errs
finally: srv.kill()
print(len(pages),'pages,',len(used),'drawings')

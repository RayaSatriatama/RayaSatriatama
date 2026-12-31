"""Run from the repository root. No third-party packages required."""
import base64, collections, datetime as dt, html, json, math, os, random, re, sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from xml.etree import ElementTree

user='RayaSatriatama'
home='https://github.com/'+user
name='Mohammad Raya Satriatama'
today=dt.datetime.now(dt.timezone.utc).date()
day=dt.timedelta(days=1)
out=Path('views/art')
out.mkdir(parents=True,exist_ok=True)
def api(path,query=None):
    req=Request('https://api.github.com/'+path,headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'raya-profile'},data=json.dumps({'query':query}).encode() if query else None)
    with urlopen(req,timeout=35) as f:
        return json.load(f)

def collect():
    person=api('users/'+user)
    repos=[]
    page=1
    while True:
        rows=api(f'users/{user}/repos?type=owner&per_page=100&page={page}')
        repos.extend(r for r in rows if not r['private'] and not r['fork'])
        if len(rows)<100:break
        page+=1
    for r in repos:
        r['bytes']=api('repos/'+user+'/'+quote(r['name'])+'/languages')
    result=api('graphql','{user(login:"RayaSatriatama"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}')
    if result.get('errors'):raise RuntimeError('Calendar unavailable')
    weeks=result['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    counts={d['date']:d['contributionCount'] for w in weeks for d in w['contributionDays']}
    if len(counts)<360 or not repos:raise ValueError('Incomplete GitHub data')
    return repos,person['followers'],counts,'Contributions'

if len(sys.argv)==3:
    snapshot=json.loads(Path(sys.argv[1]).read_text())
    repos,followers=snapshot['repos'],snapshot['followers']
    counts=collections.Counter(json.loads(Path(sys.argv[2]).read_text()))
    metric='Project commits'
else:
    repos,followers,counts,metric=collect()
projects=sorted((r for r in repos if r['name']!=user and not r.get('archived')),key=lambda r:r['pushed_at'],reverse=True)
recent=projects[:4]
top=sorted(projects,key=lambda r:-r['stargazers_count'])[:4]
stars=sum(r['stargazers_count'] for r in repos)
colors={'Python':'#68baff','Jupyter Notebook':'#ff9952','C++':'#ff527b','JavaScript':'#ffe36e','Go':'#31dcea','TypeScript':'#8097ff','HTML':'#ff795a','PHP':'#b599ff','Java':'#67ebbf'}
def color(lang):return colors.get(lang,'#c1d0ec')
def lang(r):return r['language'] or 'Other'
freq=collections.Counter()
for r in projects:freq.update(r.get('bytes',{lang(r):1}))
unit='Language bytes' if 'bytes' in projects[0] else 'Primary language by project'
langs=[(k,100*v/sum(freq.values())) for k,v in sorted(freq.items(),key=lambda p:(-p[1],p[0]))[:5]]
def esc(t):return html.escape(str(t))
def cut(s,n):return s if len(s)<=n else s[:n-1].rstrip()+'…'
def title(r):
    t=r['name']
    if t.startswith('Remote-Item-Request'):return 'Remote Item Request'
    return cut(t.replace('_',' ').replace('-',' '),22)
def desc(r):
    return {'wazuh-mcp-server':'Query Wazuh alerts through MCP','IoT-Trashcan':'Fuzzy logic for a smart waste bin','thesis_result':'Bilingual storytelling with LightRAG','Dicoding-GenAI-WebApps':'AI study tools for course material','ceritabelajar-pdf':'Ceritabelajar PDF tools'}.get(r['name'],'OpenCV hand and finger detection' if r['name'].startswith('Remote-Item') else cut(r['description'] or (lang(r)+' project'),38))
def link(r):return home+'/'+quote(r['name'])
W='#f6f6ff'
M='#b3bfda'
Y='#ffcd73'
N='#070b19'
def txt(x,y,s,z=16,c=W,b=500,anchor='start',mono=False):
    f='monospace' if mono else 'Arial, sans-serif'
    return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{z}" fill="{c}" font-weight="{b}" text-anchor="{anchor}">{esc(s)}</text>'
def box(x,y,w,h,c,r=0,attr=''):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}" {attr}/>'
def dot(x,y,r,c,a=''):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" {a}/>'
def line(d,c,w=1):return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"/>'
def group(x,y,s):return f'<g transform="translate({x} {y})">{s}</g>'
def glow(x,y,r,c):
    key='light'+str(x)+'_'+str(y)+'_'+c[1:]
    return f'<defs><radialGradient id="{key}"><stop stop-color="{c}" stop-opacity=".62"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>'+dot(x,y,r,'url(#'+key+')')
def sky(seed,n=105,h=400):
    rng=random.Random(seed)
    return '<g opacity=".63">'+''.join(dot(rng.randrange(900),rng.randrange(h),rng.choice([.6,1,1.3]),rng.choice([M,W,'#82afff'])) for _ in range(n))+'</g>'
def avatar(x,y,r):
    # Vector version of the public green identicon in the supplied recordings.
    return f'<g transform="translate({x} {y}) scale({r/100})"><g clip-path="url(#disc)">'+dot(0,0,100,'#f5f4f0')+'<path fill="#b9d55e" d="M-90 -90h36v36h36v36h-72zM90 -90h-36v36h-36v36h72zM-18 18h36v36h-36zM-90 54h36v36h-36zM54 54h36v36h-36z"/></g></g>'
defs="""<defs>
<clipPath id="disc"><circle r="100"/></clipPath>
<radialGradient id="halo"><stop stop-color="currentColor" stop-opacity=".68"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></radialGradient>
<linearGradient id="film" x2="1" y2=".35"><stop stop-color="#100a09"/><stop offset=".55" stop-color="#432419"/><stop offset="1" stop-color="#100f11"/></linearGradient>
<linearGradient id="night" x2="1" y2=".6"><stop stop-color="#101831"/><stop offset="1" stop-color="#060812"/></linearGradient>
</defs>"""
css=Path('profile/drift.css').read_text()+"""
@keyframes rise{from{opacity:.15;transform:translateY(9px)}to{opacity:1;transform:translateY(0)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{50%{opacity:.48}}
@keyframes grow{from{transform:scaleX(.04)}}
@keyframes comet{0%{transform:translate(-260px,0);opacity:0}15%,74%{opacity:1}100%{transform:translate(960px,75px);opacity:0}}
.enter{animation:rise .62s cubic-bezier(.16,1,.3,1) both}
.pulse{animation:pulse 5s ease-in-out infinite}
.drift{animation:drift 11s linear infinite}
"""
def save(key,h,art,title,w=900,bg='url(#night)',extra='',delay=0):
    data=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title>{esc(title)}</title>{defs}<style>@media (prefers-reduced-motion:no-preference){{{css}{extra}}}</style>'+box(0,0,w,h,bg,16)+f'<g class="enter" style="animation-delay:{delay}s">'+art+'</g></svg>\n'
    ElementTree.fromstring(data)
    (out/(key+'.svg')).write_text(data)
def img(key,alt,url='',width=100):
    s=f'<img src="art/{key}.svg" width="{width}%" alt="{esc(alt)}">'
    return f'<a href="{esc(url)}">{s}</a>' if url else s

hero=glow(720,154,310,'#fb8244')+'<g class="drift">'+avatar(718,151,119)+'</g>'
hero+=txt(38,43,'N O W   S T R E A M I N G',14,'#ff995a',700)
hero+=txt(36,110,'MOHAMMAD RAYA',50,W,800)+txt(36,160,'SATRIATAMA',50,W,800)
hero+=txt(39,197,'AI Engineering   /   Data Science',21,'#ffdec3',600)
hero+=txt(40,234,f'SEASON {today.year}    •    {len(repos)} repos    •    {langs[0][0]}    •    ★ {stars}',16,W,600)
hero+=box(40,257,165,39,W,6)+txt(56,283,'View profile   →',18,N,700)+txt(227,283,'@rayasatriatama',17,'#ffd7bd',500)
save('billboard',326,hero,name+' — AI Engineering and Data Science',bg='url(#film)')
def cards(kind,rows):
    cards=[]
    for i,r in enumerate(rows):
        key=kind+str(i)
        l=lang(r)
        c=color(l)
        st=r['stargazers_count']
        date=r['pushed_at'][:10]
        w,h=440,172
        if kind in ('recent','top'):
            c=['#fa497e','#9672fe','#ffbd51','#32d1bb'][i]
            a=glow(310,12,260,c)
            for j in range(9):
                a+=f'<g opacity=".23" transform="rotate({j*9} 343 56)">'+box(285,-8,116,128,'none',18,f'stroke="{c}" stroke-width="2"')+'</g>'
            a+=txt(22,35,(f'{i+1:02}   /   ★ {st}' if kind=='top' else 'PUSH   '+date),17,W,700,mono=True)
            a+=txt(20,84,title(r).upper(),25,W,800)+box(22,100,396,4,'#39373e')+box(22,100,[244,132,306,190][i],4,c)
            a+=txt(22,135,cut(desc(r),36),19)+txt(22,162,l,16,c,700)
        else:
            gal=kind=='bright'
            a=glow(394,15,146,'#554292' if gal else '#233570')
            a+=txt(20,32,(f'REPO_{i+1:02}' if gal else f'M O O N   {i+1:02}'),15,'#b7b5ff' if gal else Y,700,mono=True)
            a+=txt(19,69,title(r),25,W,700)+txt(20,101,cut(desc(r),35),18,M)
            a+=dot(26,138,6,c)+txt(40,144,f'{l}   ·   ★ {st}   ·   {r["forks_count"]} '+('fork' if r['forks_count']==1 else 'forks'),17,W,600)
            if gal:
                values=r.get('bytes',{})
                pct=100*values.get(l,0)/sum(values.values()) if sum(values.values()) else None
                a+=dot(391,49,31,'none','stroke="#38394a" stroke-width="5"')
                if pct is not None:a+=dot(391,49,31,'none',f'stroke="{c}" stroke-width="5" pathLength="100" stroke-dasharray="{pct:.1f} 100" transform="rotate(-90 391 49)"')
                a+=txt(391,54,f'{pct:.0f}%' if pct is not None else f'★ {st}',15,W,700,'middle')+txt(325,145,date,15,M)
            else:a+=dot(391,37,13,c)+f'<ellipse cx="391" cy="37" rx="24" ry="6" stroke="{c}" fill="none" transform="rotate(-26 391 37)"/>'
        save(key,h,a,r['name'],w,'#100f13' if kind in ('recent','top') else 'url(#night)',delay=i*.085)
        cards.append(img(key,r['name']+' — '+desc(r),link(r),49))
    return '\n\n'.join('<p align="center">'+''.join(cards[j:j+2])+'</p>' for j in (0,2))
solar=sky(3,165,488)+txt(28,36,'S O L A R   S Y S T E M',16,Y,700)+txt(870,36,unit,16,M,500,'end')
rules=''
bodies=''
for i,(l,pct) in enumerate(langs):
    x,y=110+i*61,62+i*25
    c=color(l)
    solar+=f'<ellipse cx="450" cy="245" rx="{x}" ry="{y}" fill="none" stroke="#303956" stroke-dasharray="3 4"/>'
    # Rotate in a scaled coordinate system, undo rotation and scaling on labels.
    period=[31,47,63,79,97][i]
    start=[-12,147,249,47,182][i]
    rules+=f'.o{i},.r{i}{{animation:spin {period}s linear infinite}}.r{i}{{animation-direction:reverse}}'
    radius=13+round(math.sqrt(pct)*1.65)
    planet=glow(0,0,radius*1.8,c)+dot(0,0,radius,c)+txt(0,6,{'Jupyter Notebook':'J','Python':'Py','TypeScript':'TS','JavaScript':'JS'}.get(l,l[:3]),16,N,700,'middle')
    planet+=f'<g style="animation:spin {7+i}s linear infinite">'+dot(radius+6,0,3,W)+'</g>'
    bodies+=group(450,245,f'<g transform="scale(1 {y/x:.6f}) rotate({start})"><g class="o{i}"><g transform="translate({x} 0)"><g class="r{i}"><g transform="rotate({-start}) scale(1 {x/y:.6f})">'+planet+'</g></g></g></g></g>')
    solar+=dot(88+180*i,440,5,c)+txt(88+180*i,468,f'{l.replace("Jupyter Notebook","Jupyter")} {pct:.0f}%',16,c,700,'middle')
solar+='<g class="pulse">'+glow(450,245,106,'#ffbe49')+'</g>'+dot(450,245,41,Y)+avatar(450,245,38)+bodies
solar+='<g style="animation:comet 18s linear infinite" transform="translate(0 0)">'+line('M4 58L98 64',M,1.5)+dot(98,64,3,W)+txt(110,70,title(recent[0]),14,M)+'</g>'
save('solar',490,solar,'Language orbits • '+unit,extra=rules)
sun=txt(34,38,'T H E   S U N',16,Y,700)+txt(34,85,name,34,W,700)+txt(34,121,'AI engineering   /   Speech recognition, retrieval and security automation',19,M)+txt(34,164,f'{followers} followers     ·     {len(repos)} repos     ·     {stars} stars',18,Y)+avatar(789,96,63)
save('sun',194,sun,name)
for mode in ['planets','elements']:
    a=txt(30,42,mode.title(),25,W,700)+txt(866,42,unit,17,M,500,'end')
    if mode=='elements':a=glow(780,90,225,'#472973')+sky(5,38,285)+a
    for i,(l,pct) in enumerate(langs):
        y=80+i*43
        a+=txt(32,y+6,l,18,W,600)+box(228,y-7,550,14,'#30334b',7)
        a+=group(228,y-7,box(0,0,550*pct/100,14,color(l),7,f'style="animation:grow .8s ease-out {i*.06}s both"'))
        a+=txt(865,y+6,f'{pct:.1f}%',17,W,700,'end')
    save(mode,289,a,unit)
def streak(v):
    current=best=0
    for n in v:
        current=current+1 if n else 0
        best=max(best,current)
    return current,best
daily=[counts.get((today-day*i).isoformat(),0) for i in reversed(range(365))]
current,best=streak(daily if daily[-1] else daily[:-1])
first=today-day*(175+today.weekday())
log=txt(30,43,'Orbit log',26,W,700)+txt(171,42,'26 weeks   /   '+metric,17,M)
for i in range(182):
    d=first+day*i
    if d>today:break
    v=counts.get(d.isoformat(),0)
    log+=box(31+i//7*21,69+i%7*21,17,17,['#1b2641','#315497','#5688ef','#84c5ff','#ffe0a9'][min(4,v.bit_length())],4,f'class="enter" style="animation-delay:{i//7*.022:.3f}s"')
for i,(label,n) in enumerate([(metric+' · 365d',sum(daily)),('Current streak',current),('Best streak · 365d',best)]):
    log+=txt(618,78+i*55,label,17,M)+txt(864,78+i*55,n,23,Y,700,'end')
save('activity',235,log,f'{sum(daily)} {metric} in 365 days. Current streak {current}, best {best} days.')
gal=glow(582,197,305,'#35245d')+sky(21,170,410)
rng=random.Random(56)
arms=''
for i in range(460):
    r=rng.uniform(14,286)
    t=i%4*math.pi/2+r/95+rng.gauss(0,.18)
    arms+=dot(round(r*math.cos(t)),round(r*math.sin(t)),rng.choice([.65,1,1.55]),['#a285f2','#6294db','#4d6095','#a2bbff'][i%4])
gal+=group(585,205,'<g transform="rotate(-13) scale(1 .53)"><g opacity=".63" style="animation:spin 160s linear infinite">'+arms+'</g></g>')
gal+=txt(31,43,'R E P O   G A L A X Y',16,'#b7acff',700)+txt(30,85,'@rayasatriatama',25,W,700)+txt(31,115,f'{len(repos)} repos    /    {stars} stars',17,M)
for i,(l,p) in enumerate(langs):gal+=dot(39,181+i*35,6,color(l))+txt(57,187+i*35,l,17,W)
for i,r in enumerate(top+[r for r in sorted(repos,key=lambda r:r['name']) if r not in top]):
    t=i*2.4
    rad=45+((i*73)%199)
    x,y=[(635,162),(492,243),(493,112),(684,279)][i] if i<4 else (round(585+rad*math.cos(t)),round(205+rad*.54*math.sin(t)))
    c=color(lang(r))
    size=4+3*math.sqrt(r['stargazers_count'])
    gal+='<g class="pulse">'+glow(x,y,3*size,c)+'</g>'+dot(x,y,size,c)+dot(x,y,2,W)
    if i<4:
        gal+=box(x-126,y+14,252,28,N,8)+txt(x,y+34,title(r)+'  ★ '+str(r['stargazers_count']),16,W,600,'middle')
save('galaxy',406,gal,'GitHub repositories, sized by stars and colored by primary language')
save('transmission',115,glow(155,28,218,'#473273')+glow(751,116,201,'#155267')+txt(34,66,'T R A N S M I S S I O N',18,M,700)+txt(854,68,'@rayasatriatama   ↗',26,W,700,'end'),'GitHub profile')
recent_cards=cards('recent',recent)
top_cards=cards('top',top)
moons=cards('moon',top)
bright=cards('bright',top)
social='[Portfolio](https://alikakafruits.my.canva.site/raya-satriatama-portofolio) · [LinkedIn](https://linkedin.com/in/rayasatriatama/) · [Kaggle](https://www.kaggle.com/mrayasatriatama) · [Email](mailto:rayasatriatama5@gmail.com)'
bio='I work on speech recognition, retrieval-augmented generation, and security automation.'
stack='`Python` · `SQL` · `PyTorch` · `FastAPI` · `PostgreSQL` · `Docker`'
hero=img('billboard',name+' • AI Engineering and Data Science',home)
solar=img('solar','Languages in orbit • '+unit,'#languages')
galaxy=img('galaxy','Explore all repositories',home+'?tab=repositories')
activity=img('activity',f'{sum(daily)} {metric} in the last 365 days',home+'?tab=overview')
def write(file,*sections):
    Path('views/'+file+'.md').write_text('\n\n'.join(sections)+'\n')
write('now-streaming',hero,bio,social,'### [Continue building]('+home+'?tab=repositories&sort=updated)',recent_cards,'### [Top on GitHub]('+home+'?tab=repositories&sort=stargazers)',top_cards,'### Cast',stack,'### Ratings',activity,img('planets',unit))
write('solar-system',solar,img('sun',name,home),'### Moons',moons,'### Languages',img('planets',unit),activity,social)
write('repo-galaxy','## '+name,'AI Engineering · Data Science',galaxy,f'{len(repos)} repos · {stars} stars · {sum(daily)} {metric.lower()} in 365 days · {best} days best streak · {followers} followers','### Brightest stars',bright,img('elements',unit),img('transmission','GitHub profile',home),social)
guide=Path('profile/guide.md').read_text().strip()
main='\n\n'.join([hero,bio,social,solar,'### Languages',stack,guide,'### Selected repositories',moons,activity,'<details>\n<summary><b>Repo Galaxy</b> · Explore all public repositories</summary>\n\n'+galaxy+'\n\n</details>'])
Path('README.md').write_text(main.replace('src="art/','src="views/art/')+'\n')

"""Build standalone, script-free SVGs from the approved vectors and current data."""
from datetime import date,timedelta
from html import escape
import json,math,random,re
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).parent
ART=json.loads((ROOT/'art.json').read_text())
ICONS=json.loads((ROOT/'icons.json').read_text())
OUT=Path('assets/raya')
HOME='https://github.com/RayaSatriatama'
N,W,B,O,Y,L='#0b122b','#fff3da','#83baff','#ff6338','#ffd66f','#284fc4'
COLORS={'Jupyter Notebook':O,'C++':W,'Python':B,'TypeScript':L,'Go':Y,
        'JavaScript':'#ffcf5f','HTML':'#ff9062','PHP':'#93aafa','Java':'#ffc179'}
PROJECTS={'thesis_result':('Agentic AI + LightRAG','Bilingual storytelling'),
          'wazuh-mcp-server':('Wazuh MCP','Security automation'),
          'Dicoding-GenAI-WebApps':('Dicoding GenAI','AI study tools'),
          'IoT-Trashcan':('IoT Trashcan','Sensor data & fuzzy logic')}
STACK=['Jupyter Notebook','C++','Python','TypeScript','Go','SQL','PyTorch','FastAPI','PostgreSQL','Docker']
STAR='M0 -12 Q1 -1 10 0 Q1 1 0 12 Q-1 1 -10 0 Q-1 -1 0 -12'
CSS="""
@keyframes spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes drift{50%{transform:translate(10px,-12px)}}
@keyframes pulse{0%,100%{opacity:.23;transform:scale(.77)}47%{opacity:1;transform:scale(1.12)}}
@keyframes twinkle{50%{opacity:.35}}
@keyframes bar{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes show{from{opacity:.32}to{opacity:1}}
.tw:nth-child(3n){animation:twinkle 5s ease-in-out infinite}
.spin{animation:spin 180s linear infinite}
.drifting{animation:drift 8s ease-in-out infinite}
.scan{animation:spin 16s linear infinite}
"""
def group(body,tr='',style=''):
    return f'<g transform="{tr}" style="{style}">{body}</g>'
def text(x,y,s,z,c=W,anchor='start',weight=600):
    return f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-weight="{weight}" font-size="{z}" text-anchor="{anchor}" fill="{c}">{escape(str(s))}</text>'
def dot(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def save(key,w,h,art,title,css='',width=1100):
    data=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{round(width*h/w)}" viewBox="0 0 {w} {h}" role="img">'
          f'<title>{escape(title)}</title><style>@media (prefers-reduced-motion:no-preference){{{CSS}{css}}}</style>'
          f'<rect width="{w}" height="{h}" fill="{N}"/>{art}</svg>\n')
    tree=ET.fromstring(data)
    ids=[el.attrib['id'] for el in tree.iter() if 'id' in el.attrib]
    assert len(set(ids))==len(ids) and set(re.findall(r'url\(#([^)]+)',data))<=set(ids)
    assert '<script' not in data and '<image' not in data
    (OUT/(key+'.svg')).write_text(data)
def picture(key,alt,wrapped=None):
    path='assets/raya/'+key
    tag=(f'<picture><source media="(max-width: 767px)" srcset="./{path}-mobile.svg">'
         f'<img alt="{escape(alt)}" src="./{path}.svg"></picture>')
    return f'<a href="{wrapped}">{tag}</a>' if wrapped else tag
def icon(name,size,color):
    if name not in ICONS:
        return text(0,6,name[:2],17,color,'middle')
    return f'<g transform="scale({size/24:.4f}) translate(-12 -12)" fill="{color}">'+ICONS[name]+'</g>'
def universe(langs,day):
    art=ART['orbit']
    css=''
    for i,(lang,p) in enumerate(langs):
        x=[138,220,307,396,485][i]
        y=round(65+x*.312)
        theta=[.3,2.7,4,5.8,3.24][i]
        period=[17.6,28,42,61,75][i]
        radius=[36,30,26,23,20][i]
        c=COLORS.get(lang,B)
        ink=W if c==L else N
        planet=dot(0,0,radius,c)+f'<path transform="scale({radius/100})" d="M-60 80 A100 100 0 0 0 60 -80 Q115 65 -60 80" fill="#071536" opacity=".24"/>'
        planet+=icon(lang,radius*(1.48 if lang=='Go' else 1.18),ink)
        planet+=f'<g class="sat{i}">'+dot(radius+8,0,3.5,W)+'</g>'
        # Counter-rotate the logo and undo vertical scaling to keep planets circular.
        phase=round(math.degrees(theta),3)
        body=group(planet,f'rotate({-phase}) scale(1 {x/y})')
        body=group(f'<g class="back{i}">{body}</g>',f'translate({x} 0)')
        art+=group(f'<g class="ring{i}">{body}</g>',f'translate(600 241) scale(1 {y/x}) rotate({phase})')
        css+=f'.ring{i}{{animation:spin {period}s linear infinite reverse}}.back{i}{{animation:spin {period}s linear infinite}}.sat{i}{{animation:spin {4+i}s linear infinite}}'
    # New order each UTC day. A full round has no duplicate skill.
    pool=[s for s in ICONS if s not in {l for l,_ in langs}]
    random.Random(day.isoformat()).shuffle(pool)
    art+='<defs><linearGradient id="tail"><stop stop-color="#83baff" stop-opacity="0"/><stop offset="1" stop-color="#83baff"/></linearGradient></defs>'
    for j,skill in enumerate(pool):
        base='<path d="M-124 -21L0 1L0 -3Z" fill="url(#tail)"/>'+dot(0,0,26,B)+dot(0,0,24,N)+icon(skill,33,W)
        art+=f'<g class="comet{j}" opacity="{int(j==0)}" transform="translate(85 97)"><title>{escape(skill)}</title>{base}</g>'
        css+=f'.comet{j}{{animation:flight {16*len(pool)}s linear {j*16-3}s infinite}}'
    if pool:
        css+='@keyframes flight{0%{transform:translate(-170px,60px);opacity:1}'+str(100/len(pool))+'%{transform:translate(1370px,290px);opacity:1}'+str(100/len(pool)+.01)+'%,100%{transform:translate(1370px,290px);opacity:0}}'
    stack=list(dict.fromkeys([lang for lang,_ in langs]+[tool for tool in STACK[5:]]))
    for mobile in [False,True]:
        suffix='-mobile' if mobile else ''
        columns=5 if mobile else 10
        row=''
        for j,name in enumerate(stack):
            size=83 if mobile else 46
            tint=['#ff884d',W,B,'#729bff',Y,Y,'#ff8059','#73dbd0','#a2c8ff','#69baff'][j]
            row+=group(icon(name,size,tint),f'translate({(j%columns+.5)*1200/columns} {555+j//columns*125})')
        save('universe'+suffix,1200,760 if mobile else 620,art+row,'Skill Universe · '+', '.join(stack),css)
def galaxy(repos,langs):
    ordered=sorted(repos,key=lambda k:(-repos[k]['stars'],k not in PROJECTS,k.lower()))
    positions=[(107,30),(-119,53),(-77,-82),(166,-90),(-133,-13),(123,-43),(-38,65),(-126,-51),(165,32),(-171,38),(83,-95),(86,128),(-186,-58),(220,-25),(-160,157),(-4,-155),(231,48),(-265,5),(195,-102),(-13,150)]
    art=ART['galaxy']
    defs=''
    labels=''
    css=''
    for i,name in enumerate(ordered):
        info=repos[name]
        color=COLORS.get(info['language'],B)
        size=min(20,4+3*math.sqrt(info['stars']))
        x,y=positions[i] if i<len(positions) else (round(303*math.cos(i*2.4)),round(165*math.sin(i*2.4)))
        defs+=f'<radialGradient id="glow{i}"><stop stop-color="{color}"/><stop offset=".3" stop-color="{color}" stop-opacity=".58"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
        body=f'<title>{escape(name)} · {info["stars"]} stars</title><g class="aura{i}">'+dot(0,0,size*4.5,f'url(#glow{i})')+'</g>'
        for factor,fill in [(1,color),(.43,'#fff')]:
            body+=f'<path d="{STAR}" fill="{fill}" transform="scale({factor*size/6.0})"/>'
        css+=f'.aura{i}{{animation:pulse {2.7+i*1.37%2.9:.2f}s ease-in-out -{i*1.13%4.7:.2f}s infinite}}'
        art+=group(body,f'translate({x} {y})')
        if i<4:
            tx,ty=[(177,88),(-183,111),(-119,-119),(185,-138)][i]
            short={'wazuh-mcp-server':'Wazuh MCP','Dicoding-GenAI-WebApps':'Dicoding GenAI','IoT-Trashcan':'IoT Trashcan'}.get(name,name)
            if name.startswith('Remote-Item-Request'):short='OpenCV'
            short=short if len(short)<=14 else short[:13]+'…'
            label=short+(f' ★ {info["stars"]}' if info['stars'] else '')
            labels+=f'<rect x="{tx-130}" y="{ty-24}" width="260" height="34" rx="7" fill="{N}"/>'+text(tx,ty,label,23,W,'middle')
    art='<defs>'+defs+'</defs>'+art+labels+ART['center']
    for mobile in [False,True]:
        bars=''
        for i,(lang,p) in enumerate(langs):
            c=COLORS.get(lang,B)
            x=34 if mobile else 14
            y=(550 if mobile else 61)+i*(86 if mobile else 93)
            width=734 if mobile else 292
            z=32 if mobile else 24
            bars+=dot(x,y-8,9,c)+text(x+26,y,lang,z)+text(x+26+width,y,f'{p:.0f}%',z,W,'end')
            bars+=f'<rect x="{x+26}" y="{y+17}" width="{width}" height="8" fill="#243458" rx="4"/>'
            edge='stroke="#83baff" stroke-width="1.5"' if c==L else ''
            bars+=group(f'<rect class="fill{i}" width="{width*p/100:.3f}" height="8" rx="4" fill="{c}" {edge}/>',f'translate({x+26} {y+17})')
            if not mobile:css+=f'.fill{i}{{animation:bar .85s ease-out {i*.06}s both}}'
        save('galaxy'+('-mobile' if mobile else ''),836 if mobile else 1200,960 if mobile else 500,
             group(art,'translate(0 0)' if mobile else 'translate(364 0)')+bars,'Repo Galaxy · top languages by bytes',css)

def activity(day,daily):
    assert len(daily)==365 and min(daily)>=0
    best=current=0
    for value in daily if daily[-1] else daily[:-1]:
        current=current+1 if value else 0
        best=max(current,best)
    days=175+day.weekday()+1
    cells=''
    css=''
    for i,n in enumerate(daily[-days:]):
        c=['#1e2e54',L,B,O,Y][min(n.bit_length(),4)]
        stamp=day-timedelta(days=days-1-i)
        cells+=f'<rect class="week{i//7}" x="{16+21*(i//7)}" y="{22+21*(i%7)}" width="17" height="17" rx="3" fill="{c}"><title>{stamp} · {n}</title></rect>'
    for j in range(26):css+=f'.week{j}{{animation:show .28s ease-out {j*.02}s both}}'
    def duration(n):
        return f'{n} day' if n == 1 else f'{n} days'
    summary=f'{sum(daily)} contributions in 365 days. Current streak {duration(current)}. Best streak {duration(best)}.'
    for mobile in [False,True]:
        numbers=''
        for j,(desc,value) in enumerate([('Contributions · 365d',sum(daily)),('Current streak',current),('Best streak · 365d',best)]):
            y=(227 if mobile else 57)+(54 if mobile else 46)*j
            numbers+=text(16 if mobile else 601,y,desc,29 if mobile else 21,W,'start',500)
            numbers+=text(556 if mobile else 914,y,value,32 if mobile else 25,Y,'end')
        save('log'+('-mobile' if mobile else ''),580 if mobile else 940,365 if mobile else 188,cells+numbers,summary,css)
    return summary

def main(data):
    OUT.mkdir(parents=True,exist_ok=True)
    day=date.fromisoformat(data['date'])
    repos=data['repos']
    assert all(info.get('public') is True for info in repos.values()), 'Non-public or unverified repo input'
    total=sum(data['bytes'].values())
    assert total>0 and repos
    langs=[(k,100*v/total) for k,v in sorted(data['bytes'].items(),key=lambda x:(-x[1],x[0]))[:5]]
    save('header',1200,428,ART['hero'],'Raya Satriatama · AI Engineering / Data Science')
    save('header-mobile',660,420,ART['compact'],'Raya Satriatama · AI Engineering / Data Science')
    universe(langs,day)
    galaxy(repos,langs)
    summary=activity(day,data['daily'])
    cards=[]
    for i,(name,(title,caption)) in enumerate(PROJECTS.items()):
        if name not in repos:continue
        info=repos[name]
        lang=info['language'] or 'No language'
        caption=f'{lang} · ★ {info["stars"]} · Forks {info["forks"]}'
        key='moon-'+str(i+1)
        for mobile in [False,True]:
            copy=text(0,242,title,36 if len(title)<18 else 33)+text(0,284,caption,min(29, int(660/len(caption))),B,'start',400)
            save(key+('-mobile' if mobile else ''),420,306,ART[name]+copy,title,width=136 if mobile else 198)
        cards.append(picture(key,name+' — '+caption,HOME+'/'+name))
    links='[Portfolio](https://alikakafruits.my.canva.site/raya-satriatama-portofolio) · [LinkedIn](https://linkedin.com/in/rayasatriatama/) · [Kaggle](https://www.kaggle.com/mrayasatriatama) · [Email](mailto:rayasatriatama5@gmail.com)'
    counts=data['counts']
    account=f'{counts["public"]} public repos (all)'
    parts=[picture('header','Raya Satriatama — AI Engineering / Data Science',HOME),links,
           '## Skill Universe',picture('universe','Languages in orbit from public non-fork repository bytes; selected tools — '+', '.join(STACK[5:])),
           '## Moons' if cards else '', '<p align="center">'+' '.join(cards)+'</p>' if cards else '',
           '## Repo Galaxy',
           f'[{len(repos)} public repos (excluding forks) · {sum(r["stars"] for r in repos.values())} stars ↗]({HOME}?tab=repositories)',
           picture('galaxy',', '.join(f'{k} {v:.0f}%' for k,v in langs),HOME+'?tab=repositories'),
           '## Orbit Log',picture('log','26 weeks · '+summary,HOME+'?tab=overview'),
           f'<sub>{account} · Calendar: {data["calendar_scope"]} · [Refresh every 5 min]({HOME}/RayaSatriatama/actions) · {day:%d %b %Y} UTC</sub>']
    readme='\n\n'.join(p for p in parts if p)+'\n'
    for path in re.findall(r'(?:srcset|src)="([^"]+)"',readme):assert Path(path).is_file()
    assert len(re.findall('class="aura', (OUT/'galaxy.svg').read_text()))==len(repos)
    assert 'gitskins.com' not in readme.lower()
    # Remove current-branch cards no longer present in the verified public set.
    for asset in OUT.glob('moon-*.svg'):
        if './'+asset.as_posix() not in readme:
            asset.unlink()
    print(summary, 'Moons:',len(cards),'languages:',langs)
    Path('README.md').write_text(readme)

if __name__=='__main__':
    main(json.loads(Path('public-data.json').read_text()))

"""Gera /es/index.html e /en/index.html a partir do index.html (PT) e adiciona o seletor de idioma.
Uso: python3 build.py <repo>"""
import re, json, sys, os
REPO=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__))
SRC=open(os.path.join(REPO,'index.html'),encoding='utf-8').read()
# remove seletor/hreflang de builds anteriores
SRC=re.sub(r'<!--i18n-->.*?<!--/i18n-->','',SRC,flags=re.S)
order=json.load(open(os.path.join(HERE,'strings.json'),encoding='utf-8'))
idx={s:i for i,s in enumerate(order)}
ATTRS=r'(alt|aria-label|placeholder|data-cap|title|content)'
LANGS={'pt':('pt-BR','PT','/'),'es':('es','ES','/es/'),'en':('en','EN','/en/')}
BASE='https://ekmpsvzla.github.io'
CSS='<!--i18n--><style>.lang{display:inline-flex;gap:10px;margin-left:18px}.lang a{color:var(--hero-muted);text-decoration:none}.lang a[aria-current=true]{color:var(--signal)}@media print{.lang{display:none}}</style><!--/i18n-->'
missing=set()

def build(code):
    tr=json.load(open(os.path.join(HERE,code+'.json'),encoding='utf-8')) if code!='pt' else {}
    def T(s):
        if code=='pt': return s
        if s not in idx: missing.add(s); return s
        return tr.get(str(idx[s]),s)
    src=SRC
    jm=re.search(r'(<script id="courses-data"[^>]*>)(.*?)(</script>)',src,re.S)
    courses=json.loads(jm.group(2))
    for r in courses:
        r['g']=T(r['g']); r['t']=T(r['t'])
        if r['by'] and r['by'] in idx: r['by']=T(r['by'])
    cj=json.dumps(courses,ensure_ascii=False).replace('</','<\\/')
    src=src[:jm.start()]+'@@COURSES@@'+src[jm.end():]
    out=[];mode=None
    for p in re.split(r'(<[^>]+>)',src):
        if p.startswith('<'):
            tl=p.lower()
            if tl.startswith('<script') or tl.startswith('<style'): mode='x'
            elif tl.startswith('</script') or tl.startswith('</style'): mode=None
            elif not mode:
                def ra(m):
                    if m.group(1)=='content' and ('viewport' in p or 'og:type' in p): return m.group(0)
                    return '%s="%s"'%(m.group(1),T(m.group(2)))
                p=re.sub(ATTRS+r'="([^"]*)"',ra,p)
            out.append(p)
        else:
            if not mode and re.search(r'[A-Za-zÀ-ÿ]',p):
                t=p.strip(); i=p.find(t)
                p=p[:i]+T(t)+p[i+len(t):]
            out.append(p)
    h=''.join(out).replace('@@COURSES@@',jm.group(1)+cj+jm.group(3))
    lang,lab,path=LANGS[code]
    h=h.replace('<html lang="pt-BR">','<html lang="%s">'%lang,1)
    # seletor de idioma no topo
    sw='<!--i18n--><span class="lang" aria-label="Idioma / Language">'+''.join(
        '<a href="%s" hreflang="%s" lang="%s"%s>%s</a>'%(
            ('..' if code!='pt' else '.')+LANGS[k][2] if k!='pt' or code!='pt' else './', LANGS[k][0], LANGS[k][0],
            ' aria-current="true"' if k==code else '', LANGS[k][1]) for k in LANGS)+'</span><!--/i18n-->'
    h=re.sub(r'(<div class="topbar">\s*<span>)(.*?)(</span>)',lambda m:m.group(1)+m.group(2)+m.group(3)+sw,h,count=1)
    # hreflang + css
    alt=''.join('<link rel="alternate" hreflang="%s" href="%s%s">'%(LANGS[k][0],BASE,LANGS[k][2]) for k in LANGS)
    alt+='<link rel="alternate" hreflang="x-default" href="%s/">'%BASE
    h=h.replace('</head>','<!--i18n-->'+alt+'<!--/i18n-->'+CSS+'\n</head>',1)
    if code!='pt':
        h=h.replace('src="foto.jpg"','src="../foto.jpg"')
        h=re.sub(r'(src|data-zoom)="img/',r'\1="../img/',h)
        sub={'es':[("'Todas'","'Todas'"),("' cursos · '","' cursos · '"),
                   ('Nenhum curso com esse termo. Tente outra palavra ou escolha "Todas".','Ningún curso con ese término. Pruebe otra palabra o elija "Todas".'),
                   ("2024:'BRASIL',2026:'HOJE'","2024:'BRASIL',2026:'HOY'"),("2017:'PERU'","2017:'PERÚ'")],
             'en':[("'Todas'","'All'"),("' cursos · '","' courses · '"),
                   ('Nenhum curso com esse termo. Tente outra palavra ou escolha "Todas".','No courses match that term. Try another word or choose "All".'),
                   ("2024:'BRASIL',2026:'HOJE'","2024:'BRAZIL',2026:'TODAY'"),
                   ("replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.');return f?s+','+f:s;","replace(/\\B(?=(\\d{3})+(?!\\d))/g,',');return f?s+'.'+f:s;")]}[code]
        for a,b in sub:
            if a not in h: print('AVISO: no encontrado en script:',a[:50])
            h=h.replace(a,b)
    return h

for code in ['es','en','pt']:
    h=build(code)
    d=REPO if code=='pt' else os.path.join(REPO,code)
    os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(h)
print('sin traducir (no estaban en la lista):',len(missing))
for s in list(missing)[:20]: print('  -',s[:90])

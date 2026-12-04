import re, json, sys
src=open(sys.argv[1],encoding='utf-8').read()
JM=re.search(r'(<script id="courses-data"[^>]*>)(.*?)(</script>)',src,re.S)
COURSES=json.loads(JM.group(2))
src=src[:JM.start()]+'<!--COURSES-->'+src[JM.end():]
ATTRS=r'(alt|aria-label|placeholder|data-cap|title|content)'
parts=re.split(r'(<[^>]+>)',src)
strings={}; order=[]
def add(s):
    if s not in strings: strings[s]=len(order); order.append(s)
mode=None
for p in parts:
    if p.startswith('<'):
        tl=p.lower()
        if tl.startswith('<script') : mode='script'; continue
        if tl.startswith('<style'): mode='style'; continue
        if tl.startswith('</script') or tl.startswith('</style'): mode=None; continue
        if mode: continue
        for m in re.finditer(ATTRS+r'="([^"]*)"',p):
            if m.group(1)=='content' and 'name="viewport"' in p: continue
            if m.group(1)=='content' and 'og:type' in p: continue
            if re.search(r'[A-Za-zÀ-ÿ]',m.group(2)): add(m.group(2))
    else:
        if mode: continue
        t=p.strip()
        if re.search(r'[A-Za-zÀ-ÿ]',t): add(t)
for r in COURSES:
    add(r['g']); add(r['t'])
    if r['by'] and re.search(r'certificado|Capítulo|Sindicato|Ministerio|Instituto|Universidad|Colegio|Asociación|Fundación|Consorcio',r['by']): add(r['by'])
json.dump(order,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(order))

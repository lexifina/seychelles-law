"""Seychelles French text (WIPO Lex PDF sc001fr) -> constitution/fr files. usage: build.py <pdftotext -layout text> outdir"""
import re,sys,os,json
t=open(sys.argv[1],encoding='utf8').read().replace('\f','\n'); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
L=[l.strip() for l in t.split('\n')]
s=next(i for i,l in enumerate(L) if l.strip()=='PREAMBULE' and i>20)
L=L[s:]
files={}; order=[]; cur=None
def start(name,head):
    global cur
    cur=name; files[name]=[head]; order.append(name)
start('preamble','# Préambule')
structure=[]; inhead=False
MARK=re.compile(r'^(\(\d+[A-Za-z]?\)|\([a-z]{1,3}\)|[a-z]{1,2}\)|\([ivx]+\)|\d+\.|[A-Z]\))\s')
for l in L[1:]:
    s_=l.strip()
    m=re.match(r'^Article (\d+[A-Z]?)(?:\s+(.*))?$',s_)
    if m and not cur.startswith('sch-'):
        n=m.group(1); start('art-'+n.lower().zfill(3 if n[-1].isdigit() else 4),'# Article '+n)
        if m.group(2): files[cur].append(m.group(2))
        continue
    m=re.match(r'^ANNEXE (\d)(?:\s+(.*))?$',s_)
    if m:
        start('sch-0'+m.group(1),'# Annexe '+m.group(1))
        if m.group(2): files[cur].append(m.group(2))
        continue
    if re.match(r'^CHAPITRE [IVX\d]+ :',s_) or (re.match(r'^PARTIE [IVX]+ :',s_) and cur and cur.startswith('art-')):
        structure.append([s_,cur]); inhead=True; continue
    if inhead and s_ and s_==s_.upper() and not re.match(r'^(ARTICLE|ANNEXE)',s_) and len(s_)<60:
        structure[-1][0]+=' '+s_; continue
    inhead=False
    if not s_: files[cur].append(''); continue
    files[cur].append(s_)
res={}
for k,v in files.items():
    paras=[v[0]]
    for l in v[1:]:
        if l=='': continue
        if len(paras)==1 or MARK.match(l) or re.match(r'^[A-ZÉÈ]{5,}\b',l) or paras[-1].rstrip().endswith(('.',';',':','?','!')) :
            paras.append(l)
        else:
            paras[-1]+=' '+l
    if k.startswith('art-'):
        np=[paras[0]]
        for p in paras[1:]: np+=re.split(r'(?<=[.;:]) (?=\(\d+\) [A-ZÀ-Ý])',p)
        paras=np
    res[k]=paras
for k,p in res.items():
    open(os.path.join(out,k+'.md'),'w',encoding='utf8',newline='\n').write('\n'.join(p)+'\n')
lines=['# Chapitres et parties']
for h,c in structure:
    nxt=order[order.index(c)+1]
    lines.append('%s (à partir de l\'article %s)'%(re.sub(r'\s+',' ',h),int(nxt[4:]) if nxt[4:].isdigit() else nxt[4:].upper()))
open(os.path.join(out,'structure.md'),'w',encoding='utf8',newline='\n').write('\n'.join(lines)+'\n')
print(len(res),'files; articles',sum(1 for k in res if k.startswith('art-')),'schedules',sum(1 for k in res if k.startswith('sch-')))

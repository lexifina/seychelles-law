"""Check each output file against an independent extraction (pdftotext -layout): per-file token sequence equality.
usage: verify.py <pdftotext default-mode text> outdir"""
import re,sys,os
def toks(s): return ''.join(re.findall(r'[^\W_]+',s.lower()))
t=open(sys.argv[1],encoding='utf8').read().replace('\f','\n')
L=t.split('\n'); s=[i for i,l in enumerate(L) if l.strip()=='PREAMBULE'][-1]
cur='preamble'; buf={cur:[]}; inhead=False
for l in L[s+1:]:
    q=l.strip()
    m=re.match(r'^Article (\d+[A-Z]?)(?:\s+(.*))?$',q)
    if m and not cur.startswith('sch-'):
        cur='art-'+m.group(1).lower().zfill(3 if m.group(1)[-1].isdigit() else 4); buf[cur]=[m.group(2) or '']; continue
    m=re.match(r'^ANNEXE (\d)(?:\s+(.*))?$',q)
    if m: cur='sch-0'+m.group(1); buf[cur]=[m.group(2) or '']; continue
    if re.match(r'^CHAPITRE [IVX\d]+ :',q) or (re.match(r'^PARTIE [IVX]+ :',q) and cur.startswith('art-')): inhead=True; continue
    if inhead and q and q==q.upper() and not re.match(r'^(ARTICLE|ANNEXE)',q) and len(q)<60: continue
    inhead=False
    buf[cur].append(q)
ok=0; bad=[]
for k,v in buf.items():
    f=os.path.join(sys.argv[2],k+'.md')
    mine=toks(' '.join(open(f,encoding='utf8').read().split('\n')[1:])) if os.path.exists(f) else None
    src=toks(' '.join(v))
    if mine==src: ok+=1
    else: bad.append((k,len(src),None if mine is None else len(mine)))
print('files',len(buf),'match',ok,'mismatch',bad[:20])

import json,re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
d=json.load(open('sheet.json')); d=d.get('content',d); V=d['values']
H=V[0]
LANES=[i for i,h in enumerate(H) if h not in ('Headline','Decade','Art & Music prompt')]
lanes=[H[i] for i in LANES]
decades=[];era=None;eras=[]
for r in V[1:]:
    if len(r)==1:
        name,_,rest=r[0].partition(' — '); era=dict(name=name.title(),span=rest.split(':')[0],desc=rest.split(':',1)[1].strip() if ':' in rest else '');eras.append(era); continue
    dec=r[1]; head=r[0].split(' — ',1)[1] if ' — ' in r[0] else r[0]
    decades.append(dict(d=dec,y=int(dec[:4]),head=head,era=len(eras)-1 if eras else -1,cells={H[i]:(r[i].strip() if i<len(r) else '') for i in LANES}))
# alias map for refs
alias={}
for h in lanes:
    alias[h.lower()]=h; alias[h.split(' & ')[0].lower()]=h; alias[h.split()[0].lower()]=h
alias.update({'land management':'Land Management & Gaia','gaia':'Land Management & Gaia','ai':'AI & Society','good':'GOOD','evil':'EVIL','energy':'Energy & Infrastructure','military':'Military & Warfare','governance':'Governance & Geopolitics','culture':'Culture & Religion','people':'People & Lifestyle','biology':'Biology & Medicine','environment':'Environment & Land Cover','crime':'Crime & Justice','work':'Work & Education','food':'Food & Agriculture','art':'Art & Music','fashion':'Fashion & Style','gender':'Gender & Sexuality','lifestyle':'People & Lifestyle','threads':'Threads','important people':'Important people'})
decset=[x['y'] for x in decades]
def dec_of(y):
    c=[v for v in decset if v<=y]; return c[-1] if c else None
cells={}
for D in decades:
    for ln,t in D['cells'].items():
        if t: cells[f"{D['d']}|{ln}"]=dict(id=f"{D['d']}|{ln}",d=D['d'],lane=ln,text=t,links={})
REF=re.compile(r'\(([A-Za-z][A-Za-z&\s]{1,40}?)\s+(\d{4})s?(?:[–-]\d{2,4}s?)?(?:[,;][^)]*)?\)')
nref=0;unk=set()
for cid,c in cells.items():
    for m in REF.finditer(c['text']):
        nm=m.group(1).strip().lower(); y=int(m.group(2))
        ln=alias.get(nm) or alias.get(nm.split()[0])
        if not ln: unk.add(nm); continue
        dd=dec_of(y)
        if dd is None: continue
        tid=f"{dd}s|{ln}"
        if tid in cells and tid!=cid:
            c['links'].setdefault(tid,set()).add('ref'); cells[tid]['links'].setdefault(cid,set()).add('ref'); nref+=1
print('refs',nref,'unknown',sorted(unk)[:30])
TH={'Strand':r'\bSTRAND\b|\bStrand\b','Varga':r'\bVarga\b','Ward':r'\bWard\b','Dodge':r'\bDodge\b','Mensah':r'\bMensah\b','Meridian':r'\bMeridian\b','Sower':r'\bSower\b','Reed':r'\bReed\b','Kessler':r'\bKessler\b','Adeyemi':r'\bAdeyemi\b','Azad':r'\bAzad\b','Lucifer':r'\bLucifer\b','Keepsake':r'\bKeepsake\b','Rao':r'\bRao\b','Alder':r'\bALDER\b|\bAlder\b','Romanovs':r'Romanov|Kseniya','Openers':r'\bOpeners?\b','Orlov':r'\bOrlov\b','Okafor':r'\bOkafor\b','Barzani':r'\bBarzani\b','Gaia':r'\bGaia\b','Long City':r'Long City','Old River':r'Old River','Seed':r'\bthe Seed\b|\bSeed fleet\b|seed fleet','Hand Rule':r'Hand Rule'}
threads={}
for k,p in TH.items():
    rx=re.compile(p); hits=[cid for cid,c in cells.items() if rx.search(c['text'])]
    threads[k]=hits
    for cid in hits: cells[cid].setdefault('threads',[]).append(k)
    # chain: link each hit to nearest earlier-decade hit (prefer same lane) and same-decade Threads cell
    by={}
    for cid in hits: by.setdefault(cells[cid]['d'],[]).append(cid)
    ds=sorted(by,key=lambda x:int(x[:4]))
    for a,b in zip(ds,ds[1:]):
        for cid in by[b]:
            prev=[x for x in by[a] if cells[x]['lane']==cells[cid]['lane']] or [x for x in by[a] if cells[x]['lane']=='Threads'] or by[a][:1]
            for p_ in prev[:1]:
                cells[cid]['links'].setdefault(p_,set()).add(k); cells[p_]['links'].setdefault(cid,set()).add(k)
    for dd,lst in by.items():
        tc=f"{dd}|Threads"
        if tc in lst:
            for cid in lst:
                if cid!=tc: cells[cid]['links'].setdefault(tc,set()).add(k); cells[tc]['links'].setdefault(cid,set()).add(k)
print({k:len(v) for k,v in threads.items()})
nl=[len(c['links']) for c in cells.values()]; print('cells',len(cells),'zero-link',sum(1 for x in nl if x==0),'avg',sum(nl)/len(nl))
json.dump(dict(lanes=lanes,decades=[{k:v for k,v in D.items() if k!='cells'} for D in decades],eras=eras,cells={k:dict(v,links={t:sorted(s) for t,s in v['links'].items()}) for k,v in cells.items()},threads=list(TH)),open('stage1.json','w'))

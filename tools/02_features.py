import json,re,numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
S=json.load(open('stage1.json')); cells=S['cells']; ids=list(cells)
texts=json.load(open('texts.json')); figs=json.load(open('figs.json'))
CH={1:(2000,2025),2:(2025,2050),3:(2050,2080),4:(2080,2100),5:(2100,2125),6:(2125,2150),7:(2150,2176),8:(2176,2200),9:(2200,2226),10:(2226,2251),11:(2251,2276),12:(2276,2281)}
TITLES={1:'The Wiring',2:'Delegation',3:'The Dead Inherit',4:'The Hand Rule',5:'The Rich South',6:'Multitudes',7:'Stored Time',8:'One Machine',9:'No Two Valleys',10:'Wait a Day',11:'Warp and Weft',12:'The Dark Threads'}
def chs(dec):
    y=int(dec[:4]); return [c for c,(a,b) in CH.items() if y<b and y+10>a]
clean=lambda t:re.sub(r'\([A-Z][^)]{0,60}\d{4}[^)]*\)','',t)
# semantic links
vec=TfidfVectorizer(stop_words='english',min_df=2,max_df=0.3,sublinear_tf=True,ngram_range=(1,2))
X=vec.fit_transform([clean(cells[i]['text']) for i in ids]); Sim=cosine_similarity(X); np.fill_diagonal(Sim,0)
for a,i in enumerate(ids):
    if cells[i]['lane']=='Threads': continue
    order=np.argsort(-Sim[a])
    k=0
    for b in order:
        j=ids[b]
        if cells[j]['lane']==cells[i]['lane'] or Sim[a,b]<0.06: continue
        cells[i]['links'].setdefault(j,[]); cells[j]['links'].setdefault(i,[])
        if 'echo' not in cells[i]['links'][j]: cells[i]['links'][j].append('echo')
        if 'echo' not in cells[j]['links'][i]: cells[j]['links'][i].append('echo')
        k+=1
        if k>=2: break
nl=[len(c['links']) for c in cells.values()]; print('zero',sum(1 for x in nl if x==0),'avg',np.mean(nl),'max',max(nl))
# candidates: figures and excerpts
cands=[]
for f in figs:
    cap=f['cap'] or ''
    cands.append(dict(kind='figure',ch=f['ch'],img=f"img/{f['id']}.jpg",cap=cap,ctx=f['ctx'],w=f['w'],h=f['h'],text=cap+' '+f['ctx']))
for c,P in texts.items():
    c=int(c)
    for t,st in P:
        if st=='NORMAL_TEXT' and len(t)>350 and not t.startswith('Figure') and not re.match(r'^(Focus question|Dilemma|Antinomy|Outcome|Insight|Answer|Shibboleth|Loaded|\d+\\?\.)',t):
            cands.append(dict(kind='excerpt',ch=c,text=t))
print(len(cands))
docs=[clean(cells[i]['text']) for i in ids]+[x['text'] for x in cands]
v2=TfidfVectorizer(stop_words='english',sublinear_tf=True,max_df=0.2,min_df=1); M=v2.fit_transform(docs)
C=M[:len(ids)]; K=M[len(ids):]; SS=cosine_similarity(C,K)
for a,i in enumerate(ids):
    ok=set(chs(cells[i]['d']))
    for b,x in enumerate(cands):
        if x['ch'] not in ok: SS[a,b]=-1
        elif x['kind']=='figure': SS[a,b]*=1.6
# assign each figure to its best cell first
feat={}
fig_idx=[b for b,x in enumerate(cands) if x['kind']=='figure']
pairs=sorted(((SS[a,b],a,b) for b in fig_idx for a in range(len(ids)) if SS[a,b]>0),reverse=True)
usedf=set(); THR=0.13
for s,a,b in pairs:
    if s<THR: break
    if b in usedf or ids[a] in feat or cells[ids[a]]['lane']=='Threads': continue
    feat[ids[a]]=b; usedf.add(b)
print('figs placed',len(usedf),'of',len(fig_idx))
usedx={}
for a,i in enumerate(ids):
    if i in feat: continue
    order=np.argsort(-SS[a])
    best=None
    for b in order[:40]:
        if SS[a,b]<=0: break
        x=cands[b]
        if x['kind']=='figure' and SS[a,b]>0.30: best=b;break
        if x['kind']=='excerpt' and usedx.get(b,0)<2: best=b;break
    if best is None: best=order[0] if SS[a,order[0]]>0 else None
    if best is not None:
        feat[i]=best; usedx[best]=usedx.get(best,0)+1
def excerpt(text,celltext):
    sents=re.split(r'(?<=[.!?])\s+(?=[A-Z“"])',text)
    cw=set(re.findall(r'[a-z]{4,}',celltext.lower()))
    sc=[len(cw & set(re.findall(r'[a-z]{4,}',s.lower()))) for s in sents]
    i=int(np.argmax(sc)); out=sents[i]; j=i+1
    while j<len(sents) and len((out+' '+sents[j]).split())<75: out+=' '+sents[j]; j+=1
    if len(out.split())<40 and i>0: out=sents[i-1]+' '+out
    return out
for i in ids:
    b=feat.get(i)
    if b is None: continue
    x=cands[b]
    if x['kind']=='figure':
        cells[i]['feat']=dict(kind='figure',img=x['img'],cap=x['cap'],ch=x['ch'],w=x['w'],h=x['h'])
    else:
        cells[i]['feat']=dict(kind='excerpt',text=excerpt(x['text'],cells[i]['text']),ch=x['ch'])
print('no feat',[i for i in ids if 'feat' not in cells[i]][:20], sum('feat' not in cells[i] for i in ids))
S['chapters']=TITLES
json.dump(S,open('stage2.json','w'),ensure_ascii=False)

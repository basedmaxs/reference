import glob, json, re, difflib
norm=lambda w: re.sub(r"[^a-z0-9]","",w.lower().replace('1','i').replace('l','i').replace('|','i'))
STOP=set("the and that with this they then from have been were your what when into just there their about would could which while where because before after".split())
out={}
for d in sorted(glob.glob('archive/*')):
    name=d.split('Ricks_Clips_-_')[1]; tr=json.load(open(f'{d}/analysis/transcript.json')); oc=sorted(json.load(open(f'{d}/analysis/ocr_captions.json')).values(),key=lambda x:x['t'])
    sus=[]
    for seg in tr['segments']:
        for w in seg['words']:
            wn=norm(w['word'])
            if len(wn)<4 or wn in STOP: continue
            win=[f for f in oc if w['start']-1.3<=f['t']<=w['end']+1.3]
            toks=[norm(t) for f in win for t in f['text'].split()]; blob=''.join(toks)
            if wn in blob or any(difflib.SequenceMatcher(None,wn,t).ratio()>=0.8 for t in toks): continue
            if any(wn[:max(4,len(wn)-2)] in t for t in toks): continue
            sus.append((round(w['start'],1),w['word'],' | '.join(f['text'] for f in win if f['text'])[:70]))
    out[name]=sus; print(f'== {name}: {len(sus)} curiga')
    for t,a,b in sus: print(f'   {t:>5}s {a!r:16} layar: {b}')
json.dump(out,open('.shim/suspect.json','w'))

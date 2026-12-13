import glob, json, re, difflib, os
norm=lambda w: re.sub(r"[^a-z0-9$%']","",w.lower())
res={}
for d in sorted(glob.glob('archive/*')):
    name=d.split('Ricks_Clips_-_')[1]; tr=json.load(open(f'{d}/analysis/transcript.json')); oc=json.load(open(f'{d}/analysis/ocr_captions.json'))
    frames=sorted(oc.values(),key=lambda x:x['t']); diffs=[]
    for seg in tr['segments']:
        tw=[w for w in seg['words']]; twn=[norm(w['word']) for w in tw]
        seq=[]
        for fr in frames:
            if seg['start']-0.4<=fr['t']<=seg['end']+0.6:
                for tok in fr['text'].split():
                    n=norm(tok)
                    if n and (not seq or seq[-1]!=n): seq.append(n)
        sm=difflib.SequenceMatcher(None,twn,seq,autojunk=False)
        for op,i1,i2,j1,j2 in sm.get_opcodes():
            if op=='replace' and (i2-i1)<=3 and (j2-j1)<=3:
                diffs.append((round(tw[i1]['start'],1),' '.join(twn[i1:i2]),' '.join(seq[j1:j2])))
    res[name]=diffs
    print(f'== {name}: {len(diffs)} beda dari {sum(len(s["words"]) for s in tr["segments"])} kata')
    for t,a,b in diffs: print(f'   {t:>5}s  asr={a!r:28} layar={b!r}')
json.dump(res,open('.shim/align_diffs.json','w'))

import glob, json, re, difflib, collections
n=lambda w: re.sub(r"[^a-z]","",w.lower())
for d in sorted(glob.glob('archive/*')):
    name=d.split('Ricks_Clips_-_')[1]; tr=json.load(open(f'{d}/analysis/transcript.json')); oc=sorted(json.load(open(f'{d}/analysis/ocr_captions.json')).values(),key=lambda x:x['t'])
    vocab={n(w['word']) for s in tr['segments'] for w in s['words']}; blob=''.join(n(w['word']) for s in tr['segments'] for w in s['words'])
    seen=collections.OrderedDict()
    for f in oc:
        for tok in f['text'].split():
            t=n(tok)
            if len(t)<4 or tok.isupper() or not tok.isalpha() and not re.fullmatch(r"[A-Za-z']+[.,?!]*",tok): continue
            if t in vocab or t in blob or t.rstrip('s') in vocab or t+'s' in vocab: continue
            if difflib.get_close_matches(t,vocab,1,0.84): continue
            seen.setdefault(t,[]).append(round(f['t'],1))
    if seen: print(f'== {name}: '+'; '.join(f'{k}@{v[0]}s(x{len(v)})' for k,v in seen.items()))

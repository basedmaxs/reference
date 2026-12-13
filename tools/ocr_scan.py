import glob, json, os, re, sys, time, cv2
from rapidocr_onnxruntime import RapidOCR
S=os.path.expanduser('~/video-to-code-skill-storage/archive'); T0=time.time(); BUDGET=float(sys.argv[1]) if len(sys.argv)>1 else 240
ocr=RapidOCR(); done=0; left=0
for d in sorted(glob.glob(S+'/*')):
    out=f'{d}/analysis/ocr_captions.json'; cache=json.load(open(out)) if os.path.exists(out) else {}
    fs=sorted(glob.glob(f'{d}/analysis/keyframes/*.png')); todo=[f for f in fs if os.path.basename(f) not in cache]
    for i,f in enumerate(todo):
        if time.time()-T0>BUDGET: left+=len(todo)-i; break
        im=cv2.imread(f); h,w=im.shape[:2]; band=cv2.resize(im[int(h*.55):int(h*.88),:],(w//2,int(h*.33)//2))
        r,_=ocr(band); m=re.search(r'_(\d\d)-(\d\d)-(\d\d\d)\.png',f); t=int(m[1])*60+int(m[2])+int(m[3])/1000
        cache[os.path.basename(f)]={'t':t,'text':' '.join(x[1] for x in (r or []) if float(x[2])>=0.6)}
        done+=1
        if done%40==0: json.dump(cache,open(out,'w'))
    json.dump(cache,open(out,'w'))
    if time.time()-T0>BUDGET: left+=sum(1 for dd in sorted(glob.glob(S+'/*')) if dd>d for _ in glob.glob(f'{dd}/analysis/keyframes/*.png'))-0; break
print('dipindai',done,'sisa kira-kira',left)

import json, glob, os, subprocess
from PIL import Image, ImageDraw
S=os.path.expanduser('~/video-to-code-skill-storage'); names=[l.strip() for l in open(f'{S}/.shim/daftar4.txt')]
def mmss(t): return f"{int(t//60):02d}:{int(t%60):02d}"
rows=[];tot_kf=0
for n in names:
    d=f'{S}/analysis/{n}'; a=json.load(open(f'{d}/analysis.json')); tr=a['transcription']; kfs=a['keyframes']
    v=f'{S}/Ricks_Clips_-_{n}.webm'
    pr=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate:format=duration','-of','json',v],capture_output=True,text=True)
    j=json.loads(pr.stdout); w,h=j['streams'][0]['width'],j['streams'][0]['height']; num,den=map(int,j['streams'][0]['avg_frame_rate'].split('/')); fps=num/den; dur=float(j['format']['duration'])
    size=sum(os.path.getsize(f'{d}/keyframes/{k["filename"]}') for k in kfs)/1e6
    # narration.md: blok >= ~10 dtk, gabung kalimat berurutan
    segs=tr['segments']; blocks=[];cur=[]
    for s in segs:
        cur.append(s)
        if cur[-1]['end']-cur[0]['start']>=10: blocks.append(cur);cur=[]
    if cur:
        if blocks and cur[-1]['end']-cur[0]['start']<5: blocks[-1]+=cur
        else: blocks.append(cur)
    txt="# Narration Transcript\n\n"+"\n".join(f"**[{mmss(b[0]['start'])} – {mmss(b[-1]['end'])}]**\n{' '.join(x['text'] for x in b)}\n" for b in blocks)
    open(f'{d}/narration.md','w').write(txt)
    # lembar kontak: 35 frame merata
    pick=[]; 
    for i in range(35):
        t=i*kfs[-1]['timestamp']/34 if len(kfs)>1 else 0
        k=min(kfs,key=lambda k:abs(k['timestamp']-t))
        if k not in pick: pick.append(k)
    pick=pick[:35]; W,H=216,384; sheet=Image.new('RGB',(7*W,5*H),(20,20,24))
    for i,k in enumerate(pick):
        im=Image.open(f'{d}/keyframes/{k["filename"]}').convert('RGB').resize((W,H)); dr=ImageDraw.Draw(im); dr.rectangle([0,0,58,15],fill=(0,0,0)); dr.text((3,2),k['timestamp_formatted'][:8],fill=(255,255,0)); sheet.paste(im,((i%7)*W,(i//7)*H))
    sheet.save(f'{d}/contact_sheet.jpg',quality=82)
    rows.append((n,w,h,round(fps,2),round(dur,1),len(kfs),round(size),len(segs),len(tr['full_text'].split()),a['processing_time']['total'])); tot_kf+=len(kfs)
json.dump(rows,open(f'{S}/.shim/stats4.json','w'))
print("nama | WxH | fps | dtk | keyframe | MB | seg | kata | waktu")
for r in rows: print(*r,sep=' | ')
print("total keyframe",tot_kf,"MB",sum(r[6] for r in rows),"durasi",sum(r[4] for r in rows))
